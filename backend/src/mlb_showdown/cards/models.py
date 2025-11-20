"""
Pydantic models for card generation and calculation.
"""
from typing import Dict, List, Optional
from pydantic import BaseModel, Field

from mlb_showdown.cards.constants import PlayerType, PlayerSubType, Position, SetYear


class PlayerStats(BaseModel):
    """
    Real MLB statistics for a player.
    """
    # Batting stats
    pa: Optional[int] = None  # Plate appearances
    ab: Optional[int] = None  # At bats
    h: Optional[int] = None   # Hits
    doubles: Optional[int] = Field(default=None, alias="2b")
    triples: Optional[int] = Field(default=None, alias="3b")
    hr: Optional[int] = None  # Home runs
    bb: Optional[int] = None  # Walks
    so: Optional[int] = None  # Strikeouts
    sb: Optional[int] = None  # Stolen bases
    
    # Rate stats
    avg: Optional[float] = None  # Batting average
    obp: Optional[float] = None  # On-base percentage
    slg: Optional[float] = None  # Slugging percentage
    ops: Optional[float] = None  # On-base plus slugging
    
    # Pitching stats
    ip: Optional[float] = None  # Innings pitched
    er: Optional[int] = None    # Earned runs
    era: Optional[float] = None  # Earned run average
    whip: Optional[float] = None  # Walks + hits per inning pitched
    w: Optional[int] = None      # Wins
    l: Optional[int] = None      # Losses
    sv: Optional[int] = None     # Saves
    g: Optional[int] = None      # Games
    gs: Optional[int] = None     # Games started
    
    # Opponent batting (for pitchers)
    ba_against: Optional[float] = None
    obp_against: Optional[float] = None
    slg_against: Optional[float] = None
    
    # Fielding
    pos: Optional[str] = None  # Primary position
    g_by_position: Optional[Dict[str, int]] = None  # Games by position
    
    # Advanced metrics
    sprint_speed: Optional[float] = None  # Baseball Savant sprint speed
    outs_above_avg: Optional[float] = None  # Outs above average (fielding)
    drs: Optional[float] = None  # Defensive runs saved
    
    class Config:
        populate_by_name = True


class ChartData(BaseModel):
    """
    Chart results for a player card.
    """
    # Result counts (how many slots on the 20-sided die)
    pu: int = 0  # Pop-up (pitchers only)
    so: int = 0  # Strikeout
    gb: int = 0  # Ground ball
    fb: int = 0  # Fly ball
    bb: int = 0  # Walk
    single: int = Field(default=0, alias="1b")
    single_plus: int = Field(default=0, alias="1b+")
    double: int = Field(default=0, alias="2b")
    triple: int = Field(default=0, alias="3b")
    hr: int = 0  # Home run
    
    def to_dict(self) -> Dict[str, int]:
        """Convert to dictionary with MLB Showdown notation."""
        return {
            "PU": self.pu,
            "SO": self.so,
            "GB": self.gb,
            "FB": self.fb,
            "BB": self.bb,
            "1B": self.single,
            "1B+": self.single_plus,
            "2B": self.double,
            "3B": self.triple,
            "HR": self.hr,
        }
    
    @property
    def total_outs(self) -> int:
        """Total out results."""
        return self.pu + self.so + self.gb + self.fb
    
    @property
    def total_hits(self) -> int:
        """Total hit results."""
        return self.single + self.single_plus + self.double + self.triple + self.hr
    
    class Config:
        populate_by_name = True


class CardResult(BaseModel):
    """
    Complete calculated card result.
    """
    # Basic info
    player_type: PlayerType
    player_sub_type: Optional[PlayerSubType] = None
    positions: List[Position]
    
    # Core stats
    command: int  # On-base for hitters, Control for pitchers
    outs: int
    chart: ChartData
    
    # Additional stats
    speed: Optional[int] = None  # For hitters (8-28)
    fielding: Optional[Dict[Position, int]] = None  # Position -> fielding rating
    icons: Optional[List[str]] = None  # Award icons (MVP, CY, etc.)
    ip: Optional[int] = None  # Innings pitched (for pitchers)
    
    # Valuation
    points: int
    
    # Accuracy metrics
    projected_obp: Optional[float] = None
    projected_slg: Optional[float] = None
    projected_ops: Optional[float] = None
    accuracy_score: Optional[float] = None
    
    def to_database_format(self) -> Dict:
        """Convert to format for database storage."""
        return {
            "player_type": self.player_type.value,
            "positions": [pos.value for pos in self.positions],
            "command": self.command,
            "outs": self.outs,
            "chart": self.chart.to_dict(),
            "speed": self.speed,
            "fielding": {pos.value: rating for pos, rating in (self.fielding or {}).items()},
            "icons": self.icons,
            "ip": self.ip,
            "points": self.points,
            "projected_stats": {
                "obp": self.projected_obp,
                "slg": self.projected_slg,
                "ops": self.projected_ops,
            } if self.projected_obp else None,
            "accuracy_score": self.accuracy_score,
        }

