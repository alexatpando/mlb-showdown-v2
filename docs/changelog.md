# Changelog

All notable changes to the MLB Showdown V2 project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added - DynamoDB Record Editor

**Backend:**
- Added DynamoDB update functions: `get_item_by_keys()`, `put_item()`, `update_item()`, `delete_item()`
- Created edit handler (`backend/infra/sam/functions/handlers/edit.py`) for record management
- Added API endpoints: GET /record, PUT /records, POST /records
- Implemented key mutation handling (delete old + create new when PK/SK changes)
- Added DynamoDB permissions: PutItem, UpdateItem, DeleteItem
- Updated CORS configuration to allow PUT/POST methods

**Frontend:**
- Created main edit page at `/dynamodb-edit` with tabbed interface
- Implemented distinct UI experiences for PRODUCT, SET, and CARD editing
- Created entity-specific editors: ProductEditor, SetEditor, CardEditor
- Built shared components: EntitySelector, RecordForm, JsonEditor, KeyEditor
- Added API client methods: `getDynamoRecord()`, `updateDynamoRecord()`, `createDynamoRecord()`
- Implemented entity-specific forms with cascading dropdowns (year → brand → product → set → checklist → player)
- Added JSON editor with syntax highlighting and validation
- Implemented key change detection with visual warnings
- Protected page with authentication requirement (withAuth HOC)

**Features:**
- Edit all DynamoDB record fields including PK/SK
- Handle key mutations by deleting old record and creating new one
- Validate EntityType (PRODUCT, SET, CARD)
- Display current vs. edited values for key fields
- Error handling with clear validation messages
- Loading states and success notifications

**Technical Details:**
- Backend files: 4 modified, 1 created
- Frontend files: 1 page created, 7 components created
- API client: 3 new methods added
- Documentation: Feature planning document created

### Added - Complete MLB Team Coverage

**Database:**
- All 30 current MLB teams added to seed_teams()
- Official team colors (primary and secondary hex codes)
- Complete team organization by league and division
- Logo URLs added for all teams
- Increased team count from 10 to 30

**Team Logos:**
- Automated logo fetching from Baseball Reference CDN
- Created fetch_team_logos.py script for automatic downloads
- All 30 MLB team logos downloaded successfully
- Handles alternate abbreviations (TB→TBR, KC→KCR, WAS→WSN, SD→SDP)
- Logo refresh capability for future updates

**Data Quality:**
- Fixed team abbreviation mismatches in player_data.py
- FLA → MIA (Florida/Miami Marlins) - 4 players updated
- LA → LAD (Los Angeles Dodgers) - 4 players updated  
- MON → WAS (Montreal Expos/Washington Nationals) - 1 player updated
- Zero team warnings during seeding

**Benefits:**
- All 80+ players now seed successfully
- Complete MLB franchise representation with official logos
- Ready for future player additions from any team
- Improved data accuracy and consistency
- Automated logo management system

### Technical Details
- Files modified: 2 (seed_database.py, player_data.py)
- Files created: 1 script (fetch_team_logos.py), 30 logo images, 1 README
- Players updated: 9 players with corrected team abbreviations
- Teams added: 20 new teams
- Total MLB teams: 30/30
- Logos: 30/30 automatically fetched

### Planned
- Hot-seat local multiplayer mode
- Spectator mode for live games
- Tournament system
- Mobile app (React Native)
- Strategy cards (Expert mode)

---

## [0.5.0] - 2025-10-13

### Added - Advanced Gameplay Features

**Player Management:**
- PlayerManager for centralized player operations
- Position eligibility checking with OF/IF wildcards
- Lineup and fielding validation
- Infield/outfield fielding totals calculation
- Team roster organization

**Special Abilities System:**
- All 11 special abilities implemented (K, G, HR, V, SB, 20, CY, RP, S, R, RY)
- Per-game and per-inning usage tracking
- Validation and activation logic
- Usage limit enforcement

**Substitution System:**
- Pitching changes with MLB Showdown rules
- Pinch hitters and pinch runners
- Defensive replacements
- Player removal tracking
- Run charging to pitchers

**Advanced Result Processing:**
- Extra base attempt mechanics with bonuses
- Tag-up logic on fly balls
- Double play execution
- Ground ball runner advancement
- Speed rating effects

**Pitcher Fatigue:**
- IP tracking with fractional innings (5.1, 5.2, etc.)
- Automatic fatigue penalty calculation
- Expert mode run-based IP reduction
- Run charging to responsible pitchers

