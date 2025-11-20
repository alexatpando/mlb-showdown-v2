# MLB Showdown Backend

FastAPI backend service for the MLB Showdown card game application.

## Features

- **Card Browsing**: Search, filter, and view MLB Showdown player cards
- **Card Generation**: Create authentic player cards from MLB statistics
- **Team Building**: Build and manage teams within point constraints (Coming Soon)
- **Game Engine**: Play live games with complete rule implementation (Coming Soon)

## Project Structure

```
backend/
├── src/mlb_showdown/
│   ├── api/              # FastAPI routes and endpoints
│   ├── cards/            # Card generation and management
│   ├── core/             # Core utilities and configuration
│   ├── database/         # Database models and repositories
│   └── game/             # Game engine logic
├── tests/                # Test suite
├── alembic/             # Database migrations
└── static/              # Static assets (templates, logos)
```

## Setup

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 14 or higher
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

### Installation

1. **Clone the repository** (if you haven't already):
   ```bash
   cd /Users/noboa/Projects/mlb-showdown-v2/backend
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   # Using uv (recommended)
   uv pip install -e ".[dev]"
   
   # Or using pip
   pip install -e ".[dev]"
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Set up the database**:
   ```bash
   # Create the database
   createdb mlb_showdown
   
   # Run migrations
   alembic upgrade head
   ```

## Running the Application

### Development Server

```bash
# Using uvicorn directly
uvicorn mlb_showdown.api.main:app --reload --host 0.0.0.0 --port 8000

# Or using the Python module
python -m mlb_showdown.api.main
```

The API will be available at:
- API: http://localhost:8000
- Interactive API docs: http://localhost:8000/api/docs
- Alternative docs: http://localhost:8000/api/redoc

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_cards.py
```

## Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# View migration history
alembic history
```

## API Endpoints

### Health & Info
- `GET /` - Root endpoint with API information
- `GET /health` - Health check

### Cards (Coming Soon)
- `GET /api/cards` - List cards with filtering and pagination
- `GET /api/cards/{id}` - Get card details
- `GET /api/cards/{id}/image` - Get card image

### Sets (Coming Soon)
- `GET /api/sets` - List available card sets

### Teams (Coming Soon)
- `GET /api/teams` - List MLB teams

## Development

### Code Style

This project uses:
- **Black** for code formatting
- **isort** for import sorting
- **mypy** for type checking
- **flake8** for linting

```bash
# Format code
black src tests

# Sort imports
isort src tests

# Type check
mypy src

# Lint
flake8 src tests
```

### Adding New Features

1. Create database models in `src/mlb_showdown/database/models.py`
2. Create Pydantic schemas in appropriate module
3. Implement repository pattern in `src/mlb_showdown/database/repositories.py`
4. Add API routes in `src/mlb_showdown/api/routes/`
5. Write tests in `tests/`
6. Update documentation

## Architecture Decisions

- **Monorepo Structure**: Backend and frontend in same repository
- **Repository Pattern**: Database access abstracted through repositories
- **Pydantic Models**: Type-safe request/response models
- **Dependency Injection**: FastAPI's dependency system for database sessions
- **Async Support**: Ready for async operations where beneficial
- **Image Caching**: Generated card images cached for performance

## Contributing

1. Create a feature branch
2. Make your changes
3. Add tests
4. Ensure all tests pass
5. Submit a pull request

## License

MIT License - see LICENSE file for details

