"""
Pitcher fatigue service for MLB Showdown game.
Tracks innings pitched and applies fatigue penalties.
"""

from typing import Dict, Optional
from dataclasses import dataclass
from ...database.models import PlayerCard


@dataclass
class PitcherStats:
    """Tracks a pitcher's statistics during a game."""
    pitcher_id: int
    innings_pitched: float  # Tracks partial innings (0.0, 0.1, 0.2, etc.)
    outs_recorded: int
    runs_charged: int
    max_ip: int  # Maximum IP before fatigue
    fatigue_penalty: int = 0  # Current fatigue penalty


class PitcherFatigueService:
    """Service for tracking pitcher fatigue and applying penalties."""
    
    def __init__(self):
        """Initialize the pitcher fatigue service."""
        self.pitcher_stats: Dict[int, PitcherStats] = {}
        self.current_pitcher_when_batter_reached: Dict[int, int] = {}  # batter_id -> pitcher_id
    
    def initialize_pitcher(self, pitcher: PlayerCard) -> None:
        """
        Initialize tracking for a pitcher.
        
        Args:
            pitcher: PlayerCard of the pitcher
        """
        if pitcher.id not in self.pitcher_stats:
            max_ip = pitcher.innings_pitched or 6  # Default to 6 if not set
            self.pitcher_stats[pitcher.id] = PitcherStats(
                pitcher_id=pitcher.id,
                innings_pitched=0.0,
                outs_recorded=0,
                runs_charged=0,
                max_ip=max_ip
            )
    
    def record_out(self, pitcher_id: int) -> None:
        """
        Record an out for a pitcher.
        
        Args:
            pitcher_id: ID of the pitcher
        """
        if pitcher_id not in self.pitcher_stats:
            return
        
        stats = self.pitcher_stats[pitcher_id]
        stats.outs_recorded += 1
        
        # Update IP (3 outs = 1 inning)
        stats.innings_pitched = stats.outs_recorded / 3.0
        
        # Calculate fatigue penalty
        innings_over = int(stats.innings_pitched) - stats.max_ip
        if innings_over > 0:
            stats.fatigue_penalty = innings_over
        else:
            stats.fatigue_penalty = 0
    
    def record_batter_reached_base(self, pitcher_id: int, batter_id: int) -> None:
        """
        Record that a batter reached base against this pitcher.
        Used for charging runs later.
        
        Args:
            pitcher_id: ID of the pitcher
            batter_id: ID of the batter (player_card_id on base)
        """
        self.current_pitcher_when_batter_reached[batter_id] = pitcher_id
    
    def charge_run(self, batter_id: int) -> Optional[int]:
        """
        Charge a run to the pitcher responsible for the batter.
        
        Args:
            batter_id: ID of the batter who scored (player_card_id)
            
        Returns:
            ID of pitcher charged, or None if not tracked
        """
        pitcher_id = self.current_pitcher_when_batter_reached.get(batter_id)
        if pitcher_id and pitcher_id in self.pitcher_stats:
            self.pitcher_stats[pitcher_id].runs_charged += 1
            return pitcher_id
        return None
    
    def remove_batter_from_base(self, batter_id: int) -> None:
        """
        Remove tracking for a batter (when they're out or removed from game).
        
        Args:
            batter_id: ID of the batter
        """
        if batter_id in self.current_pitcher_when_batter_reached:
            del self.current_pitcher_when_batter_reached[batter_id]
    
    def get_fatigue_penalty(self, pitcher_id: int) -> int:
        """
        Get the current fatigue penalty for a pitcher.
        
        Args:
            pitcher_id: ID of the pitcher
            
        Returns:
            Fatigue penalty (subtracted from pitch rolls)
        """
        if pitcher_id not in self.pitcher_stats:
            return 0
        
        return self.pitcher_stats[pitcher_id].fatigue_penalty
    
    def get_pitcher_stats(self, pitcher_id: int) -> Optional[PitcherStats]:
        """Get statistics for a pitcher."""
        return self.pitcher_stats.get(pitcher_id)
    
    def is_pitcher_fatigued(self, pitcher_id: int) -> bool:
        """Check if a pitcher is fatigued (over their IP limit)."""
        stats = self.get_pitcher_stats(pitcher_id)
        if not stats:
            return False
        
        return int(stats.innings_pitched) > stats.max_ip
    
    def get_innings_remaining(self, pitcher_id: int) -> float:
        """
        Get how many innings a pitcher can safely pitch before fatigue.
        
        Args:
            pitcher_id: ID of the pitcher
            
        Returns:
            Innings remaining (negative if already fatigued)
        """
        stats = self.get_pitcher_stats(pitcher_id)
        if not stats:
            return 0.0
        
        return float(stats.max_ip) - stats.innings_pitched
    
    def apply_expert_run_penalty(self, pitcher_id: int) -> None:
        """
        Apply expert mode penalty: -1 IP per 3 runs charged.
        
        Args:
            pitcher_id: ID of the pitcher
        """
        stats = self.get_pitcher_stats(pitcher_id)
        if not stats:
            return
        
        # Calculate IP reduction based on runs
        ip_reduction = stats.runs_charged // 3
        
        # Update max IP
        stats.max_ip = max(0, stats.max_ip - ip_reduction)
        
        # Recalculate fatigue penalty
        innings_over = int(stats.innings_pitched) - stats.max_ip
        if innings_over > 0:
            stats.fatigue_penalty = innings_over
        else:
            stats.fatigue_penalty = 0
    
    def get_formatted_ip(self, pitcher_id: int) -> str:
        """
        Get formatted IP string (e.g., "5.2" for 5 and 2/3 innings).
        
        Args:
            pitcher_id: ID of the pitcher
            
        Returns:
            Formatted IP string
        """
        stats = self.get_pitcher_stats(pitcher_id)
        if not stats:
            return "0.0"
        
        # Convert decimal IP to standard notation
        full_innings = int(stats.innings_pitched)
        partial = stats.innings_pitched - full_innings
        
        if partial < 0.17:  # 0 outs
            return f"{full_innings}.0"
        elif partial < 0.5:  # 1 out
            return f"{full_innings}.1"
        else:  # 2 outs
            return f"{full_innings}.2"


