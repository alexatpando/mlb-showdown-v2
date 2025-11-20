"""
Constants for MLB Showdown card generation.
"""
from enum import Enum
from typing import Dict, List


class PlayerType(str, Enum):
    """Player type."""
    HITTER = "HITTER"
    PITCHER = "PITCHER"


class PlayerSubType(str, Enum):
    """Player sub-type for pitchers."""
    STARTER = "STARTER"
    RELIEVER = "RELIEVER"
    CLOSER = "CLOSER"


class ChartResult(str, Enum):
    """Chart result types."""
    # Outs
    PU = "PU"  # Pop-up (pitchers only)
    SO = "SO"  # Strikeout
    GB = "GB"  # Ground ball
    FB = "FB"  # Fly ball
    
    # Hits
    BB = "BB"  # Walk
    _1B = "1B"  # Single
    _1B_PLUS = "1B+"  # Single+ (hitters only)
    _2B = "2B"  # Double
    _3B = "3B"  # Triple (hitters only)
    HR = "HR"  # Home run

    @property
    def is_out(self) -> bool:
        """Check if result is an out."""
        return self in [ChartResult.PU, ChartResult.SO, ChartResult.GB, ChartResult.FB]
    
    @property
    def is_hit(self) -> bool:
        """Check if result is a hit."""
        return self in [ChartResult._1B, ChartResult._1B_PLUS, ChartResult._2B, ChartResult._3B, ChartResult.HR]


class SetYear(str, Enum):
    """MLB Showdown set years."""
    _2000 = "2000"
    _2001 = "2001"
    _2002 = "2002"
    _2003 = "2003"
    _2004 = "2004"
    _2005 = "2005"
    CLASSIC = "CLASSIC"
    EXPANDED = "EXPANDED"


class Position(str, Enum):
    """Player positions."""
    # Pitchers
    SP = "SP"  # Starting Pitcher
    RP = "RP"  # Relief Pitcher
    CP = "CP"  # Closer
    
    # Hitters
    C = "C"    # Catcher
    _1B = "1B"  # First Base
    _2B = "2B"  # Second Base
    _3B = "3B"  # Third Base
    SS = "SS"  # Shortstop
    LF = "LF"  # Left Field
    CF = "CF"  # Center Field
    RF = "RF"  # Right Field
    DH = "DH"  # Designated Hitter
    IF = "IF"  # Infield
    OF = "OF"  # Outfield


# Default chart baselines for different sets (opponent averages)
# These represent the average opponent a player would face
BASELINE_PITCHER = {
    SetYear._2000: {"command": 16.0, "outs": 3.0, "SO": 3.75, "GB": 5.5, "FB": 5.75},
    SetYear._2001: {"command": 16.0, "outs": 3.0, "SO": 3.75, "GB": 5.5, "FB": 5.75},
    SetYear._2004: {"command": 15.5, "outs": 3.5, "SO": 4.0, "GB": 5.0, "FB": 5.5},
    SetYear._2005: {"command": 15.5, "outs": 3.5, "SO": 4.0, "GB": 5.0, "FB": 5.5},
    SetYear.CLASSIC: {"command": 16.0, "outs": 3.0, "SO": 3.75, "GB": 5.5, "FB": 5.75},
    SetYear.EXPANDED: {"command": 15.5, "outs": 3.5, "SO": 4.0, "GB": 5.0, "FB": 5.5},
}

BASELINE_HITTER = {
    SetYear._2000: {"command": 7.0, "outs": 3.0},
    SetYear._2001: {"command": 7.1, "outs": 3.0},
    SetYear._2004: {"command": 10.5, "outs": 5.0},
    SetYear._2005: {"command": 11.0, "outs": 5.5},
    SetYear.CLASSIC: {"command": 7.1, "outs": 3.0},
    SetYear.EXPANDED: {"command": 11.0, "outs": 5.5},
}

# Position fielding maximums
POSITION_FIELDING_MAX = {
    Position.C: 3,
    Position._1B: 2,
    Position._2B: 4,
    Position._3B: 4,
    Position.SS: 5,
    Position.LF: 2,
    Position.CF: 3,
    Position.RF: 2,
}

# Speed ranges
SPEED_MIN = 8
SPEED_MAX = 28

# Default MLB team abbreviations
MLB_TEAMS = [
    "ARI", "ATL", "BAL", "BOS", "CHC", "CHW", "CIN", "CLE", 
    "COL", "DET", "HOU", "KC", "LAA", "LAD", "MIA", "MIL", 
    "MIN", "NYM", "NYY", "OAK", "PHI", "PIT", "SD", "SF", 
    "SEA", "STL", "TB", "TEX", "TOR", "WAS"
]

