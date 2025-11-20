# Test User Credentials

This document contains credentials for the test user account that is automatically created when running the database seeding script.

## Test User Account

**Username:** `testuser`  
**Email:** `test@example.com`  
**Password:** `password123`

## Test Teams

The test user has two fully validated teams for gameplay testing:

### Test Home Team
- **Name:** Test Home Team
- **Description:** Home team for testing gameplay
- **Composition:**
  - 9 starting position players with batting order (1-9) and defensive positions
  - 4 starting pitchers (marked as starters)
  - Additional relief pitchers and backup players
- **Budget:** Automatically stays under 5000 points limit
- **Roster:** Up to 25 players (budget-aware selection)
- **Status:** Fully validated and ready for gameplay

### Test Away Team
- **Name:** Test Away Team
- **Description:** Away team for testing gameplay
- **Composition:**
  - 9 starting position players with batting order (1-9) and defensive positions (different players than Home Team)
  - 4 starting pitchers (marked as starters)
  - Additional relief pitchers and backup players
- **Budget:** Automatically stays under 5000 points limit
- **Roster:** Up to 25 players (budget-aware selection)
- **Status:** Fully validated and ready for gameplay

**Note:** Teams are built with budget-aware selection. The script uses a mix of high, medium, and lower-value cards to ensure teams stay under the 5000 point limit while having as many players as possible (up to 25).

## How to Use

### 1. Seed the Database

If you haven't already, run the seed script to create the test user and teams:

```bash
cd backend
python scripts/seed_database.py
```

The script is idempotent - it's safe to run multiple times. It will skip creating the user and teams if they already exist.

### 2. Start the Backend Server

```bash
cd backend
python -m mlb_showdown.api.main
```

The API will be available at `http://localhost:8000`

### 3. Start the Frontend

```bash
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:3000`

### 4. Log In

1. Navigate to `http://localhost:3000/auth/login`
2. Enter the test credentials:
   - Username: `testuser`
   - Password: `password123`
3. Click "Login"

### 5. Create a New Game

1. Navigate to "Games" section
2. Click "New Game"
3. Select "Test Home Team" as the home team
4. Select "Test Away Team" as the away team
5. Choose game mode (basic, advanced, expert)
6. Start the game!

## Testing Gameplay

Both teams have:
- ✅ Exactly 9 players in batting order (1-9)
- ✅ Defensive positions assigned (C, 1B, 2B, 3B, SS, LF, CF, RF, DH)
- ✅ At least 4 starting pitchers for rotation
- ✅ Relief pitchers available for substitutions
- ✅ Bench players for substitutions
- ✅ Under 5000 point limit
- ✅ Under 25 player roster limit
- ✅ Valid for game creation

## API Testing

You can also test the API directly:

### 1. Get Access Token

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=testuser&password=password123"
```

### 2. List User's Teams

```bash
curl -X GET http://localhost:8000/api/teams/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 3. Create a Game

```bash
curl -X POST http://localhost:8000/api/games/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "home_team_id": HOME_TEAM_ID,
    "away_team_id": AWAY_TEAM_ID,
    "game_mode": "basic"
  }'
```

## Notes

- The test user and teams are created automatically when you run the seed script
- Teams use different sets of player cards to avoid conflicts
- All teams meet validation requirements for gameplay
- Team IDs will vary based on database state - check the seeding output or API response for actual IDs
- Both teams have complete lineups ready for immediate gameplay

## Security Note

**⚠️ IMPORTANT:** These are test credentials for local development only. Never use these credentials in a production environment. Always create secure, unique passwords for production users.