class ExpertModeFeatures:
    """Handles expert mode features like intentional walks and sacrifice bunts."""
    
    @staticmethod
    def can_intentional_walk(outs: int, bases: list) -> tuple[bool, Optional[str]]:
        """
        Check if an intentional walk is allowed.
        
        Args:
            outs: Current number of outs
            bases: Current base situation
            
        Returns:
            Tuple of (allowed, error_message)
        """
        # Always allowed before pitch in expert mode
        return True, None
    
    @staticmethod
    def can_sacrifice_bunt(outs: int, bases: list, was_intentionally_walked: bool) -> tuple[bool, Optional[str]]:
        """
        Check if a sacrifice bunt is allowed.
        
        Args:
            outs: Current number of outs
            bases: Current base situation
            was_intentionally_walked: Whether batter was just intentionally walked
            
        Returns:
            Tuple of (allowed, error_message)
        """
        # Can't bunt if runner on third (unless strategy card allows)
        if bases[3] is not None:
            return False, "Cannot sacrifice bunt with runner on third base"
        
        # Can't bunt if just intentionally walked
        if was_intentionally_walked:
            return False, "Cannot sacrifice bunt after being intentionally walked"
        
        return True, None
    
    @staticmethod
    def get_out_of_position_fielding(player_qualifies_at_1b: bool, player_qualifies_anywhere: bool) -> int:
        """
        Get fielding penalty for playing first base out of position.
        
        Args:
            player_qualifies_at_1b: Whether player qualifies at first base
            player_qualifies_anywhere: Whether player qualifies at any position
            
        Returns:
            Fielding value (negative for penalty)
        """
        if player_qualifies_at_1b:
            return 0  # No penalty, player qualifies
        elif player_qualifies_anywhere:
            return -1  # Plays a position but not 1B
        else:
            return -2  # Doesn't qualify at any position (DH playing 1B)