**Testing:**
- 79 comprehensive tests for advanced features
- Test files: test_player_manager, test_special_abilities, test_substitutions, test_advanced_results

### Technical Details
- Files: 5 new service files (~1,500 lines)
- Tests: 79 tests across 4 test files
- Coverage: 80%+ for all new features

---

## [0.4.0] - 2025-10-13

### Added - Live Gameplay System

**Backend Game Engine:**
- Complete game state management with 8-state machine
- Dice roller with all specialized roll types
- Result processor for all 10 chart results
- Pitch/swing mechanics with advantage determination
- Inning management (9 innings + extra innings)
- Score tracking and base running
- Batting order rotation
- Event system with pub/sub pattern
- Action system for turn-based gameplay
- Game service orchestration layer

**Database:**
- Game model for game sessions
- GameStateSnapshot for save/resume
- GameEvent for event logging
- GameAction for action tracking
- Migration: 20241013_003_game_system.py

**REST API:**
- 8 new game endpoints
- POST /api/games - Create game
- GET /api/games - List games
- GET /api/games/{id} - Get game details
- GET /api/games/{id}/state - Get state
- POST /api/games/{id}/start - Start game
- POST /api/games/{id}/actions - Execute action
- GET /api/games/{id}/events - Get events
- DELETE /api/games/{id} - Delete game

**WebSocket Support:**
- Real-time game updates via WebSocket
- GameWebSocketManager for connection management
- Event broadcasting to all game participants
- Auto-reconnection support
- Heartbeat ping/pong

**Frontend:**
- Games list and creation pages
- Live game board with real-time updates
- Scoreboard with inning-by-inning display
- Baseball diamond visualization
- Event log with filtering
- Pitcher status display
- Batting lineup display
- Dice roller with animation
- WebSocket client (GameSocketClient)
- useGameSocket React hook

**Testing:**
- test_dice_roller.py (38 tests)
- test_game_state.py (21 tests)
- Backend critical path: 80%+ coverage

### Changed
- Global game service for shared event bus
- WebSocket integration with service layer
- State broadcasting after every action

### Fixed
- CORS errors with proper backend restart
- UI not updating (global service fix)
- WebSocket connection issues
- Frontend rerendering problems

### Technical Details
- Backend: ~4,000 lines across 14 files
- Frontend: ~1,500 lines across 13 files
- Total: ~5,500 lines of production code
- Database: 4 new tables
- API: 8 REST + 1 WebSocket endpoint

---

## [0.3.0] - 2025-10-13

### Added - Testing Infrastructure

**Backend Testing:**
- pytest configuration with in-memory SQLite
- Test fixtures and factories (conftest.py, factories.py)
- UserFactory, PlayerCardFactory, ShowdownTeamFactory, GameFactory
- 101 backend tests across critical paths
- Coverage configuration (.coveragerc)
- Test markers (unit, integration, slow)

**Frontend Testing:**
- Vitest configuration
- React Testing Library setup
- Custom render utilities with providers
- API mocks and test data factories
- MockWebSocket for real-time features
- 23 frontend tests

**CI/CD:**
- GitHub Actions workflow (.github/workflows/test.yml)
- Automated testing on every PR
- Backend and frontend coverage checks
- Linting (black, isort, flake8, ESLint)
- Code coverage thresholds (80% critical, 60% overall)
- Codecov integration

**Documentation:**
- Comprehensive TESTING.md guide
- Backend tests README
- Frontend test README
- Coverage requirements documented
- Best practices and examples

### Technical Details
- Total tests: 124 (101 backend, 23 frontend)
- Critical path coverage: 80%+
- Overall coverage target: 60%+

---

## [0.2.0] - 2025-10-13

### Added - Team Building System

**Backend:**
- User authentication with JWT
- Password hashing with bcrypt
- User model and repository
- ShowdownTeam model for user teams
- TeamPlayer model for rosters
- Team validation (25 players max, 5000 points max)
- Lineup management (batting order, positions, starters)
- Team export/import (JSON format)
- Migration: 20241013_002_team_building.py

**API Endpoints:**
- POST /api/auth/register - User registration
- POST /api/auth/login - User login
- GET /api/auth/me - Get current user
- GET /api/teams - List user teams
- POST /api/teams - Create team
- GET /api/teams/{id} - Get team with roster
- PUT /api/teams/{id} - Update team
- DELETE /api/teams/{id} - Delete team
- POST /api/teams/{id}/players - Add player
- DELETE /api/teams/{id}/players/{card_id} - Remove player
- PUT /api/teams/{id}/players/{card_id} - Update lineup
- GET /api/teams/{id}/validate - Validate team
- GET /api/teams/{id}/export - Export team
- POST /api/teams/import - Import team

