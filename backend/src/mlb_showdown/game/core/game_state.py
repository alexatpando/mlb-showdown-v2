"""
Game state manager for MLB Showdown game.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime

from ..constants import GameState, GameMode, InningHalf, ResultType
from .dice_roller import DiceRoller
from .result_processor import ResultProcessor


@dataclass
class GameStateData:
    """Represents the current state of a game."""
    
    # Game identification
    game_id: str
    home_team_id: int
    away_team_id: int
    game_mode: GameMode = GameMode.BASIC
    
    # Current game state
    current_state: GameState = GameState.SETUP
    current_inning: int = 1
    inning_half: InningHalf = InningHalf.TOP
    outs: int = 0
    
    # Score
    home_score: int = 0
    away_score: int = 0
    
    # Bases (None = empty, player_card_id if occupied)
    bases: List[Optional[int]] = field(default_factory=lambda: [None] * 4)
    
    # Current players
    current_pitcher_id: Optional[int] = None
    current_batter_id: Optional[int] = None
    current_batter_index: int = 0
    
    # Lineups (list of player_card_ids)
    home_lineup: List[int] = field(default_factory=list)
    away_lineup: List[int] = field(default_factory=list)
    
    # Fielding positions (position_name -> player_card_id)
    home_fielding: Dict[str, int] = field(default_factory=dict)
    away_fielding: Dict[str, int] = field(default_factory=dict)
    
    # Game history
    pitch_history: List[Dict] = field(default_factory=list)
    action_history: List[Dict] = field(default_factory=list)
    
    # Pitching tracking
    home_pitcher_outs: int = 0
    away_pitcher_outs: int = 0
    
    # Metadata
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_action_at: datetime = field(default_factory=datetime.utcnow)


class GameStateManager:
    """Manages the state of an MLB Showdown game."""
    
    def __init__(self, game_id: str, home_team_id: int, away_team_id: int, 
                 game_mode: GameMode = GameMode.BASIC) -> None:
        """Initialize a new game state manager."""
        self.game_data = GameStateData(
            game_id=game_id,
            home_team_id=home_team_id,
            away_team_id=away_team_id,
            game_mode=game_mode
        )
        self.dice_roller = DiceRoller()
        self.result_processor = ResultProcessor()
        
        # Cache for player card data (will be loaded from database)
        self.player_cards_cache: Dict[int, Dict[str, Any]] = {}
    
    def load_player_cards(self, player_cards: Dict[int, Dict[str, Any]]) -> None:
        """Load player card data into cache."""
        self.player_cards_cache = player_cards
    
    def setup_game(self, home_lineup: List[int], away_lineup: List[int],
                   home_fielding: Dict[str, int], away_fielding: Dict[str, int]) -> bool:
        """Set up the game with lineups and fielding positions."""
        if self.game_data.current_state != GameState.SETUP:
            return False
        
        # Validate lineups
        if len(home_lineup) != 9 or len(away_lineup) != 9:
            return False
        
        # Set lineups and fielding
        self.game_data.home_lineup = home_lineup
        self.game_data.away_lineup = away_lineup
        self.game_data.home_fielding = home_fielding
        self.game_data.away_fielding = away_fielding
        
        # Set starting pitcher (pitcher position from fielding)
        self.game_data.current_pitcher_id = home_fielding.get("P")
        
        # Set first batter
        self.game_data.current_batter_id = away_lineup[0]
        self.game_data.current_batter_index = 0
        
        # Transition to game start
        self.game_data.current_state = GameState.INNING_START
        return True
    
    def start_inning(self) -> bool:
        """Start a new inning."""
        if self.game_data.current_state not in [GameState.INNING_START, GameState.INNING_END]:
            return False
        
        # Reset inning state
        self.game_data.outs = 0
        self.game_data.bases = [None] * 4
        
        # Set current pitcher
        if self.game_data.inning_half == InningHalf.TOP:
            # Home team pitches
            self.game_data.current_pitcher_id = self.game_data.home_fielding.get("P")
            self.game_data.current_batter_id = self.game_data.away_lineup[self.game_data.current_batter_index]
        else:
            # Away team pitches
            self.game_data.current_pitcher_id = self.game_data.away_fielding.get("P")
            self.game_data.current_batter_id = self.game_data.home_lineup[self.game_data.current_batter_index]
        
        self.game_data.current_state = GameState.AT_BAT
        return True
    
    def pitch(self) -> Dict[str, Any]:
        """Roll for the pitch."""
        if self.game_data.current_state != GameState.AT_BAT:
            return {"error": "Invalid game state for pitch"}
        
        if not self.game_data.current_pitcher_id or not self.game_data.current_batter_id:
            return {"error": "No pitcher or batter set"}
        
        # Get player cards
        pitcher = self.player_cards_cache.get(self.game_data.current_pitcher_id)
        batter = self.player_cards_cache.get(self.game_data.current_batter_id)
        
        if not pitcher or not batter:
            return {"error": "Player cards not found in cache"}
        
        # Roll for pitch
        pitch_roll = self.dice_roller.roll_d20()
        pitcher_total = pitch_roll + pitcher["command"]
        
        # Determine advantage
        pitcher_advantage = self.result_processor.determine_pitch_advantage(
            pitcher["command"],
            batter["command"],
            pitch_roll
        )
        
        # Record pitch
        pitch_data = {
            "roll": pitch_roll,
            "pitcher_command": pitcher["command"],
            "pitcher_total": pitcher_total,
            "batter_on_base": batter["command"],
            "pitcher_advantage": pitcher_advantage,
            "pitcher_id": self.game_data.current_pitcher_id,
            "batter_id": self.game_data.current_batter_id,
            "timestamp": datetime.utcnow().isoformat(),
        }
        self.game_data.pitch_history.append(pitch_data)
        
        self.game_data.current_state = GameState.PITCH
        self.game_data.last_action_at = datetime.utcnow()
        return pitch_data
    
    def swing(self) -> Dict[str, Any]:
        """Roll for the swing and process the result."""
        if self.game_data.current_state != GameState.PITCH:
            return {"error": "Invalid game state for swing"}
        
        if not self.game_data.current_pitcher_id or not self.game_data.current_batter_id:
            return {"error": "No pitcher or batter set"}
        
        # Get the last pitch data
        if not self.game_data.pitch_history:
            return {"error": "No pitch data available"}
        
        pitch_data = self.game_data.pitch_history[-1]
        
        # Get player cards
        pitcher = self.player_cards_cache.get(self.game_data.current_pitcher_id)
        batter = self.player_cards_cache.get(self.game_data.current_batter_id)
        
        if not pitcher or not batter:
            return {"error": "Player cards not found in cache"}
        
        # Roll for swing
        swing_roll = self.dice_roller.roll_d20()
        
        # Determine which chart to use
        if pitch_data["pitcher_advantage"]:
            # Use pitcher's chart
            chart = pitcher["chart"]
            chart_owner = "pitcher"
        else:
            # Use batter's chart
            chart = batter["chart"]
            chart_owner = "batter"
        
        # Get result from chart
        result_type = self.result_processor.get_result_from_chart(chart, swing_roll)
        
        # Process the result
        result_data = self.result_processor.process_basic_result(
            result_type,
            self.game_data.bases,
            self.game_data.outs,
            self.game_data.game_mode.value
        )
        
        # Apply the result to game state
        self._apply_result(result_data, result_type)
        
        # Record the action
        action_data = {
            "type": "swing",
            "roll": swing_roll,
            "result": result_type.value,
            "chart_owner": chart_owner,
            "pitcher_advantage": pitch_data["pitcher_advantage"],
            "outs_before": self.game_data.outs,
            "runs_scored": result_data["runs_scored"],
            "description": result_data["description"],
            "timestamp": datetime.utcnow().isoformat(),
        }
        self.game_data.action_history.append(action_data)
        
        self.game_data.current_state = GameState.RESULT
        self.game_data.last_action_at = datetime.utcnow()
        return {
            "swing_roll": swing_roll,
            "result_type": result_type.value,
            "result_data": result_data,
            "action_data": action_data,
        }
    
    def continue_after_result(self) -> bool:
        """Continue the game after a result has been processed."""
        if self.game_data.current_state != GameState.RESULT:
            return False
        
        # Check for inning end
        if self.game_data.outs >= 3:
            self._end_inning()
        else:
            self._next_batter()
        
        self.game_data.last_action_at = datetime.utcnow()
        return True
    
    def _apply_result(self, result_data: Dict, result_type: ResultType) -> None:
        """Apply a result to the current game state."""
        # Update bases
        self.game_data.bases = result_data["new_bases"]
        
        # Update outs
        self.game_data.outs = result_data["new_outs"]
        
        # Update score
        if self.game_data.inning_half == InningHalf.TOP:
            self.game_data.away_score += result_data["runs_scored"]
        else:
            self.game_data.home_score += result_data["runs_scored"]
        
        # Handle batter reaching base
        if not result_data["batter_out"] and result_data["batter_advances"] > 0:
            if result_data["batter_advances"] < 4:
                # Place batter on appropriate base
                base_num = result_data["batter_advances"]
                self.game_data.bases[base_num] = self.game_data.current_batter_id
    
    def _end_inning(self) -> None:
        """End the current inning."""
        self.game_data.current_state = GameState.INNING_END
        
        # Check for game end
        if self._is_game_over():
            self.game_data.current_state = GameState.GAME_END
        else:
            # Switch inning half
            if self.game_data.inning_half == InningHalf.TOP:
                self.game_data.inning_half = InningHalf.BOTTOM
                # Reset to first batter in home lineup
                self.game_data.current_batter_index = 0
            else:
                self.game_data.inning_half = InningHalf.TOP
                self.game_data.current_inning += 1
                # Reset to first batter in away lineup  
                self.game_data.current_batter_index = 0
            
            # Transition to next inning
            self.game_data.current_state = GameState.INNING_START
    
    def _next_batter(self) -> None:
        """Move to the next batter in the lineup."""
        self.game_data.current_batter_index = (self.game_data.current_batter_index + 1) % 9
        
        if self.game_data.inning_half == InningHalf.TOP:
            self.game_data.current_batter_id = self.game_data.away_lineup[self.game_data.current_batter_index]
        else:
            self.game_data.current_batter_id = self.game_data.home_lineup[self.game_data.current_batter_index]
        
        self.game_data.current_state = GameState.AT_BAT
    
    def _is_game_over(self) -> bool:
        """Check if the game is over."""
        # Game must go at least 9 innings
        if self.game_data.current_inning < 9:
            return False
        
        # After 9 innings, check if home team is winning (and it's end of inning)
        if self.game_data.current_inning == 9:
            if self.game_data.inning_half == InningHalf.BOTTOM:
                # Home team is batting, if they're ahead the game is over
                if self.game_data.home_score > self.game_data.away_score:
                    return True
            else:
                # Top of 9th ended, check score
                if self.game_data.home_score != self.game_data.away_score:
                    # If away team is ahead after top of 9th, game continues to bottom
                    return False
        
        # Extra innings - game ends when inning completes with different scores
        if self.game_data.current_inning > 9:
            if self.game_data.inning_half == InningHalf.TOP:
                return False  # Continue to bottom of inning
            else:
                # Bottom of extra inning - if home team ahead, game over
                if self.game_data.home_score > self.game_data.away_score:
                    return True
                # If tied, continue
                return False
        
        return False
    
    def get_game_state(self) -> Dict[str, Any]:
        """Get the current game state as a dictionary."""
        return {
            "game_id": self.game_data.game_id,
            "home_team_id": self.game_data.home_team_id,
            "away_team_id": self.game_data.away_team_id,
            "game_mode": self.game_data.game_mode.value,
            "current_state": self.game_data.current_state.value,
            "current_inning": self.game_data.current_inning,
            "inning_half": self.game_data.inning_half.value,
            "outs": self.game_data.outs,
            "home_score": self.game_data.home_score,
            "away_score": self.game_data.away_score,
            "bases": self.game_data.bases,
            "current_pitcher_id": self.game_data.current_pitcher_id,
            "current_batter_id": self.game_data.current_batter_id,
            "current_batter_index": self.game_data.current_batter_index,
            "home_lineup": self.game_data.home_lineup,
            "away_lineup": self.game_data.away_lineup,
            "home_fielding": self.game_data.home_fielding,
            "away_fielding": self.game_data.away_fielding,
            "created_at": self.game_data.created_at.isoformat(),
            "last_action_at": self.game_data.last_action_at.isoformat(),
        }
    
    def get_action_history(self) -> List[Dict]:
        """Get the complete action history."""
        return self.game_data.action_history
    
    def get_pitch_history(self) -> List[Dict]:
        """Get the complete pitch history."""
        return self.game_data.pitch_history

