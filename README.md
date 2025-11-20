# MLB Showdown V2

A modern web application for browsing, building teams, and playing with MLB Showdown digital cards.

![Status](https://img.shields.io/badge/status-mvp-green)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen)
![Coverage](https://img.shields.io/badge/coverage-60%25+-blue)
![Backend](https://img.shields.io/badge/backend-FastAPI-009688)
![Frontend](https://img.shields.io/badge/frontend-Next.js-black)
![Database](https://img.shields.io/badge/database-PostgreSQL-336791)

## Overview

MLB Showdown V2 brings the classic baseball card game to the web with:

- **Card Browsing**: Search and filter through player cards from all MLB Showdown sets
- **Authentic Statistics**: Cards generated from real MLB data with accurate game mechanics
- **Modern UI**: Beautiful, responsive interface built with Next.js and Shadcn UI
- **Type-Safe**: End-to-end type safety with TypeScript and Pydantic

## Quick Start

```bash
# Backend
cd backend
uv sync
createdb mlb_showdown
alembic upgrade head
uv run scripts/seed_database.py
uv run uvicorn mlb_showdown.api.main:app --reload --host 0.0.0.0 --port 8000

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Visit:
- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/api/docs

**📖 Detailed setup instructions**: See [GETTING_STARTED.md](GETTING_STARTED.md)

## Features

### ✅ Implemented (MVP)

- **Card Browsing**
  - Search by player name
  - Filter by set, season, team, player type
  - Filter by points and command ranges
  - Paginated results
  - Card detail pages with full statistics

- **Backend API**
  - RESTful API with FastAPI
  - PostgreSQL database with SQLAlchemy
  - Card calculation engine
  - Comprehensive filtering and search
  - Auto-generated API documentation

- **Frontend**
  - Next.js 15 with App Router
  - Tailwind CSS styling
  - Shadcn UI components
  - Type-safe API client
  - Responsive design

### 🚧 Coming Soon

- **Card Image Generation**: Render beautiful card images
- **Team Building**: Draft players, manage rosters, set lineups
- **Live Gameplay**: Real-time multiplayer with WebSockets
- **User Authentication**: Save teams and collections
- **Advanced Features**: Tournaments, analytics, mobile gameplay

## Architecture

```
┌─────────────────┐         ┌──────────────────┐
│   Next.js       │────────▶│    FastAPI       │
│   Frontend      │  REST   │    Backend       │
│   (TypeScript)  │◀────────│    (Python)      │
└─────────────────┘         └──────────────────┘
                                     │
                                     ▼
                            ┌──────────────────┐
                            │   PostgreSQL     │
                            │   Database       │
                            └──────────────────┘
```

### Tech Stack

**Backend**
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: ORM and database toolkit
- **Alembic**: Database migrations
- **Pydantic**: Data validation and settings
- **PostgreSQL**: Relational database

**Frontend**
- **Next.js 15**: React framework with App Router
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS**: Utility-first styling
- **Shadcn UI**: High-quality React components
- **Lucide Icons**: Beautiful icon library

## Project Structure

```
mlb-showdown-v2/
├── backend/                 # Python FastAPI backend
│   ├── src/mlb_showdown/   # Main package
│   │   ├── api/            # API routes
│   │   ├── auth/           # Authentication
│   │   ├── cards/          # Card calculation logic
│   │   ├── core/           # Config and utilities
│   │   ├── database/       # Models and repositories
│   │   └── game/           # Game engine
│   ├── alembic/            # Database migrations
│   ├── scripts/            # Utility scripts
│   ├── static/             # Static assets (templates, logos)
│   └── tests/              # Backend tests
│
├── frontend/               # Next.js frontend
│   ├── app/               # Pages and layouts
│   │   ├── auth/          # Authentication pages
│   │   ├── cards/         # Card browsing
│   │   ├── teams/         # Team management
│   │   └── games/         # Live gameplay
│   ├── components/        # React components
│   │   ├── ui/            # Shadcn UI components
│   │   ├── cards/         # Card components
│   │   ├── teams/         # Team components
│   │   └── game/          # Game components
│   ├── lib/               # Utilities and API client
│   ├── test/              # Test utilities
│   └── public/            # Static assets
│
└── docs/                  # Documentation
    ├── features/          # Feature documentation
    ├── guides/            # Architecture & how-to guides
    ├── backlog/           # Future work
    ├── changelog.md       # Version history
    └── README.md          # Documentation index
```

## Development

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 14+

### Running Tests

```bash
# Backend tests
cd backend
pytest                          # Run all tests
pytest --cov=src               # Run with coverage
pytest -m unit                 # Run only unit tests
pytest tests/game/             # Run specific test directory

# Frontend tests
cd frontend
npm test                       # Run all tests
npm run test:watch            # Run in watch mode
npm run test:coverage         # Run with coverage
npm test -- DiceRoller        # Run specific test
```

**Coverage Requirements:**
- Critical paths (game logic, auth, card calculator): **80%+**
- Overall project coverage: **60%+**

See detailed testing guides:
- [Backend Testing Guide](backend/tests/README.md)
- [Frontend Testing Guide](frontend/test/README.md)

### Code Quality

```bash
# Backend
black src tests              # Format code
isort src tests             # Sort imports
mypy src                    # Type check

# Frontend
npm run lint                # ESLint
```

## Documentation

### Quick Start
- **[Getting Started Guide](docs/guides/getting-started.md)** - Complete setup instructions
- **[Quick Start Gameplay](docs/guides/quick-start-gameplay.md)** - Play your first game in 60 seconds

### Architecture & Guides
- **[Backend Architecture](docs/guides/backend-architecture.md)** - Backend structure, patterns, and best practices
- **[Frontend Architecture](docs/guides/frontend-architecture.md)** - Frontend components and patterns
- **[Game Engine](docs/guides/game-engine.md)** - Game mechanics and rules
- **[API Reference](docs/guides/api-reference.md)** - Complete API documentation
- **[Testing Guide](docs/guides/testing.md)** - Testing infrastructure and practices

### Project Status
- **[Project Status](docs/project-status.md)** - Current implementation status
- **[Project Summary](docs/project-summary.md)** - High-level project overview
- **[Changelog](docs/changelog.md)** - Version history and changes
- **[MVP Complete](docs/mvp-complete.md)** - MVP achievements

### Features
All feature documentation is organized in `docs/features/`:
- `docs/features/live-gameplay/` - Live gameplay implementation
- `docs/features/team-building/` - Team building system
- `docs/features/card-image-generation/` - Card image rendering
- `docs/features/advanced-gameplay/` - Advanced gameplay features
- `docs/features/testing-infrastructure/` - Testing setup
- `docs/features/websocket-improvements/` - WebSocket fixes
- `docs/features/ui-fixes/` - UI improvements

### Interactive Docs
- **[API Docs (Swagger)](http://localhost:8000/api/docs)** - Interactive API documentation (when backend is running)
- **[API Docs (ReDoc)](http://localhost:8000/api/redoc)** - Alternative API documentation

## API Endpoints

### Cards
- `GET /api/cards` - List cards with filtering
- `GET /api/cards/{id}` - Get card details
- `GET /api/cards/{id}/image` - Get card image (coming soon)

### Sets
- `GET /api/sets` - List MLB Showdown card sets
- `GET /api/sets/{id}` - Get set details

### Teams
- `GET /api/teams` - List MLB teams
- `GET /api/teams/{id}` - Get team details

See full API documentation at http://localhost:8000/api/docs when running.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Roadmap

- [ ] Card image generation with Pillow
- [ ] Team building interface
- [ ] Live game play with WebSockets
- [ ] User authentication and profiles
- [ ] Card collections and favorites
- [ ] Tournament system
- [ ] Mobile app

## License

MIT License - see LICENSE file for details

## Acknowledgments

- Based on the original MLB Showdown card game by Wizards of the Coast
- Built on existing projects:
  - [mlb-showdown-game](https://github.com/mgula57/mlb-showdown-game) - Game engine
  - [mlb-showdown-card-bot](https://github.com/mgula57/mlb_showdown_card_bot) - Card generation

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check existing documentation
- Review API docs at `/api/docs`

---

**Status**: MVP Complete (Card Browsing) ✅  
**Version**: 0.1.0  
**Last Updated**: October 12, 2024

