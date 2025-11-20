# Backend Architecture Guide

## Overview

The MLB Showdown V2 backend is built with **FastAPI** (Python 3.11+), **PostgreSQL**, and follows a **clean architecture pattern** with clear separation of concerns.

## Tech Stack

- **FastAPI**: Modern, fast Python web framework
- **SQLAlchemy**: ORM for database operations
- **Alembic**: Database migration management
- **Pydantic**: Data validation and serialization
- **PostgreSQL**: Primary database
- **Pillow**: Card image generation
- **JWT/Bcrypt**: Authentication and security

## Project Structure

```
backend/
├── src/mlb_showdown/
│   ├── api/                    # API layer
│   │   ├── main.py            # FastAPI application
│   │   ├── routes/            # API endpoints
│   │   │   ├── auth.py        # Authentication
│   │   │   ├── cards.py       # Card browsing
│   │   │   ├── games.py       # Game management
│   │   │   └── teams_builder.py # Team building
│   │   └── websockets/        # WebSocket handlers
│   │       └── game_socket.py # Real-time game updates
│   │
│   ├── auth/                  # Authentication module
│   │   ├── auth.py           # JWT & password utilities
│   │   └── dependencies.py   # Auth dependencies
│   │
│   ├── cards/                 # Card generation
│   │   ├── calculator.py     # Card calculation engine
│   │   ├── constants.py      # Game constants
│   │   ├── models.py         # Pydantic models
│   │   ├── renderer.py       # Image generation
│   │   └── cache.py          # Image caching
│   │
│   ├── core/                  # Core utilities
│   │   ├── config.py         # Configuration
│   │   └── schemas.py        # Shared schemas
│   │
│   ├── database/             # Database layer
│   │   ├── models.py         # SQLAlchemy models
│   │   ├── repositories.py   # Data access layer
│   │   └── session.py        # DB session management
│   │
│   └── game/                 # Game engine
│       ├── constants.py      # Game constants
│       ├── core/             # Core game logic
│       │   ├── dice_roller.py       # Dice mechanics
│       │   ├── game_state.py        # State management
│       │   ├── result_processor.py  # Result processing
│       │   └── player_manager.py    # Player operations
│       └── services/         # Game services
│           ├── game_service.py         # Main game service
│           ├── event_system.py         # Event publishing
│           ├── action_system.py        # Action handling
│           ├── special_abilities_service.py  # Special abilities
│           ├── substitution_service.py       # Substitutions
│           └── pitcher_fatigue_service.py    # Pitcher tracking
│
├── alembic/                  # Database migrations
│   └── versions/            # Migration files
├── tests/                   # Test suite
├── scripts/                 # Utility scripts
└── static/                  # Static assets
```

## Architectural Patterns

### 1. Layered Architecture

```
┌─────────────────────────────────────┐
│         API Layer (FastAPI)         │ ← HTTP/WebSocket endpoints
├─────────────────────────────────────┤
│        Service Layer                │ ← Business logic
├─────────────────────────────────────┤
│        Repository Layer             │ ← Data access
├─────────────────────────────────────┤
│        Database (PostgreSQL)        │ ← Persistence
└─────────────────────────────────────┘
```

**Benefits:**
- Clear separation of concerns
- Easy to test each layer independently
- Flexible to swap implementations
- Maintainable and scalable

### 2. Repository Pattern

All database access goes through repository classes:

```python
class PlayerCardRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, card_id: int) -> Optional[PlayerCard]:
        return self.db.query(PlayerCard).filter(PlayerCard.id == card_id).first()
    
    def list_with_filters(self, filters: CardFilters) -> List[PlayerCard]:
        query = self.db.query(PlayerCard)
        # Apply filters...
        return query.all()
```

**Benefits:**
- Abstraction over database operations
- Easier to mock for testing
- Centralized query logic
- Can switch databases with minimal changes

### 3. Dependency Injection

FastAPI's dependency system provides services to endpoints:

```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/api/cards/{id}")
async def get_card(
    card_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = PlayerCardRepository(db)
    return repo.get_by_id(card_id)
```

**Benefits:**
- Automatic resource cleanup
- Easy to override for testing
- Clear dependencies in function signature
- Supports async operations

### 4. Event-Driven Architecture (Game System)

The game system uses an event bus for real-time updates:

