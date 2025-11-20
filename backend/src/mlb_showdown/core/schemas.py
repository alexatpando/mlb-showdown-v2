"""
Pydantic schemas for API requests and responses.
"""
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field, ConfigDict


# Base schemas with common configuration
class BaseSchema(BaseModel):
    """Base schema with common configuration."""
    model_config = ConfigDict(from_attributes=True)


# User Schemas
class UserBase(BaseSchema):
    """Base user schema."""
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr


class UserCreate(UserBase):
    """Schema for creating a user."""
    password: str = Field(..., min_length=8, max_length=100)


class UserLogin(BaseSchema):
    """Schema for user login."""
    username: str
    password: str


class User(UserBase):
    """Full user schema (without password)."""
    id: int
    created_at: datetime
    updated_at: datetime


class Token(BaseSchema):
    """JWT token response schema."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseSchema):
    """Data encoded in JWT token."""
    user_id: Optional[int] = None


# Card Set Schemas
class CardSetBase(BaseSchema):
    """Base card set schema."""
    name: str
    year: Optional[int] = None
    description: Optional[str] = None
    is_expanded: bool = False
    chart_max: int = 20


class CardSetCreate(CardSetBase):
    """Schema for creating a card set."""
    pass


class CardSet(CardSetBase):
    """Full card set schema."""
    id: int
    release_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


# Team Schemas
class TeamBase(BaseSchema):
    """Base team schema."""
    name: str
    abbreviation: str
    city: Optional[str] = None
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    logo_url: Optional[str] = None
    league: Optional[str] = None
    division: Optional[str] = None


class TeamCreate(TeamBase):
    """Schema for creating a team."""
    pass


class Team(TeamBase):
    """Full team schema."""
    id: int
    created_at: datetime
    updated_at: datetime


# Universal Player Schemas
class UniversalPlayerBase(BaseSchema):
    """Base universal player schema."""
    name: str
    baseball_ref_id: Optional[str] = None
    birth_date: Optional[datetime] = None
    birth_city: Optional[str] = None
    birth_country: Optional[str] = None
    height: Optional[str] = None
    weight: Optional[int] = None
    bats: Optional[str] = None
    throws: Optional[str] = None
    mlb_debut: Optional[datetime] = None
    final_game: Optional[datetime] = None
    primary_team_id: Optional[int] = None
    photo_url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class UniversalPlayerCreate(UniversalPlayerBase):
    """Schema for creating a universal player."""
    pass


class UniversalPlayer(UniversalPlayerBase):
    """Full universal player schema."""
    id: int
    created_at: datetime
    updated_at: datetime


class UniversalPlayerWithTeam(UniversalPlayer):
    """Universal player with team information."""
    team: Optional[Team] = None


# Player Card Schemas
class PlayerCardBase(BaseSchema):
    """Base player card schema."""
    season: int
    player_type: str = Field(..., pattern="^(HITTER|PITCHER)$")
    positions: Optional[List[str]] = None
    command: int
    outs: int
    chart: Dict[str, int]
    speed: Optional[int] = None
    fielding: Optional[Dict[str, int]] = None
    icons: Optional[List[str]] = None
    ip: Optional[int] = None
    points: int
    real_stats: Optional[Dict[str, Any]] = None
    projected_stats: Optional[Dict[str, Any]] = None
    accuracy_score: Optional[float] = None
    image_url: Optional[str] = None
    has_custom_image: bool = False
    metadata: Optional[Dict[str, Any]] = None


class PlayerCardCreate(PlayerCardBase):
    """Schema for creating a player card."""
    universal_player_id: int
    card_set_id: int


class PlayerCard(PlayerCardBase):
    """Full player card schema."""
    id: int
    universal_player_id: int
    card_set_id: int
    created_at: datetime
    updated_at: datetime


class PlayerCardWithDetails(PlayerCard):
    """Player card with full player and set information."""
    universal_player: UniversalPlayer
    card_set: CardSet


class PlayerCardSummary(BaseSchema):
    """Simplified player card for list views."""
    id: int
    player_name: str
    season: int
    player_type: str
    set_name: str
    command: int
    outs: int
    points: int
    speed: Optional[int] = None
    positions: Optional[List[str]] = None
    icons: Optional[List[str]] = None
    image_url: Optional[str] = None


# Pagination
class PaginatedResponse(BaseSchema):
    """Generic paginated response."""
    items: List[Any]
    total: int
    page: int
    page_size: int
    pages: int


class PaginatedPlayerCards(BaseSchema):
    """Paginated player cards response."""
    items: List[PlayerCardSummary]
    total: int
    page: int
    page_size: int
    pages: int


# Filters
class CardFilters(BaseSchema):
    """Filters for card browsing."""
    search: Optional[str] = None
    set_id: Optional[int] = None
    season: Optional[int] = None
    player_type: Optional[str] = None
    team_abbreviation: Optional[str] = None
    positions: Optional[List[str]] = None
    min_points: Optional[int] = None
    max_points: Optional[int] = None
    min_command: Optional[int] = None
    max_command: Optional[int] = None
    page: int = 1
    page_size: int = 50


# Team Building Schemas
class ShowdownTeamBase(BaseSchema):
    """Base showdown team schema."""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class ShowdownTeamCreate(ShowdownTeamBase):
    """Schema for creating a showdown team."""
    pass


class ShowdownTeam(ShowdownTeamBase):
    """Full showdown team schema."""
    id: int
    user_id: int
    total_points: int
    player_count: int
    is_valid: bool
    team_metadata: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime


class TeamPlayerBase(BaseSchema):
    """Base team player schema."""
    player_card_id: int
    batting_order: Optional[int] = Field(None, ge=1, le=9)
    position: Optional[str] = None
    is_starter: bool = False


class TeamPlayerCreate(TeamPlayerBase):
    """Schema for adding a player to a team."""
    pass


class TeamPlayerUpdate(BaseSchema):
    """Schema for updating team player lineup info."""
    batting_order: Optional[int] = Field(None, ge=1, le=9)
    position: Optional[str] = None
    is_starter: Optional[bool] = None


class TeamPlayer(TeamPlayerBase):
    """Full team player schema."""
    id: int
    showdown_team_id: int
    created_at: datetime


class TeamPlayerWithCard(TeamPlayer):
    """Team player with full card details."""
    player_card: PlayerCardSummary


class ShowdownTeamWithRoster(ShowdownTeam):
    """Showdown team with full roster details."""
    team_players: List[TeamPlayerWithCard]


class LineupUpdate(BaseSchema):
    """Schema for updating multiple players' lineup positions."""
    players: List[Dict[str, Any]]  # List of {player_card_id, batting_order, position, is_starter}


