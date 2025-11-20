"""
Special abilities service for MLB Showdown game.
Handles player special ability activation and usage tracking.
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from ...database.models import PlayerCard
from ..constants import SpecialAbility, SPECIAL_ABILITY_USAGE_LIMITS, ResultType


@dataclass
class AbilityUsage:
    """Tracks usage of a special ability for a player."""
    player_id: int
    ability: SpecialAbility
    uses_remaining: int
    uses_this_inning: int = 0
    total_uses: int = 0


class AbilityUsageTracker:
    """Tracks special ability usage throughout a game."""
    
    def __init__(self):
        """Initialize the ability usage tracker."""
        self.usage: Dict[Tuple[int, SpecialAbility], AbilityUsage] = {}
        self.current_inning: int = 1
    
    def initialize_player(self, player: PlayerCard) -> None:
        """
        Initialize tracking for a player's special abilities.
        
        Args:
            player: PlayerCard with special_abilities
        """
        if not player.special_abilities:
            return
        
        abilities = player.special_abilities if isinstance(player.special_abilities, list) else []
        
        for ability_str in abilities:
            try:
                ability = SpecialAbility(ability_str)
                limit = SPECIAL_ABILITY_USAGE_LIMITS.get(ability, 0)
                
                # For abilities with no limit or per-inning limit, set initial uses
                if limit == -1:  # Per-inning abilities
                    uses = 1
                elif limit == 0:  # Only with strategy cards
                    uses = 0
                else:
                    uses = limit
                
                key = (player.id, ability)
                self.usage[key] = AbilityUsage(
                    player_id=player.id,
                    ability=ability,
                    uses_remaining=uses
                )
            except ValueError:
                # Invalid ability string, skip it
                continue
    
    def can_use_ability(self, player_id: int, ability: SpecialAbility) -> Tuple[bool, Optional[str]]:
        """
        Check if a player can use a special ability.
        
        Args:
            player_id: Player ID
            ability: SpecialAbility to check
            
        Returns:
            Tuple of (can_use, error_message)
        """
        key = (player_id, ability)
        
        if key not in self.usage:
            return False, "Player does not have this ability"
        
        usage = self.usage[key]
        
        # Check if uses remaining
        if usage.uses_remaining <= 0:
            return False, "No uses remaining for this ability"
        
        # Per-inning abilities reset each inning
        if SPECIAL_ABILITY_USAGE_LIMITS[ability] == -1:
            if usage.uses_this_inning >= 1:
                return False, "Already used this inning"
        
        return True, None
    
    def use_ability(self, player_id: int, ability: SpecialAbility) -> bool:
        """
        Mark an ability as used.
        
        Args:
            player_id: Player ID
            ability: SpecialAbility that was used
            
        Returns:
            True if successfully marked as used
        """
        can_use, error = self.can_use_ability(player_id, ability)
        if not can_use:
            return False
        
        key = (player_id, ability)
        usage = self.usage[key]
        
        # Decrement uses remaining (except for per-inning abilities)
        if SPECIAL_ABILITY_USAGE_LIMITS[ability] != -1:
            usage.uses_remaining -= 1
        
        usage.uses_this_inning += 1
        usage.total_uses += 1
        
        return True
    
    def start_new_inning(self, inning: int) -> None:
        """
        Reset per-inning ability counters.
        
        Args:
            inning: New inning number
        """
        self.current_inning = inning
        
        # Reset per-inning counters
        for usage in self.usage.values():
            usage.uses_this_inning = 0
    
    def get_available_abilities(self, player_id: int) -> List[SpecialAbility]:
        """
        Get list of abilities a player can currently use.
        
        Args:
            player_id: Player ID
            
        Returns:
            List of available SpecialAbility values
        """
        available = []
        
        for (pid, ability), usage in self.usage.items():
            if pid == player_id:
                can_use, _ = self.can_use_ability(player_id, ability)
                if can_use:
                    available.append(ability)
        
        return available
    
    def get_usage_info(self, player_id: int, ability: SpecialAbility) -> Optional[AbilityUsage]:
        """Get usage information for a player's ability."""
        key = (player_id, ability)
        return self.usage.get(key)


