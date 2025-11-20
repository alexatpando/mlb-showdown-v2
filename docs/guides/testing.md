# Testing Infrastructure

This document provides an overview of the testing infrastructure for MLB Showdown V2.

## Summary

The project has comprehensive testing coverage across both backend and frontend:

- **Backend**: pytest with pytest-cov for Python/FastAPI testing
- **SAM Functions**: pytest for AWS Lambda handlers powering the PostgreSQL public API (`backend/infra/sam/tests`)
- **Frontend**: Vitest with React Testing Library for TypeScript/React testing
- **CI/CD**: GitHub Actions workflows for automated testing on every PR
- **Coverage**: 80%+ for critical paths, 60%+ overall

## Quick Start

```bash
# Backend tests
cd backend
pytest --cov=src --cov-report=html
open htmlcov/index.html

# SAM (PostgreSQL API) handlers
cd backend/infra/sam
pytest

# Frontend tests
cd frontend
npm run test:coverage
open coverage/index.html
```

> **Note:** SAM handler tests only exercise request validation by default. End-to-end database testing requires AWS credentials with `secretsmanager:GetSecretValue` access to `card-scraper/postgres-g5RY7f`, or mocks that override `functions.common.postgres.get_pool()`.

## Test Structure

### Backend (`backend/tests/`)

```
backend/tests/
├── conftest.py              # Shared fixtures (db, factories)
├── factories.py             # Test data factories
├── game/                    # Game logic tests (CRITICAL - 80%+)
│   ├── test_dice_roller.py
│   ├── test_game_state.py
│   ├── test_game_service.py
│   ├── test_result_processor.py
│   └── test_action_system.py
├── auth/                    # Authentication tests (CRITICAL - 80%+)
│   ├── test_auth.py
│   ├── test_auth_routes.py
│   └── test_dependencies.py
├── cards/                   # Card calculation tests (CRITICAL - 80%+)
│   ├── test_calculator.py
│   ├── test_chart_accuracy.py
│   └── test_points_valuation.py
├── teams/                   # Team building tests (CRITICAL - 80%+)
│   ├── test_team_validation.py
│   ├── test_lineup_builder.py
│   └── test_team_routes.py
├── api/                     # API route tests (60%+)
│   ├── test_cards_routes.py
│   ├── test_sets_routes.py
│   └── test_games_routes.py
├── database/                # Repository tests (60%+)
│   ├── test_card_repository.py
│   ├── test_game_repository.py
│   └── test_team_repository.py
├── websockets/              # WebSocket tests (60%+)
│   └── test_game_websocket.py
└── integration/             # Integration tests
    ├── test_game_flow.py
    ├── test_team_building_flow.py
    └── test_auth_flow.py
```

### SAM Functions (`backend/infra/sam/tests/`)

```
backend/infra/sam/tests/
├── test_handlers_validation.py   # Query parameter validation for public API routes
├── test_keys.py                  # Key-builder compatibility checks
```

### Frontend (`frontend/`)

```
frontend/
├── test/
│   ├── setup.ts            # Global test configuration
│   ├── utils.tsx           # Custom render with providers
│   └── mocks/
│       └── api.ts          # Mock API responses
├── lib/__tests__/          # Library tests (CRITICAL - 80%+)
│   └── auth.test.tsx
├── components/
│   ├── game/__tests__/     # Game component tests (CRITICAL - 80%+)
│   │   ├── DiceRoller.test.tsx
│   │   ├── Scoreboard.test.tsx
│   │   ├── BaseballDiamond.test.tsx
│   │   └── GameLog.test.tsx
│   ├── teams/__tests__/    # Team building tests (60%+)
│   │   ├── LineupBuilder.test.tsx
│   │   ├── CardSelector.test.tsx
│   │   └── ValidationPanel.test.tsx
│   └── __tests__/          # Shared component tests (60%+)
│       └── Navigation.test.tsx
```

## Coverage Requirements

### Critical Paths (80%+ Required)

These modules contain core business logic and must have high test coverage:

**Backend:**
- `src/mlb_showdown/game/` - All game logic files
  - dice_roller.py - Dice rolling mechanics
  - game_state.py - Game state management
  - game_service.py - Game service orchestration
  - result_processor.py - Result calculation
  - action_system.py - Turn-based actions
