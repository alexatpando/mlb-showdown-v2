"""
Tests for the GameStateManager class.
"""
import pytest
from mlb_showdown.game.core.game_state import GameStateManager, GameStateData
from mlb_showdown.game.constants import GameState, GameMode, InningHalf


class TestGameStateManager:
    """Test the GameStateManager functionality."""
    
    def test_initialization(self):
        """Test game state manager initialization."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        assert manager.game_data.game_id == "game-123"
        assert manager.game_data.home_team_id == 1
        assert manager.game_data.away_team_id == 2
        assert manager.game_data.current_state == GameState.SETUP
        assert manager.game_data.game_mode == GameMode.BASIC
        assert manager.game_data.current_inning == 1
        assert manager.game_data.inning_half == InningHalf.TOP
        assert manager.game_data.outs == 0
        assert manager.game_data.home_score == 0
        assert manager.game_data.away_score == 0
    
    def test_initialization_with_game_mode(self):
        """Test game state initialization with specific game mode."""
        manager = GameStateManager(
            "game-123", 
            home_team_id=1, 
            away_team_id=2,
            game_mode=GameMode.ADVANCED
        )
        
        assert manager.game_data.game_mode == GameMode.ADVANCED
    
    def test_setup_game_valid_lineups(self):
        """Test setting up a game with valid lineups."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        home_lineup = list(range(1, 10))  # [1, 2, 3, 4, 5, 6, 7, 8, 9]
        away_lineup = list(range(11, 20))  # [11, 12, 13, ..., 19]
        home_fielding = {"P": 100, "C": 101, "1B": 102}
        away_fielding = {"P": 200, "C": 201, "1B": 202}
        
        result = manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        
        assert result is True
        assert manager.game_data.home_lineup == home_lineup
        assert manager.game_data.away_lineup == away_lineup
        assert manager.game_data.home_fielding == home_fielding
        assert manager.game_data.away_fielding == away_fielding
        assert manager.game_data.current_state == GameState.INNING_START
        assert manager.game_data.current_pitcher_id == 100  # Home pitcher
        assert manager.game_data.current_batter_id == 11  # First away batter
    
    def test_setup_game_invalid_lineup_size(self):
        """Test that setup fails with invalid lineup size."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Only 8 players in lineup
        home_lineup = list(range(1, 9))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        
        result = manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        
        assert result is False
        assert manager.game_data.current_state == GameState.SETUP
    
    def test_setup_game_wrong_state(self):
        """Test that setup fails if not in SETUP state."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        manager.game_data.current_state = GameState.AT_BAT
        
        home_lineup = list(range(1, 10))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        
        result = manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        
        assert result is False
    
    def test_start_inning(self):
        """Test starting an inning."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Setup game first
        home_lineup = list(range(1, 10))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        
        # Start inning
        result = manager.start_inning()
        
        assert result is True
        assert manager.game_data.current_state == GameState.AT_BAT
        assert manager.game_data.outs == 0
        assert manager.game_data.bases == [None, None, None, None]
        assert manager.game_data.current_pitcher_id == 100  # Home pitcher
        assert manager.game_data.current_batter_id == 11  # First away batter
    
    def test_start_inning_bottom_half(self):
        """Test starting bottom half of inning."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Setup game
        home_lineup = list(range(1, 10))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        
        # Switch to bottom half
        manager.game_data.inning_half = InningHalf.BOTTOM
        manager.game_data.current_batter_index = 0
        
        result = manager.start_inning()
        
        assert result is True
        assert manager.game_data.current_pitcher_id == 200  # Away pitcher
        assert manager.game_data.current_batter_id == 1  # First home batter
    
    def test_load_player_cards(self):
        """Test loading player card data into cache."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        player_cards = {
            1: {"name": "Player 1", "command": 8, "chart": {}},
            2: {"name": "Player 2", "command": 10, "chart": {}},
        }
        
        manager.load_player_cards(player_cards)
        
        assert manager.player_cards_cache == player_cards
        assert manager.player_cards_cache[1]["name"] == "Player 1"
    
    def test_pitch_successful(self):
        """Test successful pitch."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Setup game
        home_lineup = list(range(1, 10))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        manager.start_inning()
        
        # Load player cards
        player_cards = {
            100: {"name": "Pitcher", "command": 8, "chart": {"1-10": "SO", "11-20": "GB"}},
            11: {"name": "Batter", "command": 10, "chart": {"1-10": "GB", "11-20": "1B"}},
        }
        manager.load_player_cards(player_cards)
        
        # Pitch
        pitch_data = manager.pitch()
        
        assert "roll" in pitch_data
        assert "pitcher_command" in pitch_data
        assert "pitcher_total" in pitch_data
        assert "batter_on_base" in pitch_data
        assert "pitcher_advantage" in pitch_data
        assert manager.game_data.current_state == GameState.PITCH
        assert len(manager.game_data.pitch_history) == 1
    
    def test_pitch_wrong_state(self):
        """Test pitch fails in wrong state."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        result = manager.pitch()
        
        assert "error" in result
        assert result["error"] == "Invalid game state for pitch"
    
    def test_pitch_no_player_cards(self):
        """Test pitch fails without player cards loaded."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Setup game
        home_lineup = list(range(1, 10))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        manager.start_inning()
        
        # Try to pitch without loading cards
        result = manager.pitch()
        
        assert "error" in result
        assert "not found in cache" in result["error"]
    
    def test_get_game_state(self):
        """Test getting game state as dictionary."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        state = manager.get_game_state()
        
        assert state["game_id"] == "game-123"
        assert state["home_team_id"] == 1
        assert state["away_team_id"] == 2
        assert state["current_state"] == "setup"
        assert state["game_mode"] == "basic"
        assert state["current_inning"] == 1
        assert state["inning_half"] == "top"
        assert state["outs"] == 0
        assert state["home_score"] == 0
        assert state["away_score"] == 0
    
    def test_next_batter_top_inning(self):
        """Test moving to next batter in top of inning."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Setup game
        home_lineup = list(range(1, 10))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        manager.start_inning()
        
        # Should be first away batter
        assert manager.game_data.current_batter_id == 11
        assert manager.game_data.current_batter_index == 0
        
        # Move to next batter
        manager._next_batter()
        
        assert manager.game_data.current_batter_id == 12
        assert manager.game_data.current_batter_index == 1
    
    def test_next_batter_wraps_around(self):
        """Test that batter index wraps around after 9th batter."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Setup game
        home_lineup = list(range(1, 10))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        manager.start_inning()
        
        # Move to 9th batter
        manager.game_data.current_batter_index = 8
        manager.game_data.current_batter_id = away_lineup[8]
        
        # Next batter should wrap to index 0
        manager._next_batter()
        
        assert manager.game_data.current_batter_index == 0
        assert manager.game_data.current_batter_id == 11
    
    def test_end_inning_top_to_bottom(self):
        """Test ending top of inning transitions to bottom."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Setup game
        home_lineup = list(range(1, 10))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        manager.start_inning()
        
        # Set to top of 1st with 3 outs
        manager.game_data.outs = 3
        manager.game_data.current_state = GameState.RESULT
        
        # End inning
        manager._end_inning()
        
        assert manager.game_data.inning_half == InningHalf.BOTTOM
        assert manager.game_data.current_inning == 1
        assert manager.game_data.current_state == GameState.INNING_START
        assert manager.game_data.current_batter_index == 0
    
    def test_end_inning_bottom_to_next_inning(self):
        """Test ending bottom of inning transitions to next inning."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Setup game
        home_lineup = list(range(1, 10))
        away_lineup = list(range(11, 20))
        home_fielding = {"P": 100}
        away_fielding = {"P": 200}
        manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
        manager.start_inning()
        
        # Set to bottom of 1st with 3 outs
        manager.game_data.inning_half = InningHalf.BOTTOM
        manager.game_data.outs = 3
        manager.game_data.current_state = GameState.RESULT
        
        # End inning
        manager._end_inning()
        
        assert manager.game_data.inning_half == InningHalf.TOP
        assert manager.game_data.current_inning == 2
        assert manager.game_data.current_state == GameState.INNING_START
    
    def test_is_game_over_before_9_innings(self):
        """Test game is not over before 9 innings."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        manager.game_data.current_inning = 5
        manager.game_data.home_score = 10
        manager.game_data.away_score = 0
        
        assert manager._is_game_over() is False
    
    def test_is_game_over_after_9_home_winning(self):
        """Test game ends after 9 innings if home team is winning."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        manager.game_data.current_inning = 9
        manager.game_data.inning_half = InningHalf.BOTTOM
        manager.game_data.home_score = 5
        manager.game_data.away_score = 3
        
        assert manager._is_game_over() is True
    
    def test_is_game_over_after_9_tied_continues(self):
        """Test tied game after 9 continues to extra innings."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        manager.game_data.current_inning = 9
        manager.game_data.inning_half = InningHalf.TOP
        manager.game_data.home_score = 3
        manager.game_data.away_score = 3
        
        assert manager._is_game_over() is False
    
    def test_get_action_history(self):
        """Test getting action history."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Add some actions
        manager.game_data.action_history.append({"type": "pitch", "roll": 10})
        manager.game_data.action_history.append({"type": "swing", "roll": 15})
        
        history = manager.get_action_history()
        
        assert len(history) == 2
        assert history[0]["type"] == "pitch"
        assert history[1]["type"] == "swing"
    
    def test_get_pitch_history(self):
        """Test getting pitch history."""
        manager = GameStateManager("game-123", home_team_id=1, away_team_id=2)
        
        # Add some pitches
        manager.game_data.pitch_history.append({"roll": 10, "pitcher_command": 8})
        manager.game_data.pitch_history.append({"roll": 15, "pitcher_command": 8})
        
        history = manager.get_pitch_history()
        
        assert len(history) == 2
        assert history[0]["roll"] == 10
        assert history[1]["roll"] == 15

