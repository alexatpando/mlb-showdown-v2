# Backend Testing Guide

This directory contains all tests for the MLB Showdown backend API.

## Running Tests

### Run all tests
```bash
cd backend
pytest
```

### Run with coverage report
```bash
pytest --cov=src --cov-report=html --cov-report=term-missing
```

### Run specific test categories
```bash
# Run only unit tests (fast)
pytest -m unit

# Run only integration tests
pytest -m integration

# Run a specific test file
pytest tests/game/test_dice_roller.py

# Run a specific test
pytest tests/game/test_dice_roller.py::TestDiceRoller::test_roll_d20_returns_valid_value
```

### Run with verbose output
```bash
pytest -v
```

### Run tests in parallel (faster)
```bash
pip install pytest-xdist
pytest -n auto
```

## Test Structure

```
tests/
├── conftest.py           # Shared fixtures and configuration
├── factories.py          # Test data factories
├── game/                 # Game logic tests (CRITICAL PATH - 80%+ coverage required)
│   ├── test_dice_roller.py
│   ├── test_game_state.py
│   ├── test_game_service.py
│   ├── test_result_processor.py
│   └── test_action_system.py
├── auth/                 # Authentication tests (CRITICAL PATH - 80%+ coverage)
│   ├── test_auth.py
│   ├── test_auth_routes.py
│   └── test_dependencies.py
├── cards/                # Card calculation tests (CRITICAL PATH - 80%+ coverage)
│   ├── test_calculator.py
│   ├── test_chart_accuracy.py
│   └── test_points_valuation.py
├── teams/                # Team building tests (CRITICAL PATH - 80%+ coverage)
│   ├── test_team_validation.py
│   ├── test_lineup_builder.py
│   └── test_team_routes.py
├── api/                  # API route tests (60%+ coverage)
│   ├── test_cards_routes.py
│   ├── test_sets_routes.py
│   └── test_games_routes.py
├── database/             # Repository tests (60%+ coverage)
│   ├── test_card_repository.py
│   ├── test_game_repository.py
│   └── test_team_repository.py
├── websockets/           # WebSocket tests (60%+ coverage)
│   └── test_game_websocket.py
└── integration/          # End-to-end integration tests
    ├── test_game_flow.py
    ├── test_team_building_flow.py
    └── test_auth_flow.py
```

## Coverage Requirements

### Critical Paths (80%+ coverage required)
- `src/mlb_showdown/game/` - All game logic
- `src/mlb_showdown/auth/auth.py` - Authentication utilities
- `src/mlb_showdown/cards/calculator.py` - Card calculation logic
- Team validation in routes and repositories

### Standard Coverage (60%+ overall)
- All other modules (API routes, repositories, websockets)

### Checking Coverage
```bash
# Generate HTML coverage report
pytest --cov=src --cov-report=html
open htmlcov/index.html

# Check coverage for specific module
pytest --cov=src/mlb_showdown/game --cov-report=term-missing

# Fail if coverage is below threshold
pytest --cov=src --cov-fail-under=60
```

## Writing Tests

### Test Naming Convention
- Test files: `test_*.py`
- Test classes: `Test*`
- Test functions: `test_*`

### Using Fixtures

Fixtures are defined in `conftest.py`:

```python
def test_example(db, user_factory, card_factory):
    """Example test using fixtures."""
    # Create a user
    user = user_factory(username="testuser")
    
    # Create a card
    card = card_factory(name="Test Card", points=100)
    
    # Test something
    assert card.points == 100
```

### Using Factories

```python
from tests.factories import (
    UserFactory,
    PlayerCardFactory,
    ShowdownTeamFactory,
    GameFactory
)

def test_with_factories(db):
    """Example using factories directly."""
    # Create user
    user = UserFactory.create(db, username="testuser")
    
    # Create team with full roster
    team = ShowdownTeamFactory.create_with_roster(
        db, 
        name="Test Team",
        num_players=15
    )
    
    # Create game with state
    game = GameFactory.create_with_state(
        db,
        home_team_id=team.id,
        inning=3,
        is_top=False
    )
```

### Test Organization

Follow the **Arrange-Act-Assert** pattern:

```python
def test_example():
    """Test description."""
    # Arrange - Set up test data
    calculator = CardCalculator()
    stats = PlayerStats(obp=0.350, slg=0.450)
    
    # Act - Perform the action
    result = calculator.calculate_card(stats, PlayerType.HITTER, 2001)
    
    # Assert - Verify the results
    assert result.command >= 1
    assert result.points > 0
```

### Markers

Use markers to categorize tests:

```python
import pytest

@pytest.mark.unit
def test_fast_unit_test():
    """Fast isolated test."""
    pass

@pytest.mark.integration
def test_with_database(db):
    """Test that uses database."""
    pass

@pytest.mark.slow
def test_long_running():
    """Test that takes a while."""
    pass
```

## Testing API Endpoints

Use FastAPI's TestClient:

```python
from fastapi.testclient import TestClient
from mlb_showdown.api.main import app

def test_api_endpoint():
    """Test an API endpoint."""
    client = TestClient(app)
    response = client.get("/api/cards")
    
    assert response.status_code == 200
    assert "cards" in response.json()
```

## Debugging Tests

### Run with print statements
```bash
pytest -s  # Don't capture stdout
```

### Run with debugger
```bash
pytest --pdb  # Drop into debugger on failure
```

### Run specific test with verbose output
```bash
pytest -vv tests/game/test_dice_roller.py::TestDiceRoller::test_roll_d20_returns_valid_value
```

## Common Issues

### Import Errors
Make sure the package is installed in development mode:
```bash
pip install -e .
```

### Database Issues
Tests use in-memory SQLite by default. If you see database errors, check:
- Foreign key constraints are enabled
- Models are properly imported in conftest.py

### Async Tests
For async functions, use `pytest-asyncio`:
```python
@pytest.mark.asyncio
async def test_async_function():
    """Test async function."""
    result = await some_async_function()
    assert result is not None
```

## Best Practices

1. **Test Behavior, Not Implementation**: Focus on what the code does, not how it does it
2. **Keep Tests Fast**: Unit tests should run in milliseconds
3. **Isolated Tests**: Each test should be independent with no shared state
4. **Clear Naming**: Test names should describe what they test
5. **One Assertion Per Concept**: Test one thing at a time (but multiple asserts are OK)
6. **Use Factories**: Don't repeat test data setup
7. **Mock External Services**: Don't call real APIs or services in tests
8. **Test Edge Cases**: Empty inputs, null values, boundary conditions
9. **Test Error Conditions**: Not just the happy path

## Continuous Integration

Tests run automatically on every PR via GitHub Actions. See `.github/workflows/test.yml`.

- All tests must pass
- Coverage must meet thresholds (80% for critical paths, 60% overall)
- Linting must pass (black, isort, flake8)

## Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest-cov documentation](https://pytest-cov.readthedocs.io/)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy testing](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites)

