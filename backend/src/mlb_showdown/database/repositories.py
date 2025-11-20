"""
Database repositories for data access.
"""
from typing import Dict, List, Optional, Tuple

from sqlalchemy import and_, or_, func
from sqlalchemy.orm import Session, joinedload

from mlb_showdown.database import models
from mlb_showdown.core.schemas import (
    CardFilters,
    PlayerCardCreate,
    PlayerCardSummary,
    TeamCreate,
    CardSetCreate,
    UniversalPlayerCreate,
)


class CardSetRepository:
    """Repository for card set operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(self) -> List[models.CardSet]:
        """Get all card sets."""
        return self.db.query(models.CardSet).order_by(models.CardSet.year).all()
    
    def get_by_id(self, set_id: int) -> Optional[models.CardSet]:
        """Get card set by ID."""
        return self.db.query(models.CardSet).filter(models.CardSet.id == set_id).first()
    
    def get_by_name(self, name: str) -> Optional[models.CardSet]:
        """Get card set by name."""
        return self.db.query(models.CardSet).filter(models.CardSet.name == name).first()
    
    def create(self, card_set: CardSetCreate) -> models.CardSet:
        """Create a new card set."""
        db_card_set = models.CardSet(**card_set.model_dump())
        self.db.add(db_card_set)
        self.db.commit()
        self.db.refresh(db_card_set)
        return db_card_set


class TeamRepository:
    """Repository for team operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(self) -> List[models.Team]:
        """Get all teams."""
        return self.db.query(models.Team).order_by(models.Team.name).all()
    
    def get_by_id(self, team_id: int) -> Optional[models.Team]:
        """Get team by ID."""
        return self.db.query(models.Team).filter(models.Team.id == team_id).first()
    
    def get_by_abbreviation(self, abbreviation: str) -> Optional[models.Team]:
        """Get team by abbreviation."""
        return self.db.query(models.Team).filter(
            models.Team.abbreviation == abbreviation.upper()
        ).first()
    
    def create(self, team: TeamCreate) -> models.Team:
        """Create a new team."""
        db_team = models.Team(**team.model_dump())
        self.db.add(db_team)
        self.db.commit()
        self.db.refresh(db_team)
        return db_team