class SpecialAbilitiesService:
    """Service for activating and applying special abilities."""
    
    def __init__(self):
        """Initialize the special abilities service."""
        self.tracker = AbilityUsageTracker()
    
    def initialize_player(self, player: PlayerCard) -> None:
        """Initialize tracking for a player."""
        self.tracker.initialize_player(player)
    
    def initialize_team(self, players: List[PlayerCard]) -> None:
        """Initialize tracking for all players on a team."""
        for player in players:
            self.initialize_player(player)
    
    def start_new_inning(self, inning: int) -> None:
        """Reset per-inning ability counters."""
        self.tracker.start_new_inning(inning)
    
    # --- Ability Activation Methods ---
    
    def use_strikeout(self, player_id: int, result_type: ResultType) -> Tuple[bool, Optional[ResultType], Optional[str]]:
        """
        Strikeout (K): Once per game, change any result to SO.
        
        Args:
            player_id: Player using the ability
            result_type: Current result type
            
        Returns:
            Tuple of (success, new_result_type, message)
        """
        can_use, error = self.tracker.can_use_ability(player_id, SpecialAbility.STRIKEOUT)
        if not can_use:
            return False, None, error
        
        if self.tracker.use_ability(player_id, SpecialAbility.STRIKEOUT):
            return True, ResultType.STRIKEOUT, "Strikeout ability activated! Result changed to strikeout."
        
        return False, None, "Failed to activate ability"
    
    def use_gold_glove(self, player_id: int, current_fielding: int) -> Tuple[bool, int, Optional[str]]:
        """
        Gold Glove (G): Once per game, add +10 to Fielding.
        
        Args:
            player_id: Player using the ability
            current_fielding: Current fielding total
            
        Returns:
            Tuple of (success, new_fielding, message)
        """
        can_use, error = self.tracker.can_use_ability(player_id, SpecialAbility.GOLD_GLOVE)
        if not can_use:
            return False, current_fielding, error
        
        if self.tracker.use_ability(player_id, SpecialAbility.GOLD_GLOVE):
            return True, current_fielding + 10, "Gold Glove ability activated! +10 fielding."
        
        return False, current_fielding, "Failed to activate ability"
    
    def use_home_run(self, player_id: int, result_type: ResultType) -> Tuple[bool, Optional[ResultType], Optional[str]]:
        """
        Home Run (HR): Once per game, change 2B or 3B to HR.
        
        Args:
            player_id: Player using the ability
            result_type: Current result type
            
        Returns:
            Tuple of (success, new_result_type, message)
        """
        if result_type not in [ResultType.DOUBLE, ResultType.TRIPLE]:
            return False, None, "Can only change doubles or triples to home runs"
        
        can_use, error = self.tracker.can_use_ability(player_id, SpecialAbility.HOME_RUN)
        if not can_use:
            return False, None, error
        
        if self.tracker.use_ability(player_id, SpecialAbility.HOME_RUN):
            return True, ResultType.HOME_RUN, "Home Run ability activated! It's a home run!"
        
        return False, None, "Failed to activate ability"
    
    def use_mvp(self, player_id: int, result_type: ResultType) -> Tuple[bool, bool, Optional[str]]:
        """
        MVP (V): Twice per game, reroll any out result.
        
        Args:
            player_id: Player using the ability
            result_type: Current result type
            
        Returns:
            Tuple of (success, should_reroll, message)
        """
        # Check if result is an out
        out_results = [ResultType.POP_UP, ResultType.STRIKEOUT, ResultType.GROUND_BALL, ResultType.FLY_BALL]
        if result_type not in out_results:
            return False, False, "Can only reroll out results"
        
        can_use, error = self.tracker.can_use_ability(player_id, SpecialAbility.MVP)
        if not can_use:
            return False, False, error
        
        if self.tracker.use_ability(player_id, SpecialAbility.MVP):
            return True, True, "MVP ability activated! Rerolling..."
        
        return False, False, "Failed to activate ability"
    
    def use_stolen_base(self, player_id: int, from_base: int, to_base: int) -> Tuple[bool, bool, Optional[str]]:
        """
        Stolen Base (SB): Once per game, steal a base without a throw (not home).
        
        Args:
            player_id: Player using the ability
            from_base: Base stealing from (1-3)
            to_base: Base stealing to (1-3, not 4)
            
        Returns:
            Tuple of (success, steal_successful, message)
        """
        if to_base == 4:
            return False, False, "Cannot steal home with this ability"
        
        if to_base != from_base + 1:
            return False, False, "Can only steal next base"
        
        can_use, error = self.tracker.can_use_ability(player_id, SpecialAbility.STOLEN_BASE)
        if not can_use:
            return False, False, error
        
        if self.tracker.use_ability(player_id, SpecialAbility.STOLEN_BASE):
            return True, True, "Stolen Base ability activated! Steal successful without throw."
        
        return False, False, "Failed to activate ability"
    
    def use_twenty_game_winner(self, player_id: int, current_control: int) -> Tuple[bool, int, Optional[str]]:
        """
        20-Game Winner (20): Once per inning, add +3 to Control before pitch.
        
        Args:
            player_id: Player using the ability
            current_control: Current control value
            
        Returns:
            Tuple of (success, new_control, message)
        """
        can_use, error = self.tracker.can_use_ability(player_id, SpecialAbility.TWENTY_GAME_WINNER)
        if not can_use:
            return False, current_control, error
        
        if self.tracker.use_ability(player_id, SpecialAbility.TWENTY_GAME_WINNER):
            return True, current_control + 3, "20-Game Winner ability activated! +3 control for this pitch."
        
        return False, current_control, "Failed to activate ability"
    
    def award_cy_young_ip(self, player_id: int, went_1_2_3: bool) -> Tuple[bool, int, Optional[str]]:
        """
        Cy Young (CY): If pitcher goes 1-2-3 in an inning, gets +1 IP.
        
        Args:
            player_id: Player to award IP to
            went_1_2_3: Whether pitcher retired side in order
            
        Returns:
            Tuple of (success, ip_bonus, message)
        """
        if not went_1_2_3:
            return False, 0, "Did not go 1-2-3 this inning"
        
        # Cy Young has no usage limit, but requires the condition
        key = (player_id, SpecialAbility.CY_YOUNG)
        if key not in self.tracker.usage:
            return False, 0, "Player does not have Cy Young ability"
        
        return True, 1, "Cy Young ability triggered! +1 IP for going 1-2-3."
    
    def use_relief_pitcher(self, player_id: int, current_control: int, current_inning: int) -> Tuple[bool, int, Optional[str]]:
        """
        Relief Pitcher (RP): Once per game, add +3 Control for full inning after 6th.
        
        Args:
            player_id: Player using the ability
            current_control: Current control value
            current_inning: Current inning number
            
        Returns:
            Tuple of (success, new_control, message)
        """
        if current_inning <= 6:
            return False, current_control, "Can only use after 6th inning"
        
        can_use, error = self.tracker.can_use_ability(player_id, SpecialAbility.RELIEF_PITCHER)
        if not can_use:
            return False, current_control, error
        
        if self.tracker.use_ability(player_id, SpecialAbility.RELIEF_PITCHER):
            return True, current_control + 3, "Relief Pitcher ability activated! +3 control for this inning."
        
        return False, current_control, "Failed to activate ability"
    
    def use_silver_slugger(self, player_id: int, result_type: ResultType) -> Tuple[bool, Optional[ResultType], Optional[str]]:
        """
        Silver Slugger (S): Once per game, change 1B or 1B+ to 2B.
        
        Args:
            player_id: Player using the ability
            result_type: Current result type
            
        Returns:
            Tuple of (success, new_result_type, message)
        """
        if result_type not in [ResultType.SINGLE, ResultType.SINGLE_PLUS]:
            return False, None, "Can only change singles to doubles"
        
        can_use, error = self.tracker.can_use_ability(player_id, SpecialAbility.SILVER_SLUGGER)
        if not can_use:
            return False, None, error
        
        if self.tracker.use_ability(player_id, SpecialAbility.SILVER_SLUGGER):
            return True, ResultType.DOUBLE, "Silver Slugger ability activated! It's a double!"
        
        return False, None, "Failed to activate ability"
    
    def get_available_abilities(self, player_id: int) -> List[SpecialAbility]:
        """Get list of abilities a player can currently use."""
        return self.tracker.get_available_abilities(player_id)
    
    def get_usage_info(self, player_id: int) -> Dict[str, Dict]:
        """
        Get usage information for all of a player's abilities.
        
        Returns:
            Dict mapping ability name to usage info
        """
        result = {}
        
        for (pid, ability), usage in self.tracker.usage.items():
            if pid == player_id:
                result[ability.value] = {
                    "uses_remaining": usage.uses_remaining,
                    "uses_this_inning": usage.uses_this_inning,
                    "total_uses": usage.total_uses,
                    "max_uses": SPECIAL_ABILITY_USAGE_LIMITS[ability]
                }
        
        return result