```python
# Publish events
event_bus.publish("game_started", GameEvent(...))

# Subscribe to events
event_bus.subscribe("game_*", handle_game_event)

# WebSocket receives and broadcasts
ws_manager.broadcast_to_game(game_id, event)
```

**Benefits:**
- Decoupled components
- Real-time updates via WebSocket
- Easy to add new event listeners
- Supports replay and audit logs

## Core Components

### 1. API Layer (`api/`)

**Purpose**: HTTP/WebSocket endpoints and request handling

**Key Files:**
- `main.py`: FastAPI app configuration, CORS, startup events
- `routes/*.py`: Endpoint definitions organized by domain
- `websockets/game_socket.py`: Real-time game communication

**Responsibilities:**
- Request validation (Pydantic)
- Response serialization
- Error handling
- Authentication/authorization
- WebSocket connection management

### 2. Authentication (`auth/`)

**Purpose**: User authentication and authorization

**Components:**
- JWT token generation and validation
- Password hashing with bcrypt
- Current user dependency for protected routes

**Security Features:**
- Secure password storage (bcrypt)
- Token-based authentication
- Token expiry handling
- Protected route decorators

### 3. Card System (`cards/`)

**Purpose**: MLB Showdown card generation and management

**Components:**
- **Calculator**: Generates card stats from MLB data
- **Renderer**: Creates card images with Pillow
- **Cache**: Stores generated images for performance
- **Constants**: Game constants (sets, positions, results)

**Card Generation Flow:**
```
MLB Stats → Calculator → Card Data → Renderer → PNG Image → Cache → API Response
```

### 4. Database Layer (`database/`)

**Purpose**: Data persistence and retrieval

**Models:**
- `User`: User accounts
- `CardSet`: MLB Showdown sets (2000, 2001, 2004, 2005, Classic, Expanded)
- `Team`: MLB teams with branding
- `UniversalPlayer`: Player information across seasons
- `PlayerCard`: Complete card data
- `ShowdownTeam`: User-created teams
- `TeamPlayer`: Team roster with lineup info
- `Game`: Game sessions
- `GameStateSnapshot`: Saved game states
- `GameEvent`: Event log
- `GameAction`: Action history

**Repositories:**
- Abstract database operations
- Handle complex queries
- Provide type-safe interfaces
- Support pagination and filtering

### 5. Game Engine (`game/`)

**Purpose**: MLB Showdown game logic and mechanics

**Core Components:**

#### Dice Roller (`core/dice_roller.py`)
- 20-sided die mechanics
- Specialized rolls (fielding, speed, arm, double play)
- Roll history tracking
- Deterministic testing support

#### Game State Manager (`core/game_state.py`)
- Complete state machine (8 states)
- Inning management (9+ innings)
- Pitch/swing mechanics
- Score and base runner tracking
- Lineup rotation

#### Result Processor (`core/result_processor.py`)
- Processes all 10 chart results
- Extra base attempts
- Double play execution
- Tag-up mechanics
- Ground ball advancement

#### Player Manager (`core/player_manager.py`)
- Position eligibility
- Lineup validation
- Fielding validation
- Team roster management

**Services:**

#### Game Service (`services/game_service.py`)
- Orchestrates game operations
- Executes actions
- Publishes events
- Persists state

#### Event System (`services/event_system.py`)
- Pub/sub event bus
- Event creation and publishing
- Wildcard subscriptions
- WebSocket integration

#### Action System (`services/action_system.py`)
- Action types and validation
- Turn-based action handling
- Action result formatting

#### Special Abilities (`services/special_abilities_service.py`)
- All 11 special abilities
- Usage tracking (per-game, per-inning)
- Validation and activation

#### Substitution Service (`services/substitution_service.py`)
- Pitching changes
- Pinch hitters/runners
- Defensive replacements
- Run charging

#### Pitcher Fatigue (`services/pitcher_fatigue_service.py`)
- IP tracking
- Fatigue penalties
- Expert mode rules

## API Design

### REST Endpoints

**Authentication:**
- `POST /api/auth/register` - Create account
- `POST /api/auth/login` - Login (get JWT)
- `GET /api/auth/me` - Get current user

**Cards:**
- `GET /api/cards` - List with filters
- `GET /api/cards/{id}` - Get details
- `GET /api/cards/{id}/image` - Get image

**Sets & Teams:**
- `GET /api/sets` - List sets
- `GET /api/teams` - List MLB teams