class UniversalPlayerRepository:
    """Repository for universal player operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, player_id: int) -> Optional[models.UniversalPlayer]:
        """Get player by ID."""
        return self.db.query(models.UniversalPlayer).filter(
            models.UniversalPlayer.id == player_id
        ).first()
    
    def get_by_name(self, name: str) -> Optional[models.UniversalPlayer]:
        """Get player by exact name."""
        return self.db.query(models.UniversalPlayer).filter(
            models.UniversalPlayer.name == name
        ).first()
    
    def search_by_name(self, name: str, limit: int = 10) -> List[models.UniversalPlayer]:
        """Search players by name (partial match)."""
        return self.db.query(models.UniversalPlayer).filter(
            models.UniversalPlayer.name.ilike(f"%{name}%")
        ).limit(limit).all()
    
    def create(self, player: UniversalPlayerCreate) -> models.UniversalPlayer:
        """Create a new universal player."""
        db_player = models.UniversalPlayer(**player.model_dump())
        self.db.add(db_player)
        self.db.commit()
        self.db.refresh(db_player)
        return db_player


class PlayerCardRepository:
    """Repository for player card operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, card_id: int) -> Optional[models.PlayerCard]:
        """Get card by ID with related data."""
        return self.db.query(models.PlayerCard).options(
            joinedload(models.PlayerCard.universal_player),
            joinedload(models.PlayerCard.card_set)
        ).filter(models.PlayerCard.id == card_id).first()
    
    def get_all_with_filters(
        self,
        filters: CardFilters,
    ) -> Tuple[List[models.PlayerCard], int]:
        """
        Get cards with filtering and pagination.
        
        Returns:
            Tuple of (cards, total_count)
        """
        # Start with base query
        query = self.db.query(models.PlayerCard).options(
            joinedload(models.PlayerCard.universal_player),
            joinedload(models.PlayerCard.card_set)
        )
        
        # Apply filters
        filter_conditions = []
        
        if filters.set_id:
            filter_conditions.append(models.PlayerCard.card_set_id == filters.set_id)
        
        if filters.season:
            filter_conditions.append(models.PlayerCard.season == filters.season)
        
        if filters.player_type:
            filter_conditions.append(
                models.PlayerCard.player_type == filters.player_type.upper()
            )
        
        if filters.min_points:
            filter_conditions.append(models.PlayerCard.points >= filters.min_points)
        
        if filters.max_points:
            filter_conditions.append(models.PlayerCard.points <= filters.max_points)
        
        if filters.min_command:
            filter_conditions.append(models.PlayerCard.command >= filters.min_command)
        
        if filters.max_command:
            filter_conditions.append(models.PlayerCard.command <= filters.max_command)
        
        if filters.team_abbreviation:
            # Join with universal player and team
            query = query.join(models.UniversalPlayer).join(models.Team)
            filter_conditions.append(
                models.Team.abbreviation == filters.team_abbreviation.upper()
            )
        
        if filters.search:
            # Search in player name
            query = query.join(models.UniversalPlayer)
            filter_conditions.append(
                models.UniversalPlayer.name.ilike(f"%{filters.search}%")
            )
        
        if filters.positions:
            # Filter by positions (JSON array contains)
            position_filters = []
            for pos in filters.positions:
                position_filters.append(
                    func.json_array_length(
                        func.json_extract(models.PlayerCard.positions, f'$[?(@=="{pos}")]')
                    ) > 0
                )
            if position_filters:
                filter_conditions.append(or_(*position_filters))
        
        # Apply all filters
        if filter_conditions:
            query = query.filter(and_(*filter_conditions))
        
        # Get total count
        total = query.count()
        
        # Apply ordering
        query = query.order_by(models.PlayerCard.points.desc())
        
        # Apply pagination
        offset = (filters.page - 1) * filters.page_size
        cards = query.offset(offset).limit(filters.page_size).all()
        
        return cards, total
    
    def create(self, card: PlayerCardCreate) -> models.PlayerCard:
        """Create a new player card."""
        db_card = models.PlayerCard(**card.model_dump())
        self.db.add(db_card)
        self.db.commit()
        self.db.refresh(db_card)
        return db_card
    
    def bulk_create(self, cards: List[PlayerCardCreate]) -> List[models.PlayerCard]:
        """Create multiple player cards."""
        db_cards = [models.PlayerCard(**card.model_dump()) for card in cards]
        self.db.bulk_save_objects(db_cards, return_defaults=True)
        self.db.commit()
        return db_cards


