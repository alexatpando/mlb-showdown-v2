# Getting Started with MLB Showdown V2

This guide will walk you through setting up and running the MLB Showdown application on your local machine.

## Prerequisites

Before you begin, ensure you have the following installed:

### Backend Requirements
- **Python 3.11+**: [Download Python](https://www.python.org/downloads/)
- **PostgreSQL 14+**: [Download PostgreSQL](https://www.postgresql.org/download/)
- **pip** or **uv** (recommended): Python package manager

### Frontend Requirements
- **Node.js 18+**: [Download Node.js](https://nodejs.org/)
- **npm** (comes with Node.js)

## Quick Start

### 1. Clone the Repository

```bash
cd /Users/noboa/Projects
# If not already cloned
git clone <your-repo-url> mlb-showdown-v2
cd mlb-showdown-v2
```

### 2. Backend Setup

#### Install Dependencies

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

#### Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings (optional - defaults work fine)
# DATABASE_URL=postgresql://postgres:postgres@localhost:5432/mlb_showdown
```

#### Setup Database

```bash
# Create PostgreSQL database
createdb mlb_showdown

# Or if you need to specify connection details:
# createdb -h localhost -U postgres mlb_showdown

# Run migrations to create tables
alembic upgrade head
```

#### Seed Sample Data

```bash
# Populate database with sample cards
python scripts/seed_database.py
```

You should see output like:
```
====================================================
MLB Showdown Database Seeding
====================================================
Seeding card sets...
  Added set: 2000
  Added set: 2001
  ...
✓ Database seeded successfully!
====================================================

Database Summary:
  - Card Sets: 6
  - Teams: 10
  - Players: 5
  - Cards: 5
```

#### Start Backend Server

```bash
# Start the FastAPI server
python -m mlb_showdown.api.main

# Or using uvicorn directly:
uvicorn mlb_showdown.api.main:app --reload
```

The backend API will be available at:
- **API Base**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/api/docs
- **Alternative Docs**: http://localhost:8000/api/redoc

### 3. Frontend Setup

Open a new terminal window/tab:

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.local.example .env.local

# Edit .env.local if needed (defaults are fine)
# NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

#### Start Frontend Server

```bash
npm run dev
```

The frontend will be available at:
- **Application**: http://localhost:3000

## Verify Everything is Working

### Test the API

1. Open http://localhost:8000/api/docs
2. Try the `/api/cards/` endpoint
3. Click "Try it out" and "Execute"
4. You should see a list of sample cards

### Test the Frontend

1. Open http://localhost:3000
2. Click "Browse Cards"
3. You should see the card gallery with sample cards
4. Try filtering by set, player type, or searching by name
5. Click on a card to view details

## Common Issues & Troubleshooting

### Database Connection Error

**Problem**: `sqlalchemy.exc.OperationalError: could not connect to server`

**Solution**:
1. Ensure PostgreSQL is running: `pg_ctl status`
2. Check connection details in `.env`
3. Verify database exists: `psql -l | grep mlb_showdown`

### Port Already in Use

**Problem**: `Address already in use` when starting servers

**Solution**:
- **Backend**: Change port in main.py or use: `uvicorn mlb_showdown.api.main:app --port 8001`
- **Frontend**: Next.js will auto-assign a different port (usually 3001)

### Module Not Found Errors

**Problem**: `ModuleNotFoundError: No module named 'mlb_showdown'`

**Solution**:
1. Ensure you're in the virtual environment: `source venv/bin/activate`
2. Install package in editable mode: `pip install -e .`
3. Check you're in the backend directory

### CORS Errors in Frontend

**Problem**: API requests blocked by CORS policy

**Solution**:
1. Ensure frontend URL is in `CORS_ORIGINS` in backend `.env`
2. Default includes `http://localhost:3000` - should work out of the box
3. Restart backend after changing `.env`

## Development Workflow

### Making Backend Changes

1. Edit code in `backend/src/mlb_showdown/`
2. Server auto-reloads with `--reload` flag
3. Test endpoints at http://localhost:8000/api/docs
4. Run tests: `pytest`

### Making Frontend Changes

1. Edit code in `frontend/app/` or `frontend/components/`
2. Next.js auto-reloads on save
3. Check browser console for errors
4. Run type check: `npm run type-check`

### Database Migrations

After changing models in `backend/src/mlb_showdown/database/models.py`:

```bash
cd backend

# Create new migration
alembic revision --autogenerate -m "Description of changes"

# Review migration in alembic/versions/
# Apply migration
alembic upgrade head

# Rollback if needed
alembic downgrade -1
```

## Project Structure

```
mlb-showdown-v2/
├── backend/
│   ├── src/mlb_showdown/      # Main Python package
│   │   ├── api/               # FastAPI routes
│   │   ├── cards/             # Card calculation logic
│   │   ├── core/              # Config and utilities
│   │   ├── database/          # Models and repositories
│   │   └── game/              # Game engine (future)
│   ├── alembic/               # Database migrations
│   ├── scripts/               # Utility scripts
│   ├── tests/                 # Backend tests
│   └── pyproject.toml         # Dependencies
│
├── frontend/
│   ├── app/                   # Next.js pages
│   │   ├── cards/            # Card browsing pages
│   │   └── page.tsx          # Home page
│   ├── components/            # React components
│   │   ├── cards/            # Card-specific components
│   │   └── ui/               # Shadcn UI components
│   ├── lib/                   # Utilities
│   │   └── api.ts            # API client
│   └── package.json           # Dependencies
│
└── docs/                      # Additional documentation
```

## Next Steps

### Explore the API

Visit http://localhost:8000/api/docs to:
- Browse all available endpoints
- Test API calls interactively
- View request/response schemas

### Browse Cards

Visit http://localhost:3000/cards to:
- Search for players
- Filter by set, team, type, points
- View detailed card information
- Compare player statistics

### Add More Cards

Edit `backend/scripts/seed_database.py` to add more sample players with their stats.

### Build Features

Check out the project plan and implementation status:
- `IMPLEMENTATION_STATUS.md` - Current progress
- Future features documented in plan

## Getting Help

- **API Docs**: http://localhost:8000/api/docs
- **Backend README**: `backend/README.md`
- **Frontend README**: `frontend/README.md`
- **Implementation Status**: `IMPLEMENTATION_STATUS.md`

## What's Working

✅ Backend API with card browsing endpoints  
✅ Database with PostgreSQL and migrations  
✅ Card calculation from MLB statistics  
✅ Frontend with card gallery and filtering  
✅ Card detail pages with full information  
✅ Search and pagination  
✅ Sample data seeding

## Coming Soon

⏳ Card image generation  
⏳ Team building interface  
⏳ Live game play  
⏳ User authentication  
⏳ Card collections

Enjoy building with MLB Showdown V2! 🎉⚾

