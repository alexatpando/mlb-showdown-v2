"""
Main FastAPI application.
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.orm import Session
import logging
import json
import traceback

from mlb_showdown.core.config import get_settings
from mlb_showdown.database.connection import get_db
from mlb_showdown.game.services import GameService
from mlb_showdown.api.websockets import GameWebSocketManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="MLB Showdown card game API - Browse cards, build teams, and play games",
    docs_url=f"{settings.api_prefix}/docs",
    openapi_url=f"{settings.api_prefix}/openapi.json",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)


def _get_cors_headers(request: Request) -> dict:
    """Helper to get CORS headers for a request."""
    origin = request.headers.get("origin")
    if origin and origin in settings.cors_origins:
        return {
            "Access-Control-Allow-Origin": origin,
            "Access-Control-Allow-Credentials": "true",
            "Access-Control-Allow-Methods": "*",
            "Access-Control-Allow-Headers": "*",
        }
    return {}


# Exception handler for HTTPException (to ensure CORS headers)
# Note: HTTPException inherits from StarletteHTTPException, so this handles both
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTPExceptions with CORS headers."""
    cors_headers = _get_cors_headers(request)
    # Merge any existing headers from the exception with CORS headers
    existing_headers = getattr(exc, 'headers', None) or {}
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
        headers={**cors_headers, **existing_headers}
    )


# Exception handler for validation errors (to ensure CORS headers)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors with CORS headers."""
    cors_headers = _get_cors_headers(request)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": exc.errors(), "body": exc.body},
        headers=cors_headers
    )


# Global exception handler for truly unexpected errors
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler for unexpected errors.
    Note: HTTPException and RequestValidationError are handled separately above.
    """
    # Log the unexpected error
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    # Get CORS headers
    cors_headers = _get_cors_headers(request)
    
    # Handle specific database connection errors with user-friendly messages
    error_message = str(exc)
    if (("connection" in error_message.lower() and "database" in error_message.lower()) or 
        "psycopg2" in error_message.lower()):
        user_message = "Database connection error. Please check that the database is running and configured correctly."
    elif settings.debug:
        user_message = error_message
    else:
        user_message = "An unexpected error occurred"
    
    # Return a JSON response
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": user_message,
            "error": error_message if settings.debug else user_message
        },
        headers=cors_headers
    )

# Initialize WebSocket manager and game service (will be set on startup)
ws_manager: GameWebSocketManager = None
game_service: GameService = None


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global ws_manager, game_service
    # Create a persistent DB session for the game service
    from mlb_showdown.database.connection import SessionLocal
    db = SessionLocal()
    
    # Create game service with persistent session
    # Note: This session will remain open for the lifetime of the app
    game_service = GameService(db)
    ws_manager = GameWebSocketManager(game_service)
    
    # Set game service in routes module
    from mlb_showdown.api.routes import games as games_module
    games_module.set_game_service(game_service)
    
    logger.info("WebSocket manager initialized")
    logger.info("Global game service initialized")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    global ws_manager, game_service
    if game_service and hasattr(game_service, 'db'):
        # Close the database session
        game_service.db.close()
    logger.info("Application shutdown complete")


def get_game_service() -> GameService:
    """Dependency to get the global game service."""
    global game_service
    if not game_service:
        raise HTTPException(status_code=503, detail="Game service not initialized")
    return game_service


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to MLB Showdown API",
        "version": settings.app_version,
        "docs": f"{settings.api_prefix}/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    global ws_manager
    return {
        "status": "healthy",
        "version": settings.app_version,
        "environment": settings.environment,
        "websocket_manager_initialized": ws_manager is not None,
    }


@app.get(f"{settings.api_prefix}/ws-status")
async def websocket_status():
    """WebSocket manager status endpoint."""
    global ws_manager
    
    if not ws_manager:
        return {
            "initialized": False,
            "error": "WebSocket manager not initialized"
        }
    
    return {
        "initialized": True,
        "active_connections": ws_manager.get_connection_count(),
        "active_games": len(ws_manager.get_active_games()),
        "games": ws_manager.get_active_games(),
    }


@app.websocket("/ws/games/{game_id}")
async def game_websocket(
    websocket: WebSocket,
    game_id: str,
    user_id: int = 1  # TODO: Get from authentication token
):
    """WebSocket endpoint for real-time game updates."""
    global ws_manager
    
    logger.info(f"WebSocket connection attempt for game {game_id} from user {user_id}")
    
    # Ensure WebSocket manager is initialized
    if not ws_manager:
        logger.error("WebSocket manager not initialized - startup event may not have completed")
        try:
            await websocket.accept()
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": "Server not ready - WebSocket manager not initialized"
            }))
            await websocket.close(code=1011, reason="Server not ready")
        except:
            pass
        return
    
    try:
        logger.info(f"Attempting to connect WebSocket for game {game_id}")
        await ws_manager.connect(websocket, game_id, user_id)
        logger.info(f"WebSocket successfully connected for game {game_id}")
        
        # Keep connection alive and handle messages
        while True:
            try:
                # Receive message from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                logger.debug(f"Received WebSocket message: {message.get('type')}")
                
                # Handle different message types
                if message.get("type") == "action":
                    await ws_manager.handle_action(websocket, message)
                elif message.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
                else:
                    await websocket.send_text(json.dumps({
                        "type": "error",
                        "message": f"Unknown message type: {message.get('type')}"
                    }))
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON received: {e}")
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Invalid JSON format"
                }))
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket client disconnected for game {game_id}")
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error for game {game_id}: {e}", exc_info=True)
        ws_manager.disconnect(websocket)
        try:
            await websocket.close(code=1011, reason=str(e)[:100])
        except:
            pass


# Import and include routers
from mlb_showdown.api.routes import auth, cards, sets, teams, teams_builder, games

app.include_router(auth.router, prefix=f"{settings.api_prefix}/auth", tags=["authentication"])
app.include_router(cards.router, prefix=f"{settings.api_prefix}/cards", tags=["cards"])
app.include_router(sets.router, prefix=f"{settings.api_prefix}/sets", tags=["sets"])
app.include_router(teams.router, prefix=f"{settings.api_prefix}/teams-meta", tags=["teams-metadata"])
app.include_router(teams_builder.router, prefix=f"{settings.api_prefix}/teams", tags=["team-builder"])
app.include_router(games.router, prefix=f"{settings.api_prefix}", tags=["games"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "mlb_showdown.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
    )

