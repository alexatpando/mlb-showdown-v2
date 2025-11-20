"""
Pytest configuration and shared fixtures for MLB Showdown tests.
"""
import os
import pytest
from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from mlb_showdown.database.models import Base
from mlb_showdown.core.config import Settings

# Use in-memory SQLite for tests
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="session")
def test_settings() -> Settings:
    """Create test settings."""
    return Settings(
        database_url=TEST_DATABASE_URL,
        secret_key="test-secret-key-for-testing-only",
        environment="test"
    )


@pytest.fixture(scope="function")
def engine():
    """Create a test database engine."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    # Enable foreign keys for SQLite
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    yield engine
    
    # Drop all tables
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(engine) -> Generator[Session, None, None]:
    """Create a test database session."""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture(scope="function")
def db(db_session) -> Session:
    """Alias for db_session for shorter fixture name."""
    return db_session


# Factory fixtures
@pytest.fixture
def user_factory(db):
    """Factory fixture for creating test users."""
    from tests.factories import UserFactory
    return lambda **kwargs: UserFactory.create(db, **kwargs)


@pytest.fixture
def card_factory(db):
    """Factory fixture for creating test cards."""
    from tests.factories import PlayerCardFactory
    return lambda **kwargs: PlayerCardFactory.create(db, **kwargs)


@pytest.fixture
def team_factory(db):
    """Factory fixture for creating test teams."""
    from tests.factories import ShowdownTeamFactory
    return lambda **kwargs: ShowdownTeamFactory.create(db, **kwargs)


@pytest.fixture
def game_factory(db):
    """Factory fixture for creating test games."""
    from tests.factories import GameFactory
    return lambda **kwargs: GameFactory.create(db, **kwargs)


@pytest.fixture
def card_set_factory(db):
    """Factory fixture for creating test card sets."""
    from tests.factories import CardSetFactory
    return lambda **kwargs: CardSetFactory.create(db, **kwargs)


@pytest.fixture
def mlb_team_factory(db):
    """Factory fixture for creating test MLB teams."""
    from tests.factories import TeamFactory
    return lambda **kwargs: TeamFactory.create(db, **kwargs)

