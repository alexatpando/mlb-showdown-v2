"""
Substitution service for MLB Showdown game.
Handles player substitutions with proper validation.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from ...database.models import PlayerCard
from ..constants import Position, PlayerType, MIN_INNINGS_BEFORE_PITCHER_REMOVAL, MAX_RUNS_BEFORE_PITCHER_REMOVAL


class SubstitutionType(Enum):
    """Types of substitutions."""
    PITCHING_CHANGE = "pitching_change"
    PINCH_HITTER = "pinch_hitter"
    PINCH_RUNNER = "pinch_runner"
    DEFENSIVE_REPLACEMENT = "defensive_replacement"


@dataclass
class Substitution:
    """Represents a player substitution."""
    substitution_type: SubstitutionType
    old_player_id: int
    new_player_id: int
    position: Optional[Position] = None
    batting_order_spot: Optional[int] = None
    inning: int = 0
    was_forced: bool = False  # True if forced by runs or strategy card


class SubstitutionValidator:
    """Validates substitutions according to MLB Showdown rules."""
    
    def __init__(self):
        """Initialize the substitution validator."""
        self.substitutions_made: List[Substitution] = []
        self.players_removed: set[int] = set()  # Track players who can't return
    
    def can_make_pitching_change(
        self,
        current_pitcher: PlayerCard,
        new_pitcher: PlayerCard,
        current_inning: int,
        runs_allowed: int,
        forced: bool = False
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate a pitching change.
        
        Args:
            current_pitcher: Current pitcher
            new_pitcher: Proposed new pitcher
            current_inning: Current inning number
            runs_allowed: Runs allowed by current pitcher
            forced: True if forced by strategy card
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Can always change if forced
        if forced:
            return True, None
        
        # Check if starter can be removed
        if current_pitcher.player_type == PlayerType.STARTER:
            # Must be after 4th inning OR have given up 10+ runs
            if current_inning <= MIN_INNINGS_BEFORE_PITCHER_REMOVAL and runs_allowed < MAX_RUNS_BEFORE_PITCHER_REMOVAL:
                return False, f"Cannot remove starter before inning {MIN_INNINGS_BEFORE_PITCHER_REMOVAL + 1} (unless 10+ runs allowed)"
        
        # New pitcher must be reliever or closer (not another starter)
        if new_pitcher.player_type == PlayerType.STARTER:
            return False, "Cannot bring in another starter as relief"
        
        # Check if new pitcher was already removed from game
        if new_pitcher.id in self.players_removed:
            return False, f"{new_pitcher.name} has already been removed from the game"
        
        return True, None
    
    def can_make_pinch_hit(
        self,
        old_player: PlayerCard,
        new_player: PlayerCard,
        batting_order_spot: int
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate a pinch hitter substitution.
        
        Args:
            old_player: Player being replaced
            new_player: Pinch hitter
            batting_order_spot: Position in batting order
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if old player was already removed
        if old_player.id in self.players_removed:
            return False, f"{old_player.name} has already been removed from the game"
        
        # Check if new player was already removed
        if new_player.id in self.players_removed:
            return False, f"{new_player.name} has already been removed from the game"
        
        # Batting order spot must be valid
        if batting_order_spot < 1 or batting_order_spot > 9:
            return False, "Invalid batting order spot"
        
        return True, None
    
    def can_make_pinch_run(
        self,
        old_runner: PlayerCard,
        new_runner: PlayerCard,
        base: int
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate a pinch runner substitution.
        
        Args:
            old_runner: Player being replaced on base
            new_runner: Pinch runner
            base: Base number (1-3)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if old player was already removed
        if old_runner.id in self.players_removed:
            return False, f"{old_runner.name} has already been removed from the game"
        
        # Check if new player was already removed
        if new_runner.id in self.players_removed:
            return False, f"{new_runner.name} has already been removed from the game"
        
        # Base must be valid
        if base < 1 or base > 3:
            return False, "Invalid base for pinch runner"
        
        return True, None
    
    def can_make_defensive_replacement(
        self,
        old_player: PlayerCard,
        new_player: PlayerCard,
        position: Position
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate a defensive replacement.
        
        Args:
            old_player: Player being replaced
            new_player: Defensive replacement
            position: Position to play
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        # Check if old player was already removed
        if old_player.id in self.players_removed:
            return False, f"{old_player.name} has already been removed from the game"
        
        # Check if new player was already removed
        if new_player.id in self.players_removed:
            return False, f"{new_player.name} has already been removed from the game"
        
        return True, None
    
    def record_substitution(self, substitution: Substitution) -> None:
        """
        Record a substitution after it's been made.
        
        Args:
            substitution: Substitution that was made
        """
        self.substitutions_made.append(substitution)
        self.players_removed.add(substitution.old_player_id)
    
    def get_substitutions_by_type(self, sub_type: SubstitutionType) -> List[Substitution]:
        """Get all substitutions of a specific type."""
        return [sub for sub in self.substitutions_made if sub.substitution_type == sub_type]
    
    def get_substitutions_by_inning(self, inning: int) -> List[Substitution]:
        """Get all substitutions made in a specific inning."""
        return [sub for sub in self.substitutions_made if sub.inning == inning]


class SubstitutionService:
    """Service for managing player substitutions."""
    
    def __init__(self):
        """Initialize the substitution service."""
        self.validator = SubstitutionValidator()
        self.current_runs_by_pitcher: Dict[int, int] = {}  # Track runs charged to each pitcher
    
    def charge_run_to_pitcher(self, pitcher_id: int) -> None:
        """
        Charge a run to a pitcher.
        
        Args:
            pitcher_id: ID of pitcher to charge run to
        """
        if pitcher_id not in self.current_runs_by_pitcher:
            self.current_runs_by_pitcher[pitcher_id] = 0
        self.current_runs_by_pitcher[pitcher_id] += 1
    
    def get_runs_charged(self, pitcher_id: int) -> int:
        """Get the number of runs charged to a pitcher."""
        return self.current_runs_by_pitcher.get(pitcher_id, 0)
    
    def make_pitching_change(
        self,
        current_pitcher: PlayerCard,
        new_pitcher: PlayerCard,
        current_inning: int,
        forced: bool = False
    ) -> Tuple[bool, Optional[Substitution], Optional[str]]:
        """
        Execute a pitching change.
        
        Args:
            current_pitcher: Current pitcher
            new_pitcher: New pitcher
            current_inning: Current inning
            forced: True if forced by strategy card
            
        Returns:
            Tuple of (success, substitution, error_message)
        """
        runs_allowed = self.get_runs_charged(current_pitcher.id)
        
        can_change, error = self.validator.can_make_pitching_change(
            current_pitcher,
            new_pitcher,
            current_inning,
            runs_allowed,
            forced
        )
        
        if not can_change:
            return False, None, error
        
        substitution = Substitution(
            substitution_type=SubstitutionType.PITCHING_CHANGE,
            old_player_id=current_pitcher.id,
            new_player_id=new_pitcher.id,
            position=Position.PITCHER,
            inning=current_inning,
            was_forced=forced
        )
        
        self.validator.record_substitution(substitution)
        return True, substitution, None
    
    def make_pinch_hit(
        self,
        old_player: PlayerCard,
        new_player: PlayerCard,
        batting_order_spot: int,
        current_inning: int
    ) -> Tuple[bool, Optional[Substitution], Optional[str]]:
        """
        Execute a pinch hitter substitution.
        
        Args:
            old_player: Player being replaced
            new_player: Pinch hitter
            batting_order_spot: Position in batting order (1-9)
            current_inning: Current inning
            
        Returns:
            Tuple of (success, substitution, error_message)
        """
        can_sub, error = self.validator.can_make_pinch_hit(old_player, new_player, batting_order_spot)
        
        if not can_sub:
            return False, None, error
        
        substitution = Substitution(
            substitution_type=SubstitutionType.PINCH_HITTER,
            old_player_id=old_player.id,
            new_player_id=new_player.id,
            batting_order_spot=batting_order_spot,
            inning=current_inning
        )
        
        self.validator.record_substitution(substitution)
        return True, substitution, None
    
    def make_pinch_run(
        self,
        old_runner: PlayerCard,
        new_runner: PlayerCard,
        base: int,
        batting_order_spot: int,
        current_inning: int
    ) -> Tuple[bool, Optional[Substitution], Optional[str]]:
        """
        Execute a pinch runner substitution.
        
        Args:
            old_runner: Player on base being replaced
            new_runner: Pinch runner
            base: Base number (1-3)
            batting_order_spot: Position in batting order
            current_inning: Current inning
            
        Returns:
            Tuple of (success, substitution, error_message)
        """
        can_sub, error = self.validator.can_make_pinch_run(old_runner, new_runner, base)
        
        if not can_sub:
            return False, None, error
        
        substitution = Substitution(
            substitution_type=SubstitutionType.PINCH_RUNNER,
            old_player_id=old_runner.id,
            new_player_id=new_runner.id,
            batting_order_spot=batting_order_spot,
            inning=current_inning
        )
        
        self.validator.record_substitution(substitution)
        return True, substitution, None
    
    def make_defensive_replacement(
        self,
        old_player: PlayerCard,
        new_player: PlayerCard,
        position: Position,
        batting_order_spot: int,
        current_inning: int
    ) -> Tuple[bool, Optional[Substitution], Optional[str]]:
        """
        Execute a defensive replacement.
        
        Args:
            old_player: Player being replaced
            new_player: Defensive replacement
            position: Position to play
            batting_order_spot: Position in batting order
            current_inning: Current inning
            
        Returns:
            Tuple of (success, substitution, error_message)
        """
        can_sub, error = self.validator.can_make_defensive_replacement(old_player, new_player, position)
        
        if not can_sub:
            return False, None, error
        
        substitution = Substitution(
            substitution_type=SubstitutionType.DEFENSIVE_REPLACEMENT,
            old_player_id=old_player.id,
            new_player_id=new_player.id,
            position=position,
            batting_order_spot=batting_order_spot,
            inning=current_inning
        )
        
        self.validator.record_substitution(substitution)
        return True, substitution, None
    
    def get_all_substitutions(self) -> List[Substitution]:
        """Get all substitutions made in the game."""
        return self.validator.substitutions_made
    
    def get_removed_players(self) -> set[int]:
        """Get set of player IDs that have been removed from the game."""
        return self.validator.players_removed
    
    def is_player_removed(self, player_id: int) -> bool:
        """Check if a player has been removed from the game."""
        return player_id in self.validator.players_removed