class UserRepository:
    """Repository for user operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, user_id: int) -> Optional[models.User]:
        """Get user by ID."""
        return self.db.query(models.User).filter(models.User.id == user_id).first()
    
    def get_by_username(self, username: str) -> Optional[models.User]:
        """Get user by username."""
        return self.db.query(models.User).filter(models.User.username == username).first()
    
    def get_by_email(self, email: str) -> Optional[models.User]:
        """Get user by email."""
        return self.db.query(models.User).filter(models.User.email == email).first()
    
    def create(self, username: str, email: str, hashed_password: str) -> models.User:
        """Create a new user."""
        db_user = models.User(
            username=username,
            email=email,
            hashed_password=hashed_password,
        )
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user


class ShowdownTeamRepository:
    """Repository for showdown team operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, team_id: int) -> Optional[models.ShowdownTeam]:
        """Get team by ID."""
        return self.db.query(models.ShowdownTeam).filter(
            models.ShowdownTeam.id == team_id
        ).first()
    
    def get_with_roster(self, team_id: int) -> Optional[models.ShowdownTeam]:
        """Get team by ID with full roster."""
        return self.db.query(models.ShowdownTeam).options(
            joinedload(models.ShowdownTeam.team_players).joinedload(models.TeamPlayer.player_card)
        ).filter(models.ShowdownTeam.id == team_id).first()
    
    def get_user_teams(self, user_id: int) -> List[models.ShowdownTeam]:
        """Get all teams for a user."""
        return self.db.query(models.ShowdownTeam).filter(
            models.ShowdownTeam.user_id == user_id
        ).order_by(models.ShowdownTeam.updated_at.desc()).all()
    
    def create(self, user_id: int, name: str, description: Optional[str] = None) -> models.ShowdownTeam:
        """Create a new team."""
        db_team = models.ShowdownTeam(
            user_id=user_id,
            name=name,
            description=description,
            total_points=0,
            player_count=0,
            is_valid=True,  # Empty team is valid
        )
        self.db.add(db_team)
        self.db.commit()
        self.db.refresh(db_team)
        return db_team
    
    def update(self, team_id: int, **kwargs) -> Optional[models.ShowdownTeam]:
        """Update team fields."""
        team = self.get(team_id)
        if not team:
            return None
        
        for key, value in kwargs.items():
            if hasattr(team, key):
                setattr(team, key, value)
        
        self.db.commit()
        self.db.refresh(team)
        return team
    
    def delete(self, team_id: int) -> bool:
        """Delete a team."""
        team = self.get(team_id)
        if not team:
            return False
        
        self.db.delete(team)
        self.db.commit()
        return True
    
    def recalculate_stats(self, team_id: int) -> Optional[models.ShowdownTeam]:
        """Recalculate team points and validate."""
        team = self.get_with_roster(team_id)
        if not team:
            return None
        
        # Calculate total points and player count
        total_points = sum(tp.player_card.points for tp in team.team_players)
        player_count = len(team.team_players)
        
        # Validate team
        is_valid = player_count <= 25 and total_points <= 5000
        
        team.total_points = total_points
        team.player_count = player_count
        team.is_valid = is_valid
        
        self.db.commit()
        self.db.refresh(team)
        return team


