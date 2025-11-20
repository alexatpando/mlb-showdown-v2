"""
Game API routes.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel

from mlb_showdown.database.connection import get_db
from mlb_showdown.database.repositories import GameRepository, GameEventRepository
from mlb_showdown.game.services import GameService, TurnAction, ActionType
from mlb_showdown.auth.dependencies import get_current_user
from mlb_showdown.database.models import User

router = APIRouter(prefix="/games", tags=["games"])

# Global game service reference (will be set by main.py)
_game_service_instance: Optional[GameService] = None


def set_game_service(service: GameService):
    """Set the global game service instance."""
    global _game_service_instance
    _game_service_instance = service


def get_game_service_dependency() -> GameService:
    """Get the global game service."""
    if _game_service_instance is None:
        raise HTTPException(status_code=503, detail="Game service not initialized")
    return _game_service_instance


# Pydantic models for API
class CreateGameRequest(BaseModel):
    home_team_id: int
    away_team_id: int
    game_mode: str = "basic"
    game_id: Optional[str] = None


class StartGameRequest(BaseModel):
    pass  # Lineups will be taken from teams


class ExecuteActionRequest(BaseModel):
    action_type: str
    parameters: dict = {}


class GameResponse(BaseModel):
    id: int
    game_id: str
    home_team_id: int
    away_team_id: int
    game_mode: str
    status: str
    home_score: int
    away_score: int
    current_inning: Optional[int] = None
    created_at: str
    
    class Config:
        from_attributes = True


class GameStateResponse(BaseModel):
    game_id: str
    current_state: str
    current_inning: int
    inning_half: str
    outs: int
    home_score: int
    away_score: int
    bases: List[Optional[int]]
    current_pitcher_id: Optional[int]
    current_batter_id: Optional[int]


class GameEventResponse(BaseModel):
    id: int
    event_type: str
    event_data: dict
    inning: int
    inning_half: str
    outs: int
    created_at: str
    
    class Config:
        from_attributes = True


@router.post("/", response_model=GameResponse)
async def create_game(
    request: CreateGameRequest,
    current_user: User = Depends(get_current_user),
    game_service: GameService = Depends(get_game_service_dependency)
):
    """Create a new game."""
    
    # Create game action
    action = TurnAction(
        action_type=ActionType.CREATE_GAME,
        game_id=request.game_id or "",
        player_id=current_user.id,
        parameters={
            "home_team_id": request.home_team_id,
            "away_team_id": request.away_team_id,
            "game_mode": request.game_mode,
            "game_id": request.game_id
        }
    )
    
    result = await game_service.execute_action(action)
    
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error_message)
    
    # Get created game from database
    game_id = result.new_game_state["game_id"]
    game = game_service.game_repo.get_by_game_id(game_id)
    
    if not game:
        raise HTTPException(status_code=500, detail="Game created but not found in database")
    
    return GameResponse(
        id=game.id,
        game_id=game.game_id,
        home_team_id=game.home_team_id,
        away_team_id=game.away_team_id,
        game_mode=game.game_mode,
        status=game.status,
        home_score=game.home_score,
        away_score=game.away_score,
        created_at=game.created_at.isoformat()
    )


@router.get("/", response_model=List[GameResponse])
def list_games(
    status: Optional[str] = Query(None, description="Filter by status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List games (optionally filtered by status)."""
    game_repo = GameRepository(db)
    
    if status:
        games = game_repo.get_active_games(status)
    else:
        games = game_repo.get_games_by_user(current_user.id)
    
    return [
        GameResponse(
            id=game.id,
            game_id=game.game_id,
            home_team_id=game.home_team_id,
            away_team_id=game.away_team_id,
            game_mode=game.game_mode,
            status=game.status,
            home_score=game.home_score,
            away_score=game.away_score,
            current_inning=None,  # Would need to load from state
            created_at=game.created_at.isoformat()
        )
        for game in games
    ]


@router.get("/{game_id}", response_model=GameResponse)
def get_game(
    game_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get game details."""
    game_repo = GameRepository(db)
    game = game_repo.get_by_game_id(game_id)
    
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    return GameResponse(
        id=game.id,
        game_id=game.game_id,
        home_team_id=game.home_team_id,
        away_team_id=game.away_team_id,
        game_mode=game.game_mode,
        status=game.status,
        home_score=game.home_score,
        away_score=game.away_score,
        current_inning=None,
        created_at=game.created_at.isoformat()
    )


@router.get("/{game_id}/state", response_model=GameStateResponse)
async def get_game_state(
    game_id: str,
    current_user: User = Depends(get_current_user),
    game_service: GameService = Depends(get_game_service_dependency)
):
    """Get current game state."""
    state = await game_service.get_game_state(game_id)
    
    if not state:
        raise HTTPException(status_code=404, detail="Game not found")
    
    return GameStateResponse(**state)


@router.post("/{game_id}/start")
async def start_game(
    game_id: str,
    current_user: User = Depends(get_current_user),
    game_service: GameService = Depends(get_game_service_dependency)
):
    """Start a game."""
    
    action = TurnAction(
        action_type=ActionType.START_GAME,
        game_id=game_id,
        player_id=current_user.id
    )
    
    result = await game_service.execute_action(action)
    
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error_message)
    
    return {
        "success": True,
        "game_state": result.new_game_state,
        "available_actions": [a.value for a in result.available_actions]
    }


@router.post("/{game_id}/actions")
async def execute_action(
    game_id: str,
    request: ExecuteActionRequest,
    current_user: User = Depends(get_current_user),
    game_service: GameService = Depends(get_game_service_dependency)
):
    """Execute a game action."""
    
    try:
        action_type = ActionType[request.action_type.upper()]
    except KeyError:
        raise HTTPException(status_code=400, detail=f"Invalid action type: {request.action_type}")
    
    action = TurnAction(
        action_type=action_type,
        game_id=game_id,
        player_id=current_user.id,
        parameters=request.parameters
    )
    
    result = await game_service.execute_action(action)
    
    if not result.success:
        raise HTTPException(status_code=400, detail=result.error_message)
    
    return {
        "success": True,
        "action_id": result.action_id,
        "game_state": result.new_game_state,
        "events": [{"type": e.event_type, "data": e.data} for e in result.events],
        "dice_rolls": result.dice_rolls,
        "available_actions": [a.value for a in result.available_actions]
    }


@router.get("/{game_id}/events", response_model=List[GameEventResponse])
def get_game_events(
    game_id: str,
    limit: Optional[int] = Query(50, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get game events."""
    game_repo = GameRepository(db)
    game = game_repo.get_by_game_id(game_id)
    
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    event_repo = GameEventRepository(db)
    events = event_repo.get_events_by_game(game.id, limit=limit)
    
    return [
        GameEventResponse(
            id=event.id,
            event_type=event.event_type,
            event_data=event.event_data,
            inning=event.inning,
            inning_half=event.inning_half,
            outs=event.outs,
            created_at=event.created_at.isoformat()
        )
        for event in events
    ]


@router.delete("/{game_id}")
def delete_game(
    game_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a game."""
    game_repo = GameRepository(db)
    game = game_repo.get_by_game_id(game_id)
    
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    
    # Check if user owns one of the teams
    # (Add proper authorization logic here)
    
    success = game_repo.delete(game.id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to delete game")
    
    return {"success": True, "message": "Game deleted"}

