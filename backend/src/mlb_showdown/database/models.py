"""
SQLAlchemy database models.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    Index,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from mlb_showdown.database.connection import Base


class User(Base):
    """
    User accounts for team building and game play.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    showdown_teams = relationship("ShowdownTeam", back_populates="user")


class CardSet(Base):
    """
    MLB Showdown card sets (e.g., 2000, 2001, 2004, 2005, Classic, Expanded).
    """
    __tablename__ = "card_sets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    year = Column(Integer, nullable=True, index=True)
    description = Column(Text, nullable=True)
    release_date = Column(DateTime, nullable=True)
    
    # Set characteristics
    is_expanded = Column(Boolean, default=False)
    chart_max = Column(Integer, default=20)  # 20 for most sets, 30+ for expanded
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    player_cards = relationship("PlayerCard", back_populates="card_set")


class Team(Base):
    """
    MLB teams with branding information.
    """
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    abbreviation = Column(String(10), unique=True, nullable=False, index=True)
    city = Column(String(100), nullable=True)
    
    # Branding
    primary_color = Column(String(7), nullable=True)  # Hex color
    secondary_color = Column(String(7), nullable=True)
    logo_url = Column(String(500), nullable=True)
    
    # League/Division
    league = Column(String(2), nullable=True)  # AL, NL
    division = Column(String(10), nullable=True)  # East, Central, West
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    universal_players = relationship("UniversalPlayer", back_populates="team")


class UniversalPlayer(Base):
    """
    Base player information - represents a real MLB player across all seasons.
    """
    __tablename__ = "universal_players"

    id = Column(Integer, primary_key=True, index=True)
    
    # Basic Info
    name = Column(String(200), nullable=False, index=True)
    baseball_ref_id = Column(String(50), unique=True, nullable=True, index=True)
    
    # Demographics
    birth_date = Column(DateTime, nullable=True)
    birth_city = Column(String(100), nullable=True)
    birth_country = Column(String(100), nullable=True)
    
    # Physical
    height = Column(String(10), nullable=True)  # e.g., "6-2"
    weight = Column(Integer, nullable=True)
    bats = Column(String(1), nullable=True)  # L, R, S (switch)
    throws = Column(String(1), nullable=True)  # L, R
    
    # Career Info
    mlb_debut = Column(DateTime, nullable=True)
    final_game = Column(DateTime, nullable=True)
    
    # Primary team (most games played)
    primary_team_id = Column(Integer, ForeignKey("teams.id"), nullable=True)
    
    # Additional data
    photo_url = Column(String(500), nullable=True)
    player_metadata = Column(JSON, nullable=True)  # Additional flexible data
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    team = relationship("Team", back_populates="universal_players")
    player_cards = relationship("PlayerCard", back_populates="universal_player")

    # Indexes for search performance
    __table_args__ = (
        Index("idx_player_name_search", "name"),
        Index("idx_player_ref_id", "baseball_ref_id"),
    )


class PlayerCard(Base):
    """
    Specific player card for a particular season and set.
    This is the main entity for card browsing.
    """
    __tablename__ = "player_cards"

    id = Column(Integer, primary_key=True, index=True)
    
    # Relationships
    universal_player_id = Column(Integer, ForeignKey("universal_players.id"), nullable=False, index=True)
    card_set_id = Column(Integer, ForeignKey("card_sets.id"), nullable=False, index=True)
    
    # Season/Year
    season = Column(Integer, nullable=False, index=True)
    
    # Card Type
    player_type = Column(String(20), nullable=False, index=True)  # HITTER, PITCHER
    positions = Column(JSON, nullable=True)  # e.g., ["SS", "2B"] or ["SP"]
    
    # Core Stats
    command = Column(Integer, nullable=False)  # On-Base for hitters, Control for pitchers
    outs = Column(Integer, nullable=False)
    
    # Chart Results (stored as JSON for flexibility)
    chart = Column(JSON, nullable=False)
    # Example for hitter: {"SO": 2, "GB": 4, "FB": 3, "BB": 2, "1B": 5, "1B+": 0, "2B": 2, "3B": 0, "HR": 2}
    # Example for pitcher: {"PU": 1, "SO": 3, "GB": 5, "FB": 4, "BB": 2, "1B": 3, "2B": 1, "HR": 1}
    
    # Additional Stats
    speed = Column(Integer, nullable=True)  # For hitters
    fielding = Column(JSON, nullable=True)  # e.g., {"SS": 4, "2B": 3}
    icons = Column(JSON, nullable=True)  # e.g., ["MVP", "SS"]
    
    # Pitching specific
    ip = Column(Integer, nullable=True)  # Innings pitched for pitchers
    
    # Valuation
    points = Column(Integer, nullable=False, index=True)
    
    # Statistical Accuracy (for reference)
    real_stats = Column(JSON, nullable=True)  # Actual MLB stats used
    projected_stats = Column(JSON, nullable=True)  # Projected Showdown stats
    accuracy_score = Column(Float, nullable=True)
    
    # Image
    image_url = Column(String(500), nullable=True)
    has_custom_image = Column(Boolean, default=False)
    
    # Metadata
    player_metadata = Column(JSON, nullable=True)  # Additional flexible data (editions, parallels, etc.)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    universal_player = relationship("UniversalPlayer", back_populates="player_cards")
    card_set = relationship("CardSet", back_populates="player_cards")

    # Indexes for filtering and search
    __table_args__ = (
        Index("idx_card_set_season", "card_set_id", "season"),
        Index("idx_card_type_points", "player_type", "points"),
        Index("idx_card_search", "universal_player_id", "season", "card_set_id"),
    )


