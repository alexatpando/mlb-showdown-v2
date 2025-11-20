# WebSocket Connection Troubleshooting Guide

## Issue: WebSocket Connection Fails

If you see this error in your browser console:
```
WebSocket connection to 'ws://localhost:8000/ws/games/...' failed: 
WebSocket is closed before the connection is established.
```

## Fixes Applied

### 1. Removed Database Dependency from WebSocket Endpoint

**Problem**: The `Depends(get_db)` in the WebSocket endpoint was causing the connection to close immediately because FastAPI's dependency injection creates and closes the session before the WebSocket can properly connect.

**Solution**: Removed the `Depends(get_db)` parameter and use the persistent database session from the game service initialized at startup.

### 2. Fixed Startup Event

**Problem**: The startup event was creating a temporary database session and closing it immediately, which meant the GameService had no valid database connection.

**Solution**: Keep a persistent database session for the lifetime of the application:

```python
@app.on_event("startup")
async def startup_event():
    # Create persistent DB session (stays open)
    db = SessionLocal()
    game_service = GameService(db)
    ws_manager = GameWebSocketManager(game_service)
```

### 3. Added Game Initialization Check

**Problem**: Games created via API are in "setup" state and need to be started before they can be played.

**Solution**: Added a check in the game board page to display a "Start Game" button when the game is in setup state.

## How to Test the Fix

### Step 1: Restart the Backend

```bash
cd backend
# Make sure to stop any running backend (Ctrl+C)
python -m mlb_showdown.api.main
```

You should see this in the logs:
```
INFO:     WebSocket manager initialized
INFO:     Application startup complete.
```

### Step 2: Ensure You Have Teams

Make sure you have at least 2 teams with valid rosters:
- Go to http://localhost:3000/teams
- Each team needs at least 9 players
- Set batting orders and field positions

### Step 3: Create a Game

1. Go to http://localhost:3000/games/new
2. Select home and away teams
3. Choose game mode (Basic)
4. Click "Create Game"

### Step 4: Connect to the Game

You'll be redirected to the game board at `/games/{game_id}`

**Expected behavior:**
1. WebSocket connects successfully (no errors in console)
2. You see "Connected" badge in top right
3. Game shows "Start Game" button (if in setup state)
4. Click "Start Game" to begin
5. Game state updates to show pitch/swing buttons

## Debugging WebSocket Issues

### Check Backend Logs

Look for these messages:

**✅ Good:**
```
INFO:     WebSocket manager initialized
INFO:     WebSocket connected to game {game_id} for user {user_id}
```

**❌ Bad:**
```
ERROR:    WebSocket manager not initialized
ERROR:    WebSocket error: ...
```

### Check Browser Console

**✅ Good:**
```
WebSocket connected to game {game_id}
```

**❌ Bad:**
```
WebSocket error: ...
WebSocket is closed before the connection is established
```

### Check Network Tab

1. Open DevTools → Network tab
2. Filter by "WS" (WebSocket)
3. You should see a connection to `ws://localhost:8000/ws/games/{game_id}`
4. Status should be "101 Switching Protocols" (successful)
5. Messages tab should show data being sent/received

## Common Issues

### Issue 1: Backend Not Running

**Symptoms:** Connection refused, can't connect to ws://localhost:8000

**Solution:**
```bash
cd backend
python -m mlb_showdown.api.main
```

### Issue 2: Game Doesn't Exist

**Symptoms:** WebSocket connects but no game state received

**Solution:** Make sure you created the game via the API and it exists in the database:
```bash
# Check if game exists
curl http://localhost:8000/api/games
```

### Issue 3: Teams Not Set Up

**Symptoms:** Game won't start, error about invalid lineup

**Solution:**
- Teams need at least 9 players each
- Each player needs a batting order (1-9)
- Each player needs a field position (P, C, 1B, 2B, 3B, SS, LF, CF, RF)

### Issue 4: Database Not Migrated

**Symptoms:** Errors about missing tables (games, game_state_snapshots, etc.)

**Solution:**
```bash
cd backend
alembic upgrade head
```

### Issue 5: Port Already in Use

**Symptoms:** Backend won't start, port 8000 already in use

**Solution:**
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port
uvicorn mlb_showdown.api.main:app --port 8001
```

## Testing WebSocket with curl

You can test the REST API endpoints:

```bash
# Create a game
curl -X POST http://localhost:8000/api/games/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"home_team_id": 1, "away_team_id": 2, "game_mode": "basic"}'

# Start the game
curl -X POST http://localhost:8000/api/games/{game_id}/start \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get game state
curl http://localhost:8000/api/games/{game_id}/state \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Environment Variables

Make sure these are set in your `.env` files:

**Backend** (`backend/.env`):
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/mlb_showdown
SECRET_KEY=your-secret-key-here
```

**Frontend** (`frontend/.env.local`):
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

## Still Having Issues?

1. **Check Backend Logs**: Look for any errors or warnings
2. **Check Browser Console**: Look for JavaScript errors
3. **Check Network Tab**: Verify WebSocket connection attempt
4. **Verify Authentication**: Make sure you're logged in and have a valid token
5. **Check Database**: Verify migration ran successfully and tables exist

## Success Indicators

When everything is working correctly, you should see:

1. **Backend logs:**
   ```
   INFO: WebSocket manager initialized
   INFO: WebSocket connected to game game_abc123 for user 1
   ```

2. **Browser console:**
   ```
   WebSocket connected to game game_abc123
   ```

3. **Game board UI:**
   - "Connected" badge (green)
   - Current game state displayed
   - Action buttons enabled
   - Event log showing activity

## Next Steps After Connection Works

Once the WebSocket is connected and working:

1. Click "Start Game" if game is in setup
2. Click "Roll Pitch" when at bat
3. Click "Roll Swing" after pitch
4. Click "Continue" after result
5. Play through a complete inning!

---

**If you're still having issues after trying these fixes, please check the backend logs for specific error messages.**

