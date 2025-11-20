"""
Constants and enums for the MLB Showdown game engine.
"""

from enum import Enum


class GameMode(Enum):
    """Game modes available in MLB Showdown."""
    BASIC = "basic"
    ADVANCED = "advanced"
    EXPERT = "expert"


class GameState(Enum):
    """Possible states of a game."""
    SETUP = "setup"
    INNING_START = "inning_start"
    AT_BAT = "at_bat"
    PITCH = "pitch"
    SWING = "swing"
    RESULT = "result"
    INNING_END = "inning_end"
    GAME_END = "game_end"


class InningHalf(Enum):
    """Represents which half of an inning we're in."""
    TOP = "top"
    BOTTOM = "bottom"


class ResultType(Enum):
    """Possible results from a pitch/swing combination."""
    BB = "BB"  # Walk
    SINGLE = "1B"  # Single
    SINGLE_PLUS = "1B+"  # Single+
    DOUBLE = "2B"  # Double
    TRIPLE = "3B"  # Triple
    HOME_RUN = "HR"  # Home Run
    POP_UP = "PU"  # Pop-up out
    STRIKEOUT = "SO"  # Strikeout
    GROUND_BALL = "GB"  # Ground ball out
    FLY_BALL = "FB"  # Fly ball out


class Position(Enum):
    """Baseball positions."""
    PITCHER = "P"
    CATCHER = "C"
    FIRST_BASE = "1B"
    SECOND_BASE = "2B"
    THIRD_BASE = "3B"
    SHORTSTOP = "SS"
    LEFT_FIELD = "LF"
    CENTER_FIELD = "CF"
    RIGHT_FIELD = "RF"
    DESIGNATED_HITTER = "DH"
    OUTFIELD = "OF"  # Can play any outfield position
    INFIELD = "IF"  # Can play any infield position


class Speed(Enum):
    """Player speed ratings."""
    A = "A"
    B = "B"
    C = "C"


class SpecialAbility(Enum):
    """Player special ability icons."""
    STRIKEOUT = "K"
    GOLD_GLOVE = "G"
    HOME_RUN = "HR"
    MVP = "V"
    STOLEN_BASE = "SB"
    TWENTY_GAME_WINNER = "20"
    CY_YOUNG = "CY"
    ROOKIE = "R"
    RELIEF_PITCHER = "RP"
    ROOKIE_OF_YEAR = "RY"
    SILVER_SLUGGER = "S"


# Speed values for each speed rating
SPEED_VALUES = {
    "A": 18,
    "B": 15,
    "C": 12,
}

# Result descriptions
RESULT_DESCRIPTIONS = {
    ResultType.BB: "Walk",
    ResultType.SINGLE: "Single",
    ResultType.SINGLE_PLUS: "Single+",
    ResultType.DOUBLE: "Double",
    ResultType.TRIPLE: "Triple",
    ResultType.HOME_RUN: "Home Run",
    ResultType.POP_UP: "Pop-up out",
    ResultType.STRIKEOUT: "Strikeout",
    ResultType.GROUND_BALL: "Ground ball out",
    ResultType.FLY_BALL: "Fly ball out",
}

# Game constants
MAX_INNINGS = 9
OUTS_PER_INNING = 3
BASES_COUNT = 4  # 0 = home plate, 1-3 = bases
MAX_PLAYERS_PER_TEAM = 25
MAX_STRATEGY_CARDS = 60
MAX_CARDS_PER_DECK = 4  # Maximum copies of same card in deck

# Dice constants
DICE_SIDES = 20
MIN_DICE_ROLL = 1
MAX_DICE_ROLL = 20

# Fielding constants
FIELDING_CHECK_TARGET = 21
STEALING_THIRD_BONUS = 5
OUTFIELD_THROW_BONUS_FROM_THIRD = 5
TWO_OUTS_BONUS = 5

# Innings pitched constants
DEFAULT_STARTER_IP = 6
DEFAULT_RELIEF_IP = 1
DEFAULT_CLOSER_IP = 1

# Team construction constants
MAX_TEAM_POINTS = 5000
BACKUP_PLAYER_COST_RATIO = 0.2  # Backup players cost 1/5 of normal cost

# Substitution constants
MIN_INNINGS_BEFORE_PITCHER_REMOVAL = 4
MAX_RUNS_BEFORE_PITCHER_REMOVAL = 10

# Special ability usage limits
SPECIAL_ABILITY_USAGE_LIMITS = {
    SpecialAbility.STRIKEOUT: 1,
    SpecialAbility.GOLD_GLOVE: 1,
    SpecialAbility.HOME_RUN: 1,
    SpecialAbility.MVP: 2,
    SpecialAbility.STOLEN_BASE: 1,
    SpecialAbility.TWENTY_GAME_WINNER: -1,  # Once per inning
    SpecialAbility.CY_YOUNG: -1,  # No limit, but requires 1-2-3 inning
    SpecialAbility.ROOKIE: 0,  # Only with strategy cards
    SpecialAbility.RELIEF_PITCHER: 1,
    SpecialAbility.ROOKIE_OF_YEAR: 0,  # Only with strategy cards
    SpecialAbility.SILVER_SLUGGER: 1,
}

