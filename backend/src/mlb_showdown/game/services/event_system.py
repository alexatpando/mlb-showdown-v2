"""
Event system for broadcasting game events in real-time.
"""

from datetime import datetime
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field
from uuid import uuid4


@dataclass
class GameEvent:
    """Represents an event that occurs during a game."""
    event_type: str
    game_id: str
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    event_id: str = field(default_factory=lambda: str(uuid4()))
    affected_players: List[int] = field(default_factory=list)


class EventBus:
    """Pub/sub system for game events."""
    
    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = {}
    
    def subscribe(self, event_type: str, callback: Callable) -> None:
        """Subscribe to an event type."""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)
    
    def unsubscribe(self, event_type: str, callback: Callable) -> None:
        """Unsubscribe from an event type."""
        if event_type in self.subscribers:
            self.subscribers[event_type].remove(callback)
    
    async def publish_event(self, event: GameEvent) -> None:
        """Publish an event to all subscribers."""
        if event.event_type in self.subscribers:
            for callback in self.subscribers[event.event_type]:
                await callback(event)
        
        # Also notify wildcard subscribers
        if "*" in self.subscribers:
            for callback in self.subscribers["*"]:
                await callback(event)
    
    async def publish_events(self, events: List[GameEvent]) -> None:
        """Publish multiple events."""
        for event in events:
            await self.publish_event(event)


class GameEventFactory:
    """Factory for creating standard game events."""
    
    @staticmethod
    def create_pitch_event(game_id: str, pitcher_id: int, batter_id: int, 
                          pitch_data: Dict[str, Any]) -> GameEvent:
        """Create a pitch event."""
        return GameEvent(
            event_type="pitch",
            game_id=game_id,
            data=pitch_data,
            affected_players=[pitcher_id, batter_id]
        )
    
    @staticmethod
    def create_swing_event(game_id: str, batter_id: int, 
                          swing_data: Dict[str, Any]) -> GameEvent:
        """Create a swing event."""
        return GameEvent(
            event_type="swing",
            game_id=game_id,
            data=swing_data,
            affected_players=[batter_id]
        )
    
    @staticmethod
    def create_result_event(game_id: str, result_data: Dict[str, Any]) -> GameEvent:
        """Create a result event."""
        return GameEvent(
            event_type="result",
            game_id=game_id,
            data=result_data
        )
    
    @staticmethod
    def create_score_event(game_id: str, team: str, runs: int, 
                          inning: int, inning_half: str) -> GameEvent:
        """Create a score event."""
        return GameEvent(
            event_type="score",
            game_id=game_id,
            data={
                "team": team,
                "runs": runs,
                "inning": inning,
                "inning_half": inning_half
            }
        )
    
    @staticmethod
    def create_inning_change_event(game_id: str, inning_data: Dict[str, Any]) -> GameEvent:
        """Create an inning change event."""
        return GameEvent(
            event_type="inning_change",
            game_id=game_id,
            data=inning_data
        )
    
    @staticmethod
    def create_game_state_event(game_id: str, new_state: str, 
                               previous_state: str) -> GameEvent:
        """Create a game state change event."""
        return GameEvent(
            event_type="state_change",
            game_id=game_id,
            data={
                "new_state": new_state,
                "previous_state": previous_state
            }
        )
    
    @staticmethod
    def create_substitution_event(game_id: str, sub_data: Dict[str, Any]) -> GameEvent:
        """Create a substitution event."""
        return GameEvent(
            event_type="substitution",
            game_id=game_id,
            data=sub_data,
            affected_players=[sub_data.get("player_in"), sub_data.get("player_out")]
        )
    
    @staticmethod
    def create_error_event(game_id: str, error_message: str, 
                          context: Dict[str, Any]) -> GameEvent:
        """Create an error event."""
        return GameEvent(
            event_type="error",
            game_id=game_id,
            data={
                "error_message": error_message,
                "context": context
            }
        )
    
    @staticmethod
    def create_game_end_event(game_id: str, winner_team_id: Optional[int], 
                             final_score: Dict[str, int]) -> GameEvent:
        """Create a game end event."""
        return GameEvent(
            event_type="game_end",
            game_id=game_id,
            data={
                "winner_team_id": winner_team_id,
                "final_score": final_score
            }
        )