class TeamPlayerRepository:
    """Repository for team player operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, team_player_id: int) -> Optional[models.TeamPlayer]:
        """Get team player by ID."""
        return self.db.query(models.TeamPlayer).filter(
            models.TeamPlayer.id == team_player_id
        ).first()
    
    def get_by_team_and_card(
        self, team_id: int, card_id: int
    ) -> Optional[models.TeamPlayer]:
        """Get team player by team and card ID."""
        return self.db.query(models.TeamPlayer).filter(
            models.TeamPlayer.showdown_team_id == team_id,
            models.TeamPlayer.player_card_id == card_id,
        ).first()
    
    def get_team_roster(self, team_id: int) -> List[models.TeamPlayer]:
        """Get all players on a team."""
        return self.db.query(models.TeamPlayer).options(
            joinedload(models.TeamPlayer.player_card)
        ).filter(models.TeamPlayer.showdown_team_id == team_id).all()
    
    def add_player(
        self, team_id: int, card_id: int, **kwargs
    ) -> Optional[models.TeamPlayer]:
        """Add a player to a team."""
        # Check if player already on team
        existing = self.get_by_team_and_card(team_id, card_id)
        if existing:
            return None
        
        db_team_player = models.TeamPlayer(
            showdown_team_id=team_id,
            player_card_id=card_id,
            **kwargs
        )
        self.db.add(db_team_player)
        self.db.commit()
        self.db.refresh(db_team_player)
        return db_team_player
    
    def remove_player(self, team_id: int, card_id: int) -> bool:
        """Remove a player from a team."""
        team_player = self.get_by_team_and_card(team_id, card_id)
        if not team_player:
            return False
        
        self.db.delete(team_player)
        self.db.commit()
        return True
    
    def update_lineup(
        self, team_id: int, card_id: int, **kwargs
    ) -> Optional[models.TeamPlayer]:
        """Update player lineup information."""
        team_player = self.get_by_team_and_card(team_id, card_id)
        if not team_player:
            return None
        
        for key, value in kwargs.items():
            if hasattr(team_player, key) and value is not None:
                setattr(team_player, key, value)
        
        self.db.commit()
        self.db.refresh(team_player)
        return team_player
    
    def clear_batting_order(self, team_id: int) -> None:
        """Clear all batting orders for a team."""
        self.db.query(models.TeamPlayer).filter(
            models.TeamPlayer.showdown_team_id == team_id
        ).update({"batting_order": None})
        self.db.commit()


class GameRepository:
    """Repository for game operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, game_id: str, home_team_id: int, away_team_id: int, 
              game_mode: str = "basic", max_innings: int = 9) -> models.Game:
        """Create a new game."""
        db_game = models.Game(
            game_id=game_id,
            home_team_id=home_team_id,
            away_team_id=away_team_id,
            game_mode=game_mode,
            max_innings=max_innings,
            status="setup"
        )
        self.db.add(db_game)
        self.db.commit()
        self.db.refresh(db_game)
        return db_game
    
    def get_by_id(self, game_id: int) -> Optional[models.Game]:
        """Get game by ID."""
        return self.db.query(models.Game).filter(models.Game.id == game_id).first()
    
    def get_by_game_id(self, game_id: str) -> Optional[models.Game]:
        """Get game by game_id string."""
        return self.db.query(models.Game).filter(models.Game.game_id == game_id).first()
    
    def get_active_games(self, status: str = "in_progress") -> List[models.Game]:
        """Get all active games."""
        return self.db.query(models.Game).filter(
            models.Game.status == status
        ).order_by(models.Game.last_action_at.desc()).all()
    
    def get_games_by_team(self, team_id: int) -> List[models.Game]:
        """Get all games for a team (home or away)."""
        return self.db.query(models.Game).filter(
            or_(
                models.Game.home_team_id == team_id,
                models.Game.away_team_id == team_id
            )
        ).order_by(models.Game.created_at.desc()).all()
    
    def get_games_by_user(self, user_id: int) -> List[models.Game]:
        """Get all games for a user's teams."""
        return self.db.query(models.Game).join(
            models.ShowdownTeam,
            or_(
                models.Game.home_team_id == models.ShowdownTeam.id,
                models.Game.away_team_id == models.ShowdownTeam.id
            )
        ).filter(
            models.ShowdownTeam.user_id == user_id
        ).order_by(models.Game.created_at.desc()).all()
    
    def update_status(self, game_id: int, status: str) -> Optional[models.Game]:
        """Update game status."""
        game = self.get_by_id(game_id)
        if not game:
            return None
        
        game.status = status
        self.db.commit()
        self.db.refresh(game)
        return game
    
    def update_scores(self, game_id: int, home_score: int, away_score: int) -> Optional[models.Game]:
        """Update game scores."""
        game = self.get_by_id(game_id)
        if not game:
            return None
        
        game.home_score = home_score
        game.away_score = away_score
        self.db.commit()
        self.db.refresh(game)
        return game
    
    def complete_game(self, game_id: int, winner_team_id: Optional[int], 
                     final_inning: int) -> Optional[models.Game]:
        """Mark game as completed."""
        game = self.get_by_id(game_id)
        if not game:
            return None
        
        game.status = "completed"
        game.winner_team_id = winner_team_id
        game.final_inning = final_inning
        game.completed_at = func.now()
        self.db.commit()
        self.db.refresh(game)
        return game
    
    def delete(self, game_id: int) -> bool:
        """Delete a game."""
        game = self.get_by_id(game_id)
        if not game:
            return False
        
        self.db.delete(game)
        self.db.commit()
        return True


