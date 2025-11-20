"""
Core calculation logic for generating Showdown cards from MLB statistics.

This is a simplified, refactored version of the card bot calculation logic,
focused on maintainability and testability.
"""
import math
from typing import Dict, List, Optional, Tuple

from mlb_showdown.cards.constants import (
    BASELINE_HITTER,
    BASELINE_PITCHER,
    PlayerType,
    PlayerSubType,
    Position,
    SetYear,
)
from mlb_showdown.cards.models import CardResult, ChartData, PlayerStats


class CardCalculator:
    """
    Calculate Showdown card stats from real MLB statistics.
    """
    
    def __init__(self, set_year: SetYear = SetYear._2001):
        """
        Initialize calculator with a specific set year.
        
        Args:
            set_year: The Showdown set year to use for calculations
        """
        self.set_year = set_year
        self.is_expanded = set_year in [SetYear.EXPANDED, SetYear._2005]
        
    def calculate_card(
        self,
        stats: PlayerStats,
        player_type: PlayerType,
        season: int,
    ) -> CardResult:
        """
        Calculate a complete Showdown card from MLB statistics.
        
        Args:
            stats: Real MLB statistics
            player_type: Whether player is hitter or pitcher
            season: MLB season year
            
        Returns:
            Complete card calculation result
        """
        if player_type == PlayerType.HITTER:
            return self._calculate_hitter_card(stats, season)
        else:
            return self._calculate_pitcher_card(stats, season)
    
    def _calculate_hitter_card(self, stats: PlayerStats, season: int) -> CardResult:
        """Calculate card for a hitter."""
        # Determine command and outs
        command, outs = self._calculate_command_outs_hitter(stats)
        
        # Calculate chart
        chart = self._calculate_hitter_chart(stats, command, outs)
        
        # Calculate speed
        speed = self._calculate_speed(stats, is_pitcher=False)
        
        # Determine positions and fielding
        positions, fielding = self._calculate_fielding(stats)
        
        # Calculate points
        points = self._calculate_points_hitter(
            command, outs, chart, speed, fielding, stats
        )
        
        # Calculate projected stats for accuracy
        proj_obp, proj_slg = self._project_stats(
            chart, command, is_pitcher=False
        )
        
        return CardResult(
            player_type=PlayerType.HITTER,
            positions=positions,
            command=command,
            outs=outs,
            chart=chart,
            speed=speed,
            fielding=fielding,
            points=points,
            projected_obp=proj_obp,
            projected_slg=proj_slg,
            projected_ops=proj_obp + proj_slg if proj_obp and proj_slg else None,
        )
    
    def _calculate_pitcher_card(self, stats: PlayerStats, season: int) -> CardResult:
        """Calculate card for a pitcher."""
        # Determine player sub-type
        player_sub_type = self._determine_pitcher_type(stats)
        
        # Determine command and outs
        command, outs = self._calculate_command_outs_pitcher(stats)
        
        # Calculate chart
        chart = self._calculate_pitcher_chart(stats, command, outs)
        
        # Calculate IP
        ip = self._calculate_ip(stats, player_sub_type)
        
        # Calculate points
        points = self._calculate_points_pitcher(
            command, outs, chart, ip, stats
        )
        
        # Calculate projected stats
        proj_obp, proj_slg = self._project_stats(
            chart, command, is_pitcher=True
        )
        
        return CardResult(
            player_type=PlayerType.PITCHER,
            player_sub_type=player_sub_type,
            positions=[Position.SP if player_sub_type == PlayerSubType.STARTER else Position.RP],
            command=command,
            outs=outs,
            chart=chart,
            ip=ip,
            speed=10,  # Pitchers default to speed 10
            points=points,
            projected_obp=proj_obp,
            projected_slg=proj_slg,
            projected_ops=proj_obp + proj_slg if proj_obp and proj_slg else None,
        )
    
    def _calculate_command_outs_hitter(
        self, stats: PlayerStats
    ) -> Tuple[int, int]:
        """
        Determine optimal command (on-base) and outs for a hitter.
        
        This tries multiple command/out combinations and picks the most accurate.
        """
        obp = stats.obp or 0.300
        
        # Map OBP to approximate command (simplified from card bot logic)
        if self.set_year in [SetYear._2000, SetYear._2001, SetYear.CLASSIC]:
            # Classic sets: lower command, fewer outs
            command = max(4, min(12, int(4 + (obp - 0.250) * 30)))
            outs = max(1, min(6, int(3 + (0.350 - obp) * 10)))
        else:
            # Expanded sets: higher command, more outs
            command = max(7, min(16, int(7 + (obp - 0.250) * 35)))
            outs = max(3, min(10, int(5 + (0.350 - obp) * 20)))
        
        return command, outs
    
    def _calculate_command_outs_pitcher(
        self, stats: PlayerStats
    ) -> Tuple[int, int]:
        """Determine optimal command (control) and outs for a pitcher."""
        obp_against = stats.obp_against or stats.obp or 0.330
        
        # Map OBP against to approximate command/outs
        if self.set_year in [SetYear._2000, SetYear._2001, SetYear.CLASSIC]:
            command = max(10, min(20, int(20 - (obp_against - 0.280) * 40)))
            outs = max(1, min(6, int(3 + (obp_against - 0.280) * 12)))
        else:
            command = max(10, min(20, int(20 - (obp_against - 0.280) * 35)))
            outs = max(3, min(10, int(5 + (obp_against - 0.280) * 20)))
        
        return command, outs
    
    def _calculate_hitter_chart(
        self, stats: PlayerStats, command: int, outs: int
    ) -> ChartData:
        """Calculate chart results for a hitter."""
        # Normalize stats to per 400 PA
        pa = stats.pa or 500
        multiplier = 400 / pa if pa > 0 else 1.0
        
        # Get hit counts
        hr = int((stats.hr or 0) * multiplier)
        doubles = int((stats.doubles or 0) * multiplier)
        triples = int((stats.triples or 0) * multiplier)
        bb = int((stats.bb or 0) * multiplier)
        so = int((stats.so or 0) * multiplier)
        
        # Simple chart distribution (simplified from card bot)
        chart = ChartData()
        chart.hr = max(0, min(10, hr // 3))
        chart.triple = max(0, min(2, triples // 3))
        chart.double = max(0, min(12, doubles // 4))
        chart.bb = max(0, min(12, bb // 10))
        chart.so = max(0, min(outs, so // 15))
        
        # Distribute remaining outs between GB and FB
        remaining_outs = outs - chart.so
        chart.gb = remaining_outs // 2
        chart.fb = remaining_outs - chart.gb
        
        # Calculate singles (fills remaining chart slots)
        total_used = (chart.so + chart.gb + chart.fb + chart.bb + 
                     chart.double + chart.triple + chart.hr)
        chart.single = max(0, 20 - total_used)
        
        return chart
    
    def _calculate_pitcher_chart(
        self, stats: PlayerStats, command: int, outs: int
    ) -> ChartData:
        """Calculate chart results for a pitcher."""
        # Get opponent hitting stats (normalized to 400 PA)
        pa = stats.pa or 500
        multiplier = 400 / pa if pa > 0 else 1.0
        
        hr = int((stats.hr or 0) * multiplier)
        doubles = int((stats.doubles or 0) * multiplier)
        bb = int((stats.bb or 0) * multiplier)
        so = int((stats.so or 0) * multiplier)
        
        # Simple chart distribution
        chart = ChartData()
        chart.hr = max(0, min(6, hr // 4))
        chart.double = max(0, min(8, doubles // 5))
        chart.bb = max(0, min(12, bb // 10))
        chart.so = max(0, min(8, so // 20))
        chart.pu = min(2, outs // 4)
        
        # Distribute remaining outs
        remaining_outs = outs - chart.so - chart.pu
        chart.gb = (remaining_outs * 6) // 10  # 60% GB
        chart.fb = remaining_outs - chart.gb
        
        # Calculate singles
        total_used = (chart.pu + chart.so + chart.gb + chart.fb + 
                     chart.bb + chart.double + chart.hr)
        chart.single = max(0, 20 - total_used)
        
        return chart
    
    def _calculate_speed(self, stats: PlayerStats, is_pitcher: bool) -> int:
        """Calculate speed rating."""
        if is_pitcher:
            return 10
        
        # Use stolen bases as primary metric (simplified)
        sb = stats.sb or 0
        pa = stats.pa or 500
        
        # SB per 650 PA
        sb_rate = (sb / pa) * 650 if pa > 0 else 0
        
        # Map to speed (8-28 range)
        if sb_rate < 5:
            speed = 10
        elif sb_rate < 10:
            speed = 12
        elif sb_rate < 20:
            speed = 15
        elif sb_rate < 30:
            speed = 18
        elif sb_rate < 45:
            speed = 22
        else:
            speed = 25
        
        return max(8, min(28, speed))
    
    def _calculate_fielding(
        self, stats: PlayerStats
    ) -> Tuple[List[Position], Optional[Dict[Position, int]]]:
        """Determine positions and fielding ratings."""
        positions = []
        fielding = {}
        
        # Simple position determination (would need game log data for full implementation)
        if stats.pos:
            try:
                pos = Position(stats.pos.upper())
                positions.append(pos)
                # Default fielding rating (would calculate from defensive metrics in full version)
                fielding[pos] = 0
            except ValueError:
                positions.append(Position.DH)
        else:
            positions.append(Position.DH)
        
        return positions, fielding if fielding else None
    
    def _calculate_ip(self, stats: PlayerStats, sub_type: PlayerSubType) -> int:
        """Calculate innings pitched rating."""
        if not stats.ip or not stats.g:
            return 5
        
        if sub_type == PlayerSubType.STARTER:
            # IP per start
            gs = stats.gs or stats.g
            ip_per_start = stats.ip / gs if gs > 0 else 5
            return max(4, min(9, int(ip_per_start)))
        else:
            # IP per relief appearance
            relief_g = stats.g - (stats.gs or 0)
            if relief_g > 0:
                ip_per_appearance = stats.ip / relief_g
                return max(1, min(4, int(ip_per_appearance)))
            return 2
    
    def _determine_pitcher_type(self, stats: PlayerStats) -> PlayerSubType:
        """Determine if pitcher is starter, reliever, or closer."""
        if not stats.g:
            return PlayerSubType.STARTER
        
        gs_pct = (stats.gs or 0) / stats.g if stats.g > 0 else 0
        
        if gs_pct >= 0.4:
            return PlayerSubType.STARTER
        elif (stats.sv or 0) >= 10:
            return PlayerSubType.CLOSER
        else:
            return PlayerSubType.RELIEVER
    
    def _calculate_points_hitter(
        self,
        command: int,
        outs: int,
        chart: ChartData,
        speed: Optional[int],
        fielding: Optional[Dict[Position, int]],
        stats: PlayerStats,
    ) -> int:
        """Calculate point value for a hitter."""
        # Simplified points calculation (full version much more complex)
        points = 0
        
        # Command/OBP value
        obp = stats.obp or 0.300
        points += int((obp - 0.250) * 400)
        
        # Power value
        slg = stats.slg or 0.400
        points += int((slg - 0.350) * 300)
        
        # Speed value
        if speed:
            points += int((speed - 10) * 3)
        
        # Base minimum
        points += 100
        
        return max(50, min(1000, points))
    
    def _calculate_points_pitcher(
        self,
        command: int,
        outs: int,
        chart: ChartData,
        ip: int,
        stats: PlayerStats,
    ) -> int:
        """Calculate point value for a pitcher."""
        # Simplified points calculation
        points = 0
        
        # Control/OBP against value
        obp_against = stats.obp_against or 0.330
        points += int((0.380 - obp_against) * 500)
        
        # IP value
        points += ip * 10
        
        # Base minimum
        points += 100
        
        return max(50, min(800, points))
    
    def _project_stats(
        self, chart: ChartData, command: int, is_pitcher: bool
    ) -> Tuple[Optional[float], Optional[float]]:
        """Project OBP and SLG from chart."""
        # Simplified projection (full version accounts for opponent charts)
        total_results = 20
        
        # Calculate OBP
        hits = chart.single + chart.single_plus + chart.double + chart.triple + chart.hr
        walks = chart.bb
        obp = (hits + walks) / total_results if total_results > 0 else 0.300
        
        # Calculate SLG
        total_bases = (
            chart.single + chart.single_plus + 
            (chart.double * 2) + 
            (chart.triple * 3) + 
            (chart.hr * 4)
        )
        slg = total_bases / total_results if total_results > 0 else 0.400
        
        # Adjust for command advantage
        if is_pitcher:
            obp = obp * 1.2  # Pitchers face lower command hitters
            slg = slg * 1.2
        else:
            obp = obp * 0.9  # Hitters face higher command pitchers
            slg = slg * 0.9
        
        return round(obp, 3), round(slg, 3)

