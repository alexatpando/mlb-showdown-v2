"""
Factory classes for creating test data objects.
"""
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session

from mlb_showdown.database.models import (
    User, CardSet, Team, UniversalPlayer, PlayerCard,
    ShowdownTeam, ShowdownTeamRoster, Game, GameState as GameStateModel,
    GameEvent, GameAction
)
from mlb_showdown.auth.auth import get_password_hash
from mlb_showdown.cards.constants import PlayerType, Position, SetYear
from mlb_showdown.game.constants import GameMode, GameState


class UserFactory:
    """Factory for creating test users."""
    
    @staticmethod
    def create(
        db: Session,
        username: str = "testuser",
        email: str = "test@example.com",
        password: str = "testpass123",
        **kwargs
    ) -> User:
        """Create a test user."""
        user = User(
            username=username,
            email=email,
            hashed_password=get_password_hash(password),
            **kwargs
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


class CardSetFactory:
    """Factory for creating test card sets."""
    
    @staticmethod
    def create(
        db: Session,
        name: str = "2001",
        year: str = "2001",
        **kwargs
    ) -> CardSet:
        """Create a test card set."""
        card_set = CardSet(
            name=name,
            year=year,
            **kwargs
        )
        db.add(card_set)
        db.commit()
        db.refresh(card_set)
        return card_set


class TeamFactory:
    """Factory for creating test MLB teams."""
    
    @staticmethod
    def create(
        db: Session,
        name: str = "New York Yankees",
        abbreviation: str = "NYY",
        **kwargs
    ) -> Team:
        """Create a test team."""
        team = Team(
            name=name,
            abbreviation=abbreviation,
            **kwargs
        )
        db.add(team)
        db.commit()
        db.refresh(team)
        return team


class UniversalPlayerFactory:
    """Factory for creating test universal players."""
    
    @staticmethod
    def create(
        db: Session,
        name: str = "Test Player",
        mlb_team_id: Optional[int] = None,
        **kwargs
    ) -> UniversalPlayer:
        """Create a test universal player."""
        player = UniversalPlayer(
            name=name,
            mlb_team_id=mlb_team_id,
            **kwargs
        )
        db.add(player)
        db.commit()
        db.refresh(player)
        return player


class PlayerCardFactory:
    """Factory for creating test player cards."""
    
    @staticmethod
    def create(
        db: Session,
        name: str = "Test Player",
        player_type: str = "HITTER",
        set_id: Optional[int] = None,
        universal_player_id: Optional[int] = None,
        command: int = 8,
        onbase: int = 10,
        points: int = 100,
        chart: Optional[Dict] = None,
        **kwargs
    ) -> PlayerCard:
        """Create a test player card."""
        if set_id is None:
            card_set = CardSetFactory.create(db)
            set_id = card_set.id
        
        if chart is None:
            chart = {
                "1-2": "SO",
                "3-4": "GB",
                "5-6": "FB",
                "7-8": "BB",
                "9-10": "1B",
                "11-12": "1B+",
                "13-14": "2B",
                "15-16": "3B",
                "17-18": "HR",
                "19-20": "HR"
            }
        
        card = PlayerCard(
            name=name,
            player_type=player_type,
            set_id=set_id,
            universal_player_id=universal_player_id,
            command=command,
            onbase=onbase,
            points=points,
            chart=chart,
            **kwargs
        )
        db.add(card)
        db.commit()
        db.refresh(card)
        return card


class ShowdownTeamFactory:
    """Factory for creating test Showdown teams."""
    
    @staticmethod
    def create(
        db: Session,
        name: str = "Test Team",
        owner_id: Optional[int] = None,
        **kwargs
    ) -> ShowdownTeam:
        """Create a test Showdown team."""
        if owner_id is None:
            user = UserFactory.create(db)
            owner_id = user.id
        
        team = ShowdownTeam(
            name=name,
            owner_id=owner_id,
            **kwargs
        )
        db.add(team)
        db.commit()
        db.refresh(team)
        return team
    
    @staticmethod
    def create_with_roster(
        db: Session,
        name: str = "Test Team",
        num_players: int = 15,
        **kwargs
    ) -> ShowdownTeam:
        """Create a team with a roster of players."""
        team = ShowdownTeamFactory.create(db, name=name, **kwargs)
        
        for i in range(num_players):
            card = PlayerCardFactory.create(
                db,
                name=f"Player {i+1}",
                points=100 + i * 20
            )
            roster = ShowdownTeamRoster(
                team_id=team.id,
                player_card_id=card.id,
                roster_position=i + 1
            )
            db.add(roster)
        
        db.commit()
        db.refresh(team)
        return team


class GameFactory:
    """Factory for creating test games."""
    
    @staticmethod
    def create(
        db: Session,
        game_id: Optional[str] = None,
        home_team_id: Optional[int] = None,
        away_team_id: Optional[int] = None,
        status: str = "SETUP",
        game_mode: str = "BASIC",
        **kwargs
    ) -> Game:
        """Create a test game."""
        if game_id is None:
            from uuid import uuid4
            game_id = str(uuid4())
        
        if home_team_id is None:
            home_team = ShowdownTeamFactory.create_with_roster(db, name="Home Team")
            home_team_id = home_team.id
        
        if away_team_id is None:
            away_team = ShowdownTeamFactory.create_with_roster(db, name="Away Team")
            away_team_id = away_team.id
        
        game = Game(
            game_id=game_id,
            home_team_id=home_team_id,
            away_team_id=away_team_id,
            status=status,
            game_mode=game_mode,
            **kwargs
        )
        db.add(game)
        db.commit()
        db.refresh(game)
        return game
    
    @staticmethod
    def create_with_state(
        db: Session,
        inning: int = 1,
        is_top: bool = True,
        **kwargs
    ) -> Game:
        """Create a game with initial state."""
        game = GameFactory.create(db, status="IN_PROGRESS", **kwargs)
        
        state_data = {
            "inning": inning,
            "is_top": is_top,
            "outs": 0,
            "home_score": 0,
            "away_score": 0,
            "runners": {"first": None, "second": None, "third": None}
        }
        
        game_state = GameStateModel(
            game_id=game.game_id,
            state_data=state_data
        )
        db.add(game_state)
        db.commit()
        
        return game


class GameEventFactory:
    """Factory for creating test game events."""
    
    @staticmethod
    def create(
        db: Session,
        game_id: str,
        event_type: str = "ROLL",
        event_data: Optional[Dict] = None,
        **kwargs
    ) -> GameEvent:
        """Create a test game event."""
        if event_data is None:
            event_data = {"roll": 10, "result": "1B"}
        
        event = GameEvent(
            game_id=game_id,
            event_type=event_type,
            event_data=event_data,
            **kwargs
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return event


class GameActionFactory:
    """Factory for creating test game actions."""
    
    @staticmethod
    def create(
        db: Session,
        game_id: str,
        action_type: str = "ROLL_DICE",
        action_data: Optional[Dict] = None,
        **kwargs
    ) -> GameAction:
        """Create a test game action."""
        if action_data is None:
            action_data = {"player_id": 1}
        
        action = GameAction(
            game_id=game_id,
            action_type=action_type,
            action_data=action_data,
            **kwargs
        )
        db.add(action)
        db.commit()
        db.refresh(action)
        return action


# Convenience fixture builders
def create_test_user(db: Session, **kwargs) -> User:
    """Quick helper to create a test user."""
    return UserFactory.create(db, **kwargs)


def create_test_card(db: Session, **kwargs) -> PlayerCard:
    """Quick helper to create a test card."""
    return PlayerCardFactory.create(db, **kwargs)


def create_test_team(db: Session, with_roster: bool = False, **kwargs) -> ShowdownTeam:
    """Quick helper to create a test team."""
    if with_roster:
        return ShowdownTeamFactory.create_with_roster(db, **kwargs)
    return ShowdownTeamFactory.create(db, **kwargs)


def create_test_game(db: Session, with_state: bool = False, **kwargs) -> Game:
    """Quick helper to create a test game."""
    if with_state:
        return GameFactory.create_with_state(db, **kwargs)
    return GameFactory.create(db, **kwargs)