- `src/mlb_showdown/auth/auth.py` - JWT and password hashing
- `src/mlb_showdown/cards/calculator.py` - Card calculation algorithms
- Team validation logic in routes and repositories

**Frontend:**
- `lib/auth.tsx` - Authentication context and hooks
- `lib/hooks/useGameSocket.ts` - WebSocket game connection
- `components/game/` - All game UI components
  - DiceRoller.tsx
  - Scoreboard.tsx
  - BaseballDiamond.tsx
  - GameLog.tsx
  - PitcherStatus.tsx
  - InGameLineupManager.tsx

### Standard Coverage (60%+ Required)

All other modules should maintain at least 60% coverage:

**Backend:**
- API routes (`src/mlb_showdown/api/routes/`)
- Repositories (`src/mlb_showdown/database/repositories.py`)
- WebSocket handlers (`src/mlb_showdown/api/websockets/`)

**Frontend:**
- Team building components
- Card browsing components
- Navigation and layout components
- Utility functions

## Test Commands

### Backend

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html --cov-report=term-missing

# Run specific test categories
pytest -m unit              # Fast unit tests
pytest -m integration       # Integration tests
pytest -m slow              # Slow tests

# Run specific test file
pytest tests/game/test_dice_roller.py

# Run specific test
pytest tests/game/test_dice_roller.py::TestDiceRoller::test_roll_d20_returns_valid_value

# Check coverage for critical paths
pytest --cov=src/mlb_showdown/game --cov-fail-under=80 tests/game/
pytest --cov=src/mlb_showdown/auth/auth.py --cov-fail-under=80 tests/auth/test_auth.py
pytest --cov=src/mlb_showdown/cards/calculator.py --cov-fail-under=80 tests/cards/test_calculator.py

# Run tests in parallel (faster)
pytest -n auto

# Run with verbose output
pytest -vv
```

### Frontend

```bash
cd frontend

# Run all tests
npm test

# Run in watch mode (re-runs on file changes)
npm run test:watch

# Run with coverage
npm run test:coverage

# Run with UI (interactive)
npm run test:ui

# Run specific test file
npm test -- auth.test.tsx

# Run tests matching pattern
npm test -- --grep "DiceRoller"

# Run with verbose output
npm test -- --reporter=verbose
```

## Continuous Integration

Tests run automatically on every push and pull request via GitHub Actions.

**Workflow:** `.github/workflows/test.yml`

The CI pipeline includes:

1. **Backend Tests**
   - Sets up Python 3.11
   - Installs dependencies
   - Starts PostgreSQL service
   - Runs database migrations
   - Executes pytest with coverage
   - Checks critical path coverage (80%+)
   - Checks overall coverage (60%+)
   - Uploads coverage to Codecov

2. **Frontend Tests**
   - Sets up Node.js 20
   - Installs dependencies
   - Executes Vitest with coverage
   - Checks critical path coverage (80%+)
   - Checks overall coverage (60%+)
   - Uploads coverage to Codecov

3. **Linting**
   - Python: black, isort, flake8, mypy
   - TypeScript: ESLint

### Viewing CI Results

- Check the "Actions" tab on GitHub
- View coverage reports on Codecov (when configured)
- PR comments show coverage changes

## Writing Tests

### Backend Test Example

```python
import pytest
from mlb_showdown.game.core.dice_roller import DiceRoller

def test_roll_d20_returns_valid_value():
    """Test that d20 roll returns a value between 1 and 20."""
    roller = DiceRoller()
    roll = roller.roll_d20()
    
    assert 1 <= roll <= 20

def test_with_database(db, user_factory):
    """Test using database and factories."""
    user = user_factory(username="testuser")
    
    assert user.username == "testuser"
    assert user.id is not None
```

### Frontend Test Example

```tsx
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@/test/utils'
import DiceRoller from '../DiceRoller'

describe('DiceRoller', () => {
  it('should call onRoll when clicked', () => {
    const handleRoll = vi.fn()
    render(<DiceRoller onRoll={handleRoll} disabled={false} />)
    
    const button = screen.getByRole('button')
    fireEvent.click(button)
    
    expect(handleRoll).toHaveBeenCalledTimes(1)
  })
})
```

## Test Fixtures and Factories

### Backend Factories

Located in `backend/tests/factories.py`:

```python
from tests.factories import (
    UserFactory,
    PlayerCardFactory,
    ShowdownTeamFactory,
    GameFactory
)

