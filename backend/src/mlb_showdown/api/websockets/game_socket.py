"""
WebSocket manager for real-time MLB Showdown game updates.
"""

import json
import logging
from typing import Dict, Set, Any, Optional
from fastapi import WebSocket, WebSocketDisconnect
from datetime import datetime

from mlb_showdown.game.services import GameService, GameEvent, TurnAction, ActionType

logger = logging.getLogger(__name__)


class GameWebSocketManager:
    """Manages WebSocket connections for real-time game updates."""
    
    def __init__(self, game_service: GameService):
        self.game_service = game_service
        self.active_connections: Dict[str, Set[WebSocket]] = {}  # game_id -> set of websockets
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}  # websocket -> metadata
        
        # Subscribe to game events
        self.game_service.event_bus.subscribe("*", self.broadcast_event)
    
    async def connect(self, websocket: WebSocket, game_id: str, user_id: int):
        """Accept a WebSocket connection for a specific game."""
        await websocket.accept()
        
        # Add to active connections
        if game_id not in self.active_connections:
            self.active_connections[game_id] = set()
        self.active_connections[game_id].add(websocket)
        
        # Store metadata
        self.connection_metadata[websocket] = {
            "game_id": game_id,
            "user_id": user_id,
            "connected_at": datetime.now(),
            "last_activity": datetime.now()
        }
        
        logger.info(f"WebSocket connected to game {game_id} for user {user_id}")
        
        # Send current game state
        try:
            game_state = await self.game_service.get_game_state(game_id)
            if game_state:
                logger.info(f"Sending initial game state for {game_id}: state={game_state.get('current_state')}")
                await websocket.send_text(json.dumps({
                    "type": "game_state",
                    "data": game_state
                }))
            else:
                logger.warning(f"No game state found for game {game_id}")
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": f"Game {game_id} not found or not accessible"
                }))
        except Exception as e:
            logger.error(f"Error sending initial game state: {e}", exc_info=True)
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        metadata = self.connection_metadata.get(websocket, {})
        game_id = metadata.get("game_id")
        user_id = metadata.get("user_id")
        
        if game_id and game_id in self.active_connections:
            self.active_connections[game_id].discard(websocket)
            
            # Remove empty game connection sets
            if not self.active_connections[game_id]:
                del self.active_connections[game_id]
        
        # Remove metadata
        if websocket in self.connection_metadata:
            del self.connection_metadata[websocket]
        
        logger.info(f"WebSocket disconnected from game {game_id} for user {user_id}")
    
    async def broadcast_event(self, event: GameEvent):
        """Broadcast a game event to all connected clients for that game."""
        game_id = event.game_id
        
        if game_id not in self.active_connections:
            return
        
        # Prepare message
        message = {
            "type": "game_event",
            "event": {
                "event_type": event.event_type,
                "game_id": event.game_id,
                "timestamp": event.timestamp.isoformat(),
                "data": event.data,
                "affected_players": event.affected_players,
                "event_id": event.event_id
            }
        }
        
        # Send to all connected clients
        disconnected_websockets = set()
        
        for websocket in self.active_connections[game_id]:
            try:
                await websocket.send_text(json.dumps(message))
                
                # Update last activity
                if websocket in self.connection_metadata:
                    self.connection_metadata[websocket]["last_activity"] = datetime.now()
                    
            except Exception as e:
                logger.error(f"Error sending event to WebSocket: {e}")
                disconnected_websockets.add(websocket)
        
        # Remove disconnected websockets
        for websocket in disconnected_websockets:
            self.disconnect(websocket)
    
    async def broadcast_to_game(self, game_id: str, message: Dict[str, Any]):
        """Broadcast a custom message to all clients connected to a game."""
        if game_id not in self.active_connections:
            return
        
        disconnected_websockets = set()
        
        for websocket in self.active_connections[game_id]:
            try:
                await websocket.send_text(json.dumps(message))
                
                # Update last activity
                if websocket in self.connection_metadata:
                    self.connection_metadata[websocket]["last_activity"] = datetime.now()
                    
            except Exception as e:
                logger.error(f"Error sending message to WebSocket: {e}")
                disconnected_websockets.add(websocket)
        
        # Remove disconnected websockets
        for websocket in disconnected_websockets:
            self.disconnect(websocket)
    
    async def handle_action(self, websocket: WebSocket, message: Dict[str, Any]):
        """Handle an action received via WebSocket."""
        try:
            metadata = self.connection_metadata.get(websocket, {})
            game_id = metadata.get("game_id")
            user_id = metadata.get("user_id")
            
            if not game_id or not user_id:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Connection metadata not found"
                }))
                return
            
            # Extract action details
            action_data = message.get("action", {})
            action_type_str = action_data.get("action_type")
            parameters = action_data.get("parameters", {})
            
            if not action_type_str:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Missing action_type"
                }))
                return
            
            # Convert action type string to enum
            try:
                action_type = ActionType[action_type_str.upper()]
            except KeyError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": f"Invalid action_type: {action_type_str}"
                }))
                return
            
            # Create and execute action
            action = TurnAction(
                action_type=action_type,
                game_id=game_id,
                player_id=user_id,
                parameters=parameters,
                interface_type="websocket"
            )
            
            result = await self.game_service.execute_action(action)
            
            # Send result back to the client
            await websocket.send_text(json.dumps({
                "type": "action_result",
                "result": {
                    "success": result.success,
                    "action_id": result.action_id,
                    "error_message": result.error_message,
                    "game_state": result.new_game_state,
                    "dice_rolls": result.dice_rolls,
                    "available_actions": [a.value for a in result.available_actions]
                }
            }))
            
        except Exception as e:
            logger.error(f"Error handling WebSocket action: {e}")
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": str(e)
            }))
    
    def get_connection_count(self) -> int:
        """Get total number of active connections."""
        return sum(len(connections) for connections in self.active_connections.values())
    
    def get_game_connection_count(self, game_id: str) -> int:
        """Get number of connections for a specific game."""
        return len(self.active_connections.get(game_id, set()))
    
    def get_active_games(self) -> list:
        """Get list of games with active connections."""
        return list(self.active_connections.keys())
    
    def get_connection_info(self) -> Dict[str, Any]:
        """Get information about all active connections."""
        info = {
            "total_connections": self.get_connection_count(),
            "active_games": len(self.active_connections),
            "games": {}
        }
        
        for game_id, connections in self.active_connections.items():
            info["games"][game_id] = {
                "connection_count": len(connections),
                "connections": [
                    {
                        "user_id": self.connection_metadata.get(ws, {}).get("user_id"),
                        "connected_at": self.connection_metadata.get(ws, {}).get("connected_at"),
                        "last_activity": self.connection_metadata.get(ws, {}).get("last_activity")
                    }
                    for ws in connections
                ]
            }
        
        return info