class GameStateRepository:
    """Repository for game state snapshot operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_snapshot(self, game_id: int, state_data: dict, inning: int,
                       inning_half: str, outs: int, home_score: int, 
                       away_score: int) -> models.GameStateSnapshot:
        """Create a game state snapshot."""
        snapshot = models.GameStateSnapshot(
            game_id=game_id,
            state_data=state_data,
            inning=inning,
            inning_half=inning_half,
            outs=outs,
            home_score=home_score,
            away_score=away_score
        )
        self.db.add(snapshot)
        self.db.commit()
        self.db.refresh(snapshot)
        return snapshot
    
    def get_latest_snapshot(self, game_id: int) -> Optional[models.GameStateSnapshot]:
        """Get the most recent game state snapshot."""
        return self.db.query(models.GameStateSnapshot).filter(
            models.GameStateSnapshot.game_id == game_id
        ).order_by(models.GameStateSnapshot.created_at.desc()).first()
    
    def get_all_snapshots(self, game_id: int) -> List[models.GameStateSnapshot]:
        """Get all snapshots for a game."""
        return self.db.query(models.GameStateSnapshot).filter(
            models.GameStateSnapshot.game_id == game_id
        ).order_by(models.GameStateSnapshot.created_at).all()


class GameEventRepository:
    """Repository for game event operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_event(self, game_id: int, event_type: str, event_data: dict,
                    inning: int, inning_half: str, outs: int,
                    pitcher_id: Optional[int] = None, 
                    batter_id: Optional[int] = None) -> models.GameEvent:
        """Create a game event."""
        event = models.GameEvent(
            game_id=game_id,
            event_type=event_type,
            event_data=event_data,
            inning=inning,
            inning_half=inning_half,
            outs=outs,
            pitcher_id=pitcher_id,
            batter_id=batter_id
        )
        self.db.add(event)
        self.db.commit()
        self.db.refresh(event)
        return event
    
    def get_events_by_game(self, game_id: int, limit: Optional[int] = None) -> List[models.GameEvent]:
        """Get all events for a game."""
        query = self.db.query(models.GameEvent).filter(
            models.GameEvent.game_id == game_id
        ).order_by(models.GameEvent.created_at)
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    def get_events_by_type(self, game_id: int, event_type: str) -> List[models.GameEvent]:
        """Get events by type for a game."""
        return self.db.query(models.GameEvent).filter(
            and_(
                models.GameEvent.game_id == game_id,
                models.GameEvent.event_type == event_type
            )
        ).order_by(models.GameEvent.created_at).all()
    
    def get_recent_events(self, game_id: int, count: int = 10) -> List[models.GameEvent]:
        """Get recent events for a game."""
        return self.db.query(models.GameEvent).filter(
            models.GameEvent.game_id == game_id
        ).order_by(models.GameEvent.created_at.desc()).limit(count).all()


class GameActionRepository:
    """Repository for game action operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_action(self, game_id: int, action_type: str, action_data: dict,
                     success: bool = True, error_message: Optional[str] = None) -> models.GameAction:
        """Create a game action."""
        action = models.GameAction(
            game_id=game_id,
            action_type=action_type,
            action_data=action_data,
            success=success,
            error_message=error_message
        )
        self.db.add(action)
        self.db.commit()
        self.db.refresh(action)
        return action
    
    def get_actions_by_game(self, game_id: int) -> List[models.GameAction]:
        """Get all actions for a game."""
        return self.db.query(models.GameAction).filter(
            models.GameAction.game_id == game_id
        ).order_by(models.GameAction.created_at).all()
    
    def get_recent_actions(self, game_id: int, count: int = 10) -> List[models.GameAction]:
        """Get recent actions for a game."""
        return self.db.query(models.GameAction).filter(
            models.GameAction.game_id == game_id
        ).order_by(models.GameAction.created_at.desc()).limit(count).all()