# Create test data
user = UserFactory.create(db, username="testuser")
card = PlayerCardFactory.create(db, name="Test Card", points=100)
team = ShowdownTeamFactory.create_with_roster(db, num_players=15)
game = GameFactory.create_with_state(db, inning=3)
```

### Frontend Mocks

Located in `frontend/test/mocks/api.ts`:

```tsx
import { createMockApi, mockUser, mockCard } from '@/test/mocks/api'

// Use mock API
const api = createMockApi()
api.login.mockResolvedValue({ access_token: 'token' })

// Use mock data
const user = mockUser
const card = createTestCard({ points: 200 })
```

## Best Practices

1. **Test Behavior, Not Implementation**
   - Focus on what the code does, not how it does it
   - Test public APIs, not internal details

2. **Keep Tests Fast**
   - Unit tests should run in milliseconds
   - Use in-memory SQLite for backend tests
   - Mock external services (APIs, WebSockets)

3. **Isolated Tests**
   - Each test should be independent
   - Use fixtures and factories for test data
   - Clean up after each test

4. **Clear Test Names**
   - `test_roll_d20_returns_valid_value()` ✅
   - `test_dice()` ❌

5. **Arrange-Act-Assert Pattern**
   ```python
   def test_example():
       # Arrange - Set up test data
       roller = DiceRoller(seed=42)
       
       # Act - Perform the action
       result = roller.roll_d20()
       
       # Assert - Verify the results
       assert 1 <= result <= 20
   ```

6. **Test Edge Cases**
   - Empty inputs
   - Null/undefined values
   - Boundary conditions
   - Error conditions

7. **Use Markers**
   ```python
   @pytest.mark.unit
   def test_fast():
       pass
   
   @pytest.mark.integration
   def test_with_db(db):
       pass
   ```

## Debugging Tests

### Backend

```bash
# Run with print statements visible
pytest -s

# Drop into debugger on failure
pytest --pdb

# Run specific test with verbose output
pytest -vv tests/game/test_dice_roller.py::TestDiceRoller::test_roll_d20_returns_valid_value
```

### Frontend

```bash
# Run with console output
npm test -- --reporter=verbose

# Run specific test
npm test -- DiceRoller.test.tsx

# Run in watch mode for debugging
npm run test:watch
```

## Coverage Reports

### Viewing Coverage

**Backend:**
```bash
cd backend
pytest --cov=src --cov-report=html
open htmlcov/index.html
```

**Frontend:**
```bash
cd frontend
npm run test:coverage
open coverage/index.html
```

### Coverage Badges

Update README badges with actual coverage:

```markdown
![Backend Coverage](https://codecov.io/gh/username/mlb-showdown-v2/branch/main/graph/badge.svg?flag=backend)
![Frontend Coverage](https://codecov.io/gh/username/mlb-showdown-v2/branch/main/graph/badge.svg?flag=frontend)
```

## Resources

### Backend Testing
- [pytest documentation](https://docs.pytest.org/)
- [pytest-cov documentation](https://pytest-cov.readthedocs.io/)
- [FastAPI testing guide](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy testing patterns](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html)

### Frontend Testing
- [Vitest documentation](https://vitest.dev/)
- [React Testing Library](https://testing-library.com/react)
- [Testing Library queries](https://testing-library.com/docs/queries/about)
- [jest-dom matchers](https://github.com/testing-library/jest-dom)
- [Common testing mistakes](https://kentcdodds.com/blog/common-mistakes-with-react-testing-library)

## Maintenance

### Adding New Tests

1. Create test file in appropriate directory
2. Follow naming convention: `test_*.py` or `*.test.tsx`
3. Use fixtures/factories for test data
4. Run tests locally before committing
5. Ensure coverage meets thresholds

### Updating Tests

1. Update tests when changing functionality
2. Refactor tests to match code changes
3. Keep tests maintainable and readable
4. Remove obsolete tests

### Monitoring Coverage

1. Check coverage reports regularly
2. Identify uncovered code paths
3. Add tests for critical paths first
4. Maintain or improve coverage over time

---

**Last Updated**: November 10, 2025