**Frontend:**
- AuthProvider and useAuth hook
- Login and registration pages
- Protected routes
- Team list page
- Team builder page
- RosterDisplay component
- CardSelector modal
- LineupBuilder with drag-and-drop (@dnd-kit)
- ValidationPanel
- TeamExport and TeamImport components
- Navigation with auth awareness

### Changed
- API client with automatic JWT token injection
- 401 error handling with redirect to login

### Technical Details
- Backend: 14 files modified/created
- Frontend: 16 files created
- Total: 30 files
- Dependencies: python-jose, passlib[bcrypt], @dnd-kit

---

## [0.1.1] - 2025-10-13

### Added - Card Image Generation

**Backend:**
- CardRenderer class for image generation with Pillow
- Programmatic template generation for all 6 sets
- Set-specific color schemes (2000, 2001, 2004, 2005, Classic, Expanded)
- Complete chart visualization
- Team logo system with auto-generation
- ImageCache for file-based caching
- Cache key format: card_{id}_{set_name}.png

**Data:**
- Expanded player dataset (70+ players)
- 200+ cards across all 6 sets
- Multiple seasons (1997-2023)
- All MLB teams represented
- Point ranges from 50 to 500+

**API:**
- GET /api/cards/{id}/image endpoint implemented
- Automatic cache checking and generation
- PNG response with proper content type

**Frontend:**
- CardGrid displays card images
- Card detail page shows full-size images
- Loading states with skeletons
- Error fallback to stats display

### Changed
- Updated seed script to generate 200+ cards
- Card images now shown in gallery and detail views

### Technical Details
- CardRenderer: 500+ lines
- Expanded player_data.py: 1,000+ lines
- Image cache directory: backend/cache/card_images/
- Static assets: backend/static/card_templates/, backend/static/team_logos/

---

## [0.1.0] - 2024-10-12 (MVP Complete)

### Added - Initial Release

**Backend:**
- FastAPI application with CORS
- PostgreSQL database with SQLAlchemy ORM
- Alembic database migrations
- Card calculation engine
- Repository pattern for data access
- Initial database schema (Migration: 20241012_001_initial_schema.py)
- Models: CardSet, Team, UniversalPlayer, PlayerCard
- Card, set, and team API endpoints

**Frontend:**
- Next.js 15 with App Router
- TypeScript configuration
- Tailwind CSS styling
- Shadcn UI component library
- Card browsing page
- Card detail page
- Search and filter components
- Pagination
- Responsive design

**API Endpoints:**
- GET /api/cards - List cards
- GET /api/cards/{id} - Get card
- GET /api/sets - List sets
- GET /api/teams - List teams

**Components:**
- CardGrid - Display cards in grid
- CardFilters - Filter controls
- SearchBar - Debounced search
- Pagination - Page navigation

**Documentation:**
- README.md with quick start
- GETTING_STARTED.md detailed guide
- Backend and frontend READMEs
- API documentation (auto-generated)

### Technical Details
- Backend: ~2,500 lines
- Frontend: ~500 lines
- Database: 4 tables with relationships
- Sample data: 5 cards, 6 sets, 10 teams

---

## Release Notes

### Version 0.5.0 - Advanced Gameplay
Complete advanced gameplay features bring the game to full MLB Showdown rule parity with special abilities, substitutions, and advanced mechanics.

### Version 0.4.0 - Live Gameplay
Players can now create and play complete 9-inning MLB Showdown games in real-time with WebSocket-based multiplayer support.

### Version 0.3.0 - Testing Infrastructure
Comprehensive testing infrastructure ensures code quality with 124 tests and automated CI/CD integration.

### Version 0.2.0 - Team Building
Users can create accounts, build teams within budget constraints, manage lineups, and share teams via export/import.

### Version 0.1.1 - Card Images
Beautiful card images are automatically generated for all sets with caching for performance.

### Version 0.1.0 - MVP
Initial release with card browsing, filtering, search, and detail views in a modern web interface.

---

## Contributing

When adding a new feature:
1. Implement the feature
2. Write tests (80%+ coverage for critical paths)
3. Update relevant documentation
4. Add entry to this changelog in "Unreleased" section
5. Move to versioned section when releasing

## Format

Each version should include:
- **Added**: New features
- **Changed**: Changes to existing functionality
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security fixes
- **Technical Details**: Implementation statistics

---

**Current Version**: 0.5.0  
**Last Updated**: October 13, 2025