class TeamValidation(BaseSchema):
    """Team validation result."""
    is_valid: bool
    errors: List[str] = []
    warnings: List[str] = []
    total_points: int
    player_count: int


class TeamExport(BaseSchema):
    """Exported team data."""
    team: ShowdownTeam
    roster: List[Dict[str, Any]]


class TeamImport(BaseSchema):
    """Team import request."""
    team_name: str
    description: Optional[str] = None
    player_card_ids: List[int]
    lineup_data: Optional[Dict[str, Any]] = None


# Special Ability Schemas
class SpecialAbilityUse(BaseSchema):
    """Request to use a special ability."""
    player_id: int
    ability: str  # SpecialAbility enum value
    target_result: Optional[str] = None  # For abilities that change results


class SpecialAbilityResponse(BaseSchema):
    """Response from using a special ability."""
    success: bool
    message: str
    new_value: Optional[Any] = None  # New result, control bonus, etc.


class AbilityUsageInfo(BaseSchema):
    """Information about ability usage."""
    ability: str
    uses_remaining: int
    uses_this_inning: int
    total_uses: int
    max_uses: int


# Substitution Schemas
class SubstitutionRequest(BaseSchema):
    """Request to make a substitution."""
    substitution_type: str  # pitching_change, pinch_hitter, pinch_runner, defensive_replacement
    old_player_id: int
    new_player_id: int
    position: Optional[str] = None
    batting_order_spot: Optional[int] = Field(None, ge=1, le=9)
    forced: bool = False  # True if forced by runs or strategy card


class SubstitutionResponse(BaseSchema):
    """Response from making a substitution."""
    success: bool
    message: Optional[str] = None
    substitution: Optional[Dict[str, Any]] = None


# Advanced Game Action Schemas
class ExtraBaseAttemptRequest(BaseSchema):
    """Request to attempt extra base."""
    runner_player_id: int
    from_base: int = Field(..., ge=1, le=3)
    to_base: int = Field(..., ge=2, le=4)


class ExtraBaseAttemptResponse(BaseSchema):
    """Response from extra base attempt."""
    success: bool
    runner_safe: bool
    defense_roll: int
    description: str


class DoublePlayAttemptRequest(BaseSchema):
    """Request to attempt double play."""
    batter_player_id: int


class DoublePlayAttemptResponse(BaseSchema):
    """Response from double play attempt."""
    double_play_turned: bool
    defense_roll: int
    description: str


# Pitcher Fatigue Schemas
class PitcherStatsResponse(BaseSchema):
    """Pitcher statistics during game."""
    pitcher_id: int
    innings_pitched: str  # Formatted as "5.2" etc.
    outs_recorded: int
    runs_charged: int
    max_ip: int
    fatigue_penalty: int
    is_fatigued: bool
    innings_remaining: float