**Team Building:**
- `GET /api/teams` - List user teams
- `POST /api/teams` - Create team
- `GET /api/teams/{id}` - Get team
- `PUT /api/teams/{id}` - Update team
- `DELETE /api/teams/{id}` - Delete team
- `POST /api/teams/{id}/players` - Add player
- `DELETE /api/teams/{id}/players/{card_id}` - Remove player
- `PUT /api/teams/{id}/players/{card_id}` - Update lineup
- `GET /api/teams/{id}/validate` - Validate team
- `GET /api/teams/{id}/export` - Export team
- `POST /api/teams/import` - Import team

**Games:**
- `GET /api/games` - List games
- `POST /api/games` - Create game
- `GET /api/games/{id}` - Get game
- `GET /api/games/{id}/state` - Get state
- `POST /api/games/{id}/start` - Start game
- `POST /api/games/{id}/actions` - Execute action
- `GET /api/games/{id}/events` - Get events
- `DELETE /api/games/{id}` - Delete game

**WebSocket:**
- `WS /ws/games/{id}` - Real-time game updates

### Response Format

**Success Response:**
```json
{
  "id": 123,
  "name": "Derek Jeter",
  "set": "2001",
  "points": 460
}
```

**Error Response:**
```json
{
  "detail": "Card not found"
}
```

**List Response:**
```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "size": 20,
  "pages": 5
}
```

## Database Schema

### Key Relationships

```
User ─┬─ ShowdownTeam ─── TeamPlayer ─── PlayerCard
      │
      └─ Game ─┬─ GameStateSnapshot
                ├─ GameEvent
                └─ GameAction

CardSet ─── PlayerCard ─── UniversalPlayer
Team ─── PlayerCard
```

### Indexes

Optimized indexes for:
- Card filtering (set, team, type, points, command)
- Player search (name)
- User lookups (username, email)
- Game queries (status, user_id)
- Event filtering (game_id, event_type)

## Configuration

**Environment Variables** (`.env`):
```env
DATABASE_URL=postgresql://user:pass@localhost:5432/mlb_showdown
SECRET_KEY=your-secret-key-for-jwt
DEBUG=true
CORS_ORIGINS=http://localhost:3000
```

**Settings** (`core/config.py`):
```python
class Settings(BaseSettings):
    database_url: str
    secret_key: str
    debug: bool = False
    cors_origins: List[str] = ["http://localhost:3000"]
    
    class Config:
        env_file = ".env"
```

## Testing Strategy

### Test Structure

```
tests/
├── conftest.py              # Shared fixtures
├── factories.py             # Test data factories
├── auth/
│   └── test_auth.py        # Auth tests (80%+ coverage)
├── cards/
│   └── test_calculator.py  # Card tests (80%+ coverage)
├── game/
│   ├── test_dice_roller.py        # Dice tests (80%+ coverage)
│   ├── test_game_state.py         # State tests (80%+ coverage)
│   ├── test_player_manager.py     # Player tests
│   ├── test_special_abilities.py  # Abilities tests
│   ├── test_substitutions.py      # Substitution tests
│   └── test_advanced_results.py   # Result tests
└── api/
    └── test_routes.py      # API tests
```

### Test Fixtures

```python
@pytest.fixture
def db():
    """In-memory SQLite database for testing"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine)
    yield session
    session.close()

@pytest.fixture
def user_factory(db):
    """Factory for creating test users"""
    def create(**kwargs):
        user = User(**kwargs)
        db.add(user)
        db.commit()
        return user
    return create
```

### Coverage Requirements

- **Critical paths**: 80%+ (game logic, auth, calculator)
- **Overall project**: 60%+

## Performance Considerations

### 1. Database Optimization
- Indexes on frequently queried fields
- Pagination for large result sets
- Connection pooling
- Query optimization

### 2. Image Caching
- File-based cache for card images
- Cache key: `card_{id}_{set_name}.png`
- Instant response for cached images
- Background generation for cache misses

### 3. WebSocket Efficiency
- Global game service instance
- Shared event bus
- Connection pooling
- Minimal state broadcasting

### 4. Async Support
- FastAPI async endpoints
- Async database operations where beneficial
- Non-blocking WebSocket handlers

## Security

### Authentication
- JWT tokens with expiry
- Secure password hashing (bcrypt)
- Protected routes with dependencies

