"""
Action system for game turn management and validation.
"""

from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
from uuid import uuid4

from ..constants import GameState
from .event_system import GameEvent


class ActionType(Enum):
    """Types of actions that can be taken in a game."""
    CREATE_GAME = "create_game"
    START_GAME = "start_game"
    PITCH = "pitch"
    SWING = "swing"
    CONTINUE_TURN = "continue_turn"
    SUBSTITUTE_PLAYER = "substitute_player"
    USE_SPECIAL_ABILITY = "use_special_ability"
    ATTEMPT_EXTRA_BASE = "attempt_extra_base"
    GET_GAME_STATE = "get_game_state"
    GET_AVAILABLE_ACTIONS = "get_available_actions"
    END_GAME = "end_game"


@dataclass
class TurnAction:
    """Represents an action request from a player."""
    action_type: ActionType
    game_id: str
    player_id: int
    parameters: Dict[str, Any] = field(default_factory=dict)
    action_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.utcnow)
    interface_type: str = "api"  # api, websocket, local


@dataclass
class ActionResult:
    """Result of an action execution."""
    success: bool
    action_id: str
    new_game_state: Optional[Dict[str, Any]] = None
    events: List[GameEvent] = field(default_factory=list)
    dice_rolls: List[Dict[str, Any]] = field(default_factory=list)
    error_message: Optional[str] = None
    available_actions: List[ActionType] = field(default_factory=list)


@dataclass
class ValidationResult:
    """Result of action validation."""
    valid: bool
    error: Optional[str] = None


class ActionValidator:
    """Validates actions based on current game state."""
    
    def validate(self, action: TurnAction, game_state: Dict[str, Any]) -> ValidationResult:
        """Validate an action against the current game state."""
        current_state = game_state.get("current_state")
        
        # Always allow GET actions
        if action.action_type in [ActionType.GET_GAME_STATE, ActionType.GET_AVAILABLE_ACTIONS]:
            return ValidationResult(valid=True)
        
        # Validate based on game state
        if action.action_type == ActionType.START_GAME:
            if current_state != GameState.SETUP.value:
                return ValidationResult(
                    valid=False,
                    error="Game can only be started from SETUP state"
                )
        
        elif action.action_type == ActionType.PITCH:
            if current_state != GameState.AT_BAT.value:
                return ValidationResult(
                    valid=False,
                    error=f"Cannot pitch in state {current_state}"
                )
        
        elif action.action_type == ActionType.SWING:
            if current_state != GameState.PITCH.value:
                return ValidationResult(
                    valid=False,
                    error=f"Cannot swing in state {current_state}"
                )
        
        elif action.action_type == ActionType.CONTINUE_TURN:
            if current_state not in [GameState.RESULT.value, GameState.INNING_END.value, 
                                     GameState.INNING_START.value]:
                return ValidationResult(
                    valid=False,
                    error=f"Cannot continue from state {current_state}"
                )
        
        return ValidationResult(valid=True)
    
    def get_available_actions(self, game_state: Dict[str, Any], player_id: int) -> List[ActionType]:
        """Get list of valid actions for current game state."""
        current_state = game_state.get("current_state")
        available = []
        
        # Always available
        available.extend([ActionType.GET_GAME_STATE, ActionType.GET_AVAILABLE_ACTIONS])
        
        # State-specific actions
        if current_state == GameState.SETUP.value:
            available.append(ActionType.START_GAME)
        
        elif current_state == GameState.AT_BAT.value:
            available.append(ActionType.PITCH)
            available.append(ActionType.SUBSTITUTE_PLAYER)
        
        elif current_state == GameState.PITCH.value:
            available.append(ActionType.SWING)
        
        elif current_state == GameState.RESULT.value:
            available.append(ActionType.CONTINUE_TURN)
            available.append(ActionType.ATTEMPT_EXTRA_BASE)
            available.append(ActionType.USE_SPECIAL_ABILITY)
        
        elif current_state in [GameState.INNING_START.value, GameState.INNING_END.value]:
            available.append(ActionType.CONTINUE_TURN)
        
        elif current_state == GameState.GAME_END.value:
            available.append(ActionType.END_GAME)
        
        return available

