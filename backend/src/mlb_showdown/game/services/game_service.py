"""
Main game service for MLB Showdown turn-based operations.
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from uuid import uuid4
from sqlalchemy.orm import Session

from ..core import GameStateManager, GameStateData
from ..constants import GameMode, GameState
from ...database.repositories import (
    GameRepository,
    GameStateRepository,
    GameEventRepository,
    GameActionRepository,
    PlayerCardRepository,
    ShowdownTeamRepository
)
from .action_system import (
    TurnAction, ActionResult, ActionType, ActionValidator
)
from .event_system import EventBus, GameEvent, GameEventFactory

logger = logging.getLogger(__name__)


class GameService:
    """High-level service for turn-based MLB Showdown game operations."""
    
    def __init__(self, db: Session, event_bus: Optional[EventBus] = None):
        self.db = db
        self.event_bus = event_bus or EventBus()
        self.action_validator = ActionValidator()
        
        # Initialize repositories
        self.game_repo = GameRepository(db)
        self.state_repo = GameStateRepository(db)
        self.event_repo = GameEventRepository(db)
        self.action_repo = GameActionRepository(db)
        self.player_card_repo = PlayerCardRepository(db)
        self.team_repo = ShowdownTeamRepository(db)
        
        # In-memory game managers (for active games)
        self.game_managers: Dict[str, GameStateManager] = {}
    
    async def execute_action(self, action: TurnAction) -> ActionResult:
        """Execute a turn action and return the result."""
        
        # Handle CREATE_GAME action first (game won't exist yet)
        if action.action_type == ActionType.CREATE_GAME:
            return await self._process_create_game(action)
        
        # Get existing game
        game = self.game_repo.get_by_game_id(action.game_id)
        if not game:
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message="Game not found"
            )
        
        # Handle START_GAME specially - it creates the game manager
        if action.action_type == ActionType.START_GAME:
            # Create a new game manager for setup games
            try:
                game_mode = GameMode[game.game_mode.upper()]
            except KeyError:
                game_mode = GameMode.BASIC
            
            game_manager = GameStateManager(action.game_id, game.home_team_id, game.away_team_id, game_mode)
            self.game_managers[action.game_id] = game_manager
            return await self._process_start_game(action, game_manager, game)
        
        # Get or load game manager for other actions
        game_manager = self._get_or_load_game_manager(action.game_id, game)
        if not game_manager:
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message="Failed to load game manager - game may not be started yet"
            )
        
        # Get current game state
        current_state = game_manager.get_game_state()
        
        # Validate action
        validation_result = self.action_validator.validate(action, current_state)
        if not validation_result.valid:
            # Create error event
            error_event = GameEventFactory.create_error_event(
                action.game_id, 
                validation_result.error or "Invalid action",
                {"action": action.action_type.value, "player_id": action.player_id}
            )
            await self.event_bus.publish_event(error_event)
            
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message=validation_result.error,
                new_game_state=current_state
            )
        
        # Process action
        try:
            result = await self._process_action(action, game_manager, game)
            
            # Publish events
            if result.events:
                await self.event_bus.publish_events(result.events)
            
            # If state changed, broadcast the new state to all connected clients
            if result.success and result.new_game_state:
                state_event = GameEvent(
                    event_type="game_state_update",
                    game_id=action.game_id,
                    data=result.new_game_state
                )
                await self.event_bus.publish_event(state_event)
            
            # Log action
            self.action_repo.create_action(
                game_id=game.id,
                action_type=action.action_type.value,
                action_data=action.parameters,
                success=result.success,
                error_message=result.error_message
            )
            
            return result
        
        except Exception as e:
            # Create error event
            error_event = GameEventFactory.create_error_event(
                action.game_id,
                str(e),
                {"action": action.action_type.value, "player_id": action.player_id}
            )
            await self.event_bus.publish_event(error_event)
            
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message=str(e),
                new_game_state=current_state
            )
    
    async def get_game_state(self, game_id: str) -> Optional[Dict[str, Any]]:
        """Get current game state."""
        game = self.game_repo.get_by_game_id(game_id)
        if not game:
            return None
        
        # For games in setup state, return a basic state structure
        if game.status == "setup":
            return {
                "game_id": game.game_id,
                "home_team_id": game.home_team_id,
                "away_team_id": game.away_team_id,
                "game_mode": game.game_mode,
                "current_state": "setup",
                "current_inning": 1,
                "inning_half": "top",
                "outs": 0,
                "home_score": 0,
                "away_score": 0,
                "bases": [None, None, None, None],
                "current_pitcher_id": None,
                "current_batter_id": None,
                "home_lineup": [],
                "away_lineup": [],
                "home_fielding": {},
                "away_fielding": {},
                "created_at": game.created_at.isoformat(),
                "last_action_at": game.last_action_at.isoformat(),
            }
        
        game_manager = self._get_or_load_game_manager(game_id, game)
        if not game_manager:
            return None
        
        return game_manager.get_game_state()
    
    async def get_available_actions(self, game_id: str, player_id: int) -> List[ActionType]:
        """Get available actions for a player in a game."""
        game = self.game_repo.get_by_game_id(game_id)
        if not game:
            return []
        
        game_manager = self._get_or_load_game_manager(game_id, game)
        if not game_manager:
            return []
        
        current_state = game_manager.get_game_state()
        return self.action_validator.get_available_actions(current_state, player_id)
    
    async def _process_action(self, action: TurnAction, game_manager: GameStateManager,
                             game: Any) -> ActionResult:
        """Process a specific action type."""
        
        if action.action_type == ActionType.START_GAME:
            return await self._process_start_game(action, game_manager, game)
        
        elif action.action_type == ActionType.PITCH:
            return await self._process_pitch(action, game_manager, game)
        
        elif action.action_type == ActionType.SWING:
            return await self._process_swing(action, game_manager, game)
        
        elif action.action_type == ActionType.CONTINUE_TURN:
            return await self._process_continue_turn(action, game_manager, game)
        
        elif action.action_type == ActionType.GET_GAME_STATE:
            return ActionResult(
                success=True,
                action_id=action.action_id,
                new_game_state=game_manager.get_game_state(),
                available_actions=await self.get_available_actions(action.game_id, action.player_id)
            )
        
        elif action.action_type == ActionType.GET_AVAILABLE_ACTIONS:
            available_actions = await self.get_available_actions(action.game_id, action.player_id)
            return ActionResult(
                success=True,
                action_id=action.action_id,
                new_game_state=game_manager.get_game_state(),
                available_actions=available_actions
            )
        
        else:
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message=f"Action type {action.action_type.value} not implemented"
            )
    
    async def _process_create_game(self, action: TurnAction) -> ActionResult:
        """Process CREATE_GAME action."""
        home_team_id = action.parameters.get("home_team_id")
        away_team_id = action.parameters.get("away_team_id")
        game_mode_str = action.parameters.get("game_mode", "basic")
        
        if not home_team_id or not away_team_id:
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message="Missing home_team_id or away_team_id"
            )
        
        # Create game ID
        game_id = action.parameters.get("game_id") or f"game_{uuid4().hex[:12]}"
        
        # Create game in database
        game = self.game_repo.create(
            game_id=game_id,
            home_team_id=home_team_id,
            away_team_id=away_team_id,
            game_mode=game_mode_str
        )
        
        # Create game manager
        try:
            game_mode = GameMode[game_mode_str.upper()]
        except KeyError:
            game_mode = GameMode.BASIC
        
        game_manager = GameStateManager(game_id, home_team_id, away_team_id, game_mode)
        self.game_managers[game_id] = game_manager
        
        return ActionResult(
            success=True,
            action_id=action.action_id,
            new_game_state=game_manager.get_game_state(),
            available_actions=await self.get_available_actions(game_id, action.player_id)
        )
    
    async def _process_start_game(self, action: TurnAction, game_manager: GameStateManager,
                                 game: Any) -> ActionResult:
        """Process START_GAME action."""
        try:
            # Get lineups from teams
            home_team = self.team_repo.get_with_roster(game.home_team_id)
            away_team = self.team_repo.get_with_roster(game.away_team_id)
            
            if not home_team or not away_team:
                return ActionResult(
                    success=False,
                    action_id=action.action_id,
                    error_message=f"Teams not found: home={home_team is not None}, away={away_team is not None}"
                )
        except Exception as e:
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message=f"Error loading teams: {str(e)}"
            )
        
        # Build lineups (take first 9 players in batting order)
        try:
            home_lineup = [tp.player_card_id for tp in sorted(
                home_team.team_players, 
                key=lambda x: x.batting_order or 999
            )[:9]]
            
            away_lineup = [tp.player_card_id for tp in sorted(
                away_team.team_players,
                key=lambda x: x.batting_order or 999
            )[:9]]
            
            if len(home_lineup) < 9 or len(away_lineup) < 9:
                return ActionResult(
                    success=False,
                    action_id=action.action_id,
                    error_message=f"Insufficient players: home={len(home_lineup)}, away={len(away_lineup)} (need 9 each)"
                )
            
            # Build fielding positions
            home_fielding = {tp.position: tp.player_card_id for tp in home_team.team_players if tp.position}
            away_fielding = {tp.position: tp.player_card_id for tp in away_team.team_players if tp.position}
            
            # Load player cards into manager
            all_card_ids = set(home_lineup + away_lineup)
            player_cards = {}
            for card_id in all_card_ids:
                card = self.player_card_repo.get_by_id(card_id)
                if card:
                    player_cards[card_id] = {
                        "id": card.id,
                        "command": card.command,
                        "outs": card.outs,
                        "chart": card.chart,
                        "speed": card.speed,
                        "positions": card.positions or {},
                    }
            
            game_manager.load_player_cards(player_cards)
            
            # Setup game
            success = game_manager.setup_game(home_lineup, away_lineup, home_fielding, away_fielding)
            
            if success:
                # Start the inning
                game_manager.start_inning()
                
                # Update game status
                self.game_repo.update_status(game.id, "in_progress")
                
                # Create state snapshot
                state = game_manager.get_game_state()
                self.state_repo.create_snapshot(
                    game_id=game.id,
                    state_data=state,
                    inning=state["current_inning"],
                    inning_half=state["inning_half"],
                    outs=state["outs"],
                    home_score=state["home_score"],
                    away_score=state["away_score"]
                )
                
                # Create game start event
                event = GameEventFactory.create_game_state_event(
                    action.game_id,
                    "in_progress",
                    "setup"
                )
                
                return ActionResult(
                    success=True,
                    action_id=action.action_id,
                    new_game_state=state,
                    events=[event],
                    available_actions=await self.get_available_actions(action.game_id, action.player_id)
                )
            else:
                return ActionResult(
                    success=False,
                    action_id=action.action_id,
                    error_message="Failed to setup game - lineup validation failed"
                )
        except Exception as e:
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message=f"Error during game setup: {str(e)}"
            )
    
    async def _process_pitch(self, action: TurnAction, game_manager: GameStateManager,
                            game: Any) -> ActionResult:
        """Process PITCH action."""
        pitch_result = game_manager.pitch()
        
        if "error" in pitch_result:
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message=pitch_result["error"]
            )
        
        # Create pitch event in database
        state = game_manager.get_game_state()
        self.event_repo.create_event(
            game_id=game.id,
            event_type="pitch",
            event_data=pitch_result,
            inning=state["current_inning"],
            inning_half=state["inning_half"],
            outs=state["outs"],
            pitcher_id=pitch_result.get("pitcher_id"),
            batter_id=pitch_result.get("batter_id")
        )
        
        # Create pitch event for broadcasting
        event = GameEventFactory.create_pitch_event(
            action.game_id,
            pitch_result["pitcher_id"],
            pitch_result["batter_id"],
            pitch_result
        )
        
        return ActionResult(
            success=True,
            action_id=action.action_id,
            new_game_state=game_manager.get_game_state(),
            events=[event],
            dice_rolls=[{
                "type": "pitch",
                "value": pitch_result["roll"],
                "total": pitch_result["pitcher_total"]
            }],
            available_actions=await self.get_available_actions(action.game_id, action.player_id)
        )
    
    async def _process_swing(self, action: TurnAction, game_manager: GameStateManager,
                            game: Any) -> ActionResult:
        """Process SWING action."""
        swing_result = game_manager.swing()
        
        if "error" in swing_result:
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message=swing_result["error"]
            )
        
        # Create swing event in database
        state = game_manager.get_game_state()
        self.event_repo.create_event(
            game_id=game.id,
            event_type="swing",
            event_data=swing_result,
            inning=state["current_inning"],
            inning_half=state["inning_half"],
            outs=state["outs"]
        )
        
        # Update game scores
        self.game_repo.update_scores(game.id, state["home_score"], state["away_score"])
        
        # Create swing event for broadcasting
        swing_event = GameEventFactory.create_swing_event(
            action.game_id,
            state["current_batter_id"],
            swing_result
        )
        
        # Create result event
        result_event = GameEventFactory.create_result_event(
            action.game_id,
            swing_result["result_data"]
        )
        
        return ActionResult(
            success=True,
            action_id=action.action_id,
            new_game_state=state,
            events=[swing_event, result_event],
            dice_rolls=[{
                "type": "swing",
                "value": swing_result["swing_roll"]
            }],
            available_actions=await self.get_available_actions(action.game_id, action.player_id)
        )
    
    async def _process_continue_turn(self, action: TurnAction, game_manager: GameStateManager,
                                    game: Any) -> ActionResult:
        """Process CONTINUE_TURN action."""
        previous_state = game_manager.get_game_state()
        
        # Handle different continuation scenarios
        if previous_state["current_state"] == GameState.INNING_START.value:
            success = game_manager.start_inning()
        elif previous_state["current_state"] == GameState.INNING_END.value:
            success = game_manager.continue_after_result()
        else:
            success = game_manager.continue_after_result()
        
        if success:
            new_state = game_manager.get_game_state()
            events = []
            
            # Check for state changes
            if new_state["current_state"] != previous_state["current_state"]:
                event = GameEventFactory.create_game_state_event(
                    action.game_id,
                    new_state["current_state"],
                    previous_state["current_state"]
                )
                events.append(event)
            
            # Check for inning changes
            if (new_state["current_inning"] != previous_state["current_inning"] or
                new_state["inning_half"] != previous_state["inning_half"]):
                event = GameEventFactory.create_inning_change_event(
                    action.game_id,
                    {
                        "inning": new_state["current_inning"],
                        "inning_half": new_state["inning_half"],
                        "previous_inning": previous_state["current_inning"],
                        "previous_inning_half": previous_state["inning_half"]
                    }
                )
                events.append(event)
            
            # Check for game end
            if new_state["current_state"] == GameState.GAME_END.value:
                winner_team_id = None
                if new_state["home_score"] > new_state["away_score"]:
                    winner_team_id = game.home_team_id
                elif new_state["away_score"] > new_state["home_score"]:
                    winner_team_id = game.away_team_id
                
                # Complete game in database
                self.game_repo.complete_game(
                    game.id,
                    winner_team_id,
                    new_state["current_inning"]
                )
                
                event = GameEventFactory.create_game_end_event(
                    action.game_id,
                    winner_team_id,
                    {"home": new_state["home_score"], "away": new_state["away_score"]}
                )
                events.append(event)
            
            return ActionResult(
                success=True,
                action_id=action.action_id,
                new_game_state=new_state,
                events=events,
                available_actions=await self.get_available_actions(action.game_id, action.player_id)
            )
        else:
            return ActionResult(
                success=False,
                action_id=action.action_id,
                error_message="Failed to continue turn"
            )
    
    def _get_or_load_game_manager(self, game_id: str, game: Any) -> Optional[GameStateManager]:
        """Get existing game manager or load from database."""
        if game_id in self.game_managers:
            return self.game_managers[game_id]
        
        # If game is in setup, don't create manager yet
        if game.status == "setup":
            return None
        
        # Load from latest snapshot
        snapshot = self.state_repo.get_latest_snapshot(game.id)
        if snapshot:
            # Reconstruct game manager from snapshot
            try:
                game_mode = GameMode[game.game_mode.upper()]
            except KeyError:
                game_mode = GameMode.BASIC
            
            game_manager = GameStateManager(game_id, game.home_team_id, game.away_team_id, game_mode)
            
            # Restore state from snapshot
            state_data = snapshot.state_data
            if state_data:
                # TODO: Fully restore state from snapshot
                # For now, just create the manager
                pass
            
            # Load player cards from teams
            self._load_player_cards_for_manager(game_manager, game)
            
            self.game_managers[game_id] = game_manager
            return game_manager
        
        # No snapshot but game exists - might be started but no snapshot yet
        # Create new manager
        try:
            game_mode = GameMode[game.game_mode.upper()]
        except KeyError:
            game_mode = GameMode.BASIC
        
        game_manager = GameStateManager(game_id, game.home_team_id, game.away_team_id, game_mode)
        
        # Load player cards from teams
        self._load_player_cards_for_manager(game_manager, game)
        
        self.game_managers[game_id] = game_manager
        return game_manager
    
    def _load_player_cards_for_manager(self, game_manager: GameStateManager, game: Any) -> None:
        """Load player cards from teams into game manager cache."""
        try:
            # Load teams
            home_team = self.team_repo.get_with_roster(game.home_team_id)
            away_team = self.team_repo.get_with_roster(game.away_team_id)
            
            if not home_team or not away_team:
                return
            
            # Get all card IDs from both teams
            all_card_ids = set()
            for tp in home_team.team_players:
                all_card_ids.add(tp.player_card_id)
            for tp in away_team.team_players:
                all_card_ids.add(tp.player_card_id)
            
            # Load player cards into cache
            player_cards = {}
            for card_id in all_card_ids:
                card = self.player_card_repo.get_by_id(card_id)
                if card:
                    player_cards[card_id] = {
                        "id": card.id,
                        "command": card.command,
                        "outs": card.outs,
                        "chart": card.chart,
                        "speed": card.speed,
                        "positions": card.positions or {},
                    }
            
            game_manager.load_player_cards(player_cards)
            logger.info(f"Loaded {len(player_cards)} player cards for game {game.game_id}")
        except Exception as e:
            # Log error but don't fail - manager was created
            logger.error(f"Failed to load player cards for game {game.game_id}: {e}", exc_info=True)