### Authorization
- User ownership validation
- Team access control
- Game participant validation

### Input Validation
- Pydantic model validation
- SQL injection prevention (SQLAlchemy)
- CORS configuration
- Rate limiting (future)

## Deployment

### Production Setup

1. **Environment**: Set production environment variables
2. **Database**: PostgreSQL with proper connection pooling
3. **Migrations**: Run `alembic upgrade head`
4. **Server**: Gunicorn or Uvicorn workers
5. **Reverse Proxy**: Nginx for static files and SSL

### Serverless API (AWS SAM + Lambda Containers)

The public card-browsing API is deployed through AWS SAM using a container-based Lambda function to avoid the 50 MB zip limit and guarantee that native dependencies (e.g., `psycopg`) are available at runtime.

**Deployment Process:**

1. Build the container image (SAM uses the Dockerfile in `backend/serverless/functions/`):
   ```bash
   cd infrastructure/sam
   sam build --template backend.yaml --use-container
   ```
   The `--use-container` flag ensures cross-platform builds (required when building on ARM64/Apple Silicon for x86_64 Lambda).

2. Deploy the stack (SAM automatically pushes the image to ECR):
   ```bash
   sam deploy --config-env backend --force-upload
   ```
   The `image_repositories` configuration in `samconfig.yaml` handles ECR repository mapping automatically.

3. Verify deployment:
   ```bash
   ./verify-deployment.sh
   ```
   This script checks that ImageConfig is set correctly, the function is active, and can be invoked successfully.

**Key Configuration:**

- **ImageConfig.Command**: Explicitly set in `backend.yaml` to `handlers.router.lambda_handler` for reliable handler execution
- **Dockerfile CMD**: Set as fallback in case ImageConfig is not applied
- **Cross-platform builds**: Use `--use-container` to build x86_64 images on any platform
- **Simplified workflow**: `sam deploy` handles container image packaging and ECR push automatically

The Dockerfile installs Python requirements, copies the Lambda handlers, sets the working directory to `/var/task`, and sets `handlers.router.lambda_handler` as the entry point. The SAM template's `ImageConfig.Command` takes precedence over the Dockerfile CMD, ensuring reliable deployments.
6. **Monitoring**: Logging and error tracking

### Docker (Future)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "mlb_showdown.api.main:app", "--host", "0.0.0.0"]
```

## Best Practices

1. **Type Hints**: Use Python type hints everywhere
2. **Pydantic Models**: Validate all inputs/outputs
3. **Repository Pattern**: Abstract database access
4. **Dependency Injection**: Use FastAPI dependencies
5. **Error Handling**: Consistent error responses
6. **Logging**: Structured logging for debugging
7. **Testing**: High coverage for critical paths
8. **Documentation**: Docstrings and API docs
9. **Migrations**: Always use Alembic for schema changes
10. **Security**: Never commit secrets, use environment variables

## Common Tasks

### Adding a New API Endpoint

1. Create route in `api/routes/`
2. Define Pydantic schemas in `core/schemas.py`
3. Implement repository methods if needed
4. Add authentication if required
5. Write tests
6. Update API documentation

### Adding a New Database Model

1. Define model in `database/models.py`
2. Create repository in `database/repositories.py`
3. Generate migration: `alembic revision --autogenerate`
4. Review and apply migration: `alembic upgrade head`
5. Write tests

### Adding a New Game Feature

1. Update game constants if needed
2. Implement logic in `game/core/` or `game/services/`
3. Add action types in `action_system.py`
4. Update `game_service.py` to handle new actions
5. Create event types in `event_system.py`
6. Write comprehensive tests
7. Update frontend to support new feature

## Troubleshooting

### Database Connection Issues
- Check DATABASE_URL in `.env`
- Verify PostgreSQL is running
- Check connection permissions

### Migration Errors
- Review migration file before applying
- Use `alembic downgrade -1` to rollback
- Check for conflicting migrations

### WebSocket Not Working
- Verify backend startup logs
- Check for "WebSocket manager initialized"
- Ensure global game service is initialized
- Review CORS settings

### Image Generation Slow
- Check if Pillow is installed
- Verify cache directory exists and is writable
- Consider pre-generating images during seeding

## Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://docs.pydantic.dev/)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

---

This architecture provides a solid foundation for building a scalable, maintainable MLB Showdown application with clean separation of concerns and modern best practices.