class ShowdownTeam(Base):
    """
    User-created teams for gameplay. Max 25 players, 5000 point limit.
    """
    __tablename__ = "showdown_teams"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Team Statistics
    total_points = Column(Integer, default=0, nullable=False)
    player_count = Column(Integer, default=0, nullable=False)
    is_valid = Column(Boolean, default=False)
    
    # Metadata
    description = Column(Text, nullable=True)
    team_metadata = Column(JSON, nullable=True)  # Additional flexible data
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="showdown_teams")
    team_players = relationship("TeamPlayer", back_populates="showdown_team", cascade="all, delete-orphan")
    home_games = relationship("Game", foreign_keys="[Game.home_team_id]", back_populates="home_team")
    away_games = relationship("Game", foreign_keys="[Game.away_team_id]", back_populates="away_team")

    # Indexes
    __table_args__ = (
        Index("idx_team_user", "user_id"),
    )


class TeamPlayer(Base):
    """
    Players on a team roster with lineup position information.
    """
    __tablename__ = "team_players"

    id = Column(Integer, primary_key=True, index=True)
    showdown_team_id = Column(Integer, ForeignKey("showdown_teams.id"), nullable=False, index=True)
    player_card_id = Column(Integer, ForeignKey("player_cards.id"), nullable=False, index=True)
    
    # Lineup Information
    batting_order = Column(Integer, nullable=True)  # 1-9 for batting order, null if not in lineup
    position = Column(String(5), nullable=True)  # Defensive position (C, 1B, 2B, 3B, SS, LF, CF, RF, DH)
    is_starter = Column(Boolean, default=False)  # For pitchers - indicates starting pitcher
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    showdown_team = relationship("ShowdownTeam", back_populates="team_players")
    player_card = relationship("PlayerCard")

    # Constraints and Indexes
    __table_args__ = (
        Index("idx_team_roster", "showdown_team_id", "player_card_id"),
        UniqueConstraint("showdown_team_id", "player_card_id", name="uq_team_player_card"),
    )


class Game(Base):
    """
    MLB Showdown game sessions.
    """
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(String(100), unique=True, nullable=False, index=True)
    
    # Teams
    home_team_id = Column(Integer, ForeignKey("showdown_teams.id"), nullable=False, index=True)
    away_team_id = Column(Integer, ForeignKey("showdown_teams.id"), nullable=False, index=True)
    
    # Game settings
    game_mode = Column(String(20), default="basic", nullable=False)  # basic, advanced, expert
    max_innings = Column(Integer, default=9, nullable=False)
    
    # Game status
    status = Column(String(20), default="setup", nullable=False, index=True)  # setup, in_progress, completed, abandoned
    current_state = Column(String(20), nullable=True)  # Current game state
    
    # Final score
    home_score = Column(Integer, default=0, nullable=False)
    away_score = Column(Integer, default=0, nullable=False)
    final_inning = Column(Integer, nullable=True)
    
    # Winner
    winner_team_id = Column(Integer, ForeignKey("showdown_teams.id"), nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    last_action_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    home_team = relationship("ShowdownTeam", foreign_keys=[home_team_id], back_populates="home_games")
    away_team = relationship("ShowdownTeam", foreign_keys=[away_team_id], back_populates="away_games")
    game_states = relationship("GameStateSnapshot", back_populates="game", cascade="all, delete-orphan")
    game_events = relationship("GameEvent", back_populates="game", cascade="all, delete-orphan")
    game_actions = relationship("GameAction", back_populates="game", cascade="all, delete-orphan")
    
    # Indexes
    __table_args__ = (
        Index("idx_game_status", "status"),
        Index("idx_game_teams", "home_team_id", "away_team_id"),
    )


class GameStateSnapshot(Base):
    """
    Snapshots of game state for save/resume functionality.
    """
    __tablename__ = "game_state_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False, index=True)
    
    # Game state data (stored as JSON)
    state_data = Column(JSON, nullable=False)
    
    # State metadata
    inning = Column(Integer, nullable=False)
    inning_half = Column(String(10), nullable=False)
    outs = Column(Integer, nullable=False)
    home_score = Column(Integer, nullable=False)
    away_score = Column(Integer, nullable=False)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    game = relationship("Game", back_populates="game_states")
    
    # Indexes
    __table_args__ = (
        Index("idx_game_state_game", "game_id", "created_at"),
    )


class GameEvent(Base):
    """
    Log of events that occur during a game.
    """
    __tablename__ = "game_events"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False, index=True)
    
    # Event details
    event_type = Column(String(50), nullable=False, index=True)  # pitch, swing, result, substitution, etc.
    event_data = Column(JSON, nullable=False)
    
    # Context
    inning = Column(Integer, nullable=False)
    inning_half = Column(String(10), nullable=False)
    outs = Column(Integer, nullable=False)
    
    # Affected entities
    pitcher_id = Column(Integer, ForeignKey("player_cards.id"), nullable=True)
    batter_id = Column(Integer, ForeignKey("player_cards.id"), nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    game = relationship("Game", back_populates="game_events")
    
    # Indexes
    __table_args__ = (
        Index("idx_game_event_type", "game_id", "event_type"),
        Index("idx_game_event_time", "game_id", "created_at"),
    )


class GameAction(Base):
    """
    Log of actions taken during a game (for replay and analysis).
    """
    __tablename__ = "game_actions"

    id = Column(Integer, primary_key=True, index=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False, index=True)
    
    # Action details
    action_type = Column(String(50), nullable=False)
    action_data = Column(JSON, nullable=False)
    
    # Result
    success = Column(Boolean, default=True, nullable=False)
    error_message = Column(Text, nullable=True)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    game = relationship("Game", back_populates="game_actions")
    
    # Indexes
    __table_args__ = (
        Index("idx_game_action_game", "game_id", "created_at"),
    )

