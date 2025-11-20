# WebSocket Diagnostic Guide

## 🔍 Step-by-Step Diagnosis

### Step 1: Restart Backend

**IMPORTANT**: You must restart the backend after my fixes:

```bash
cd backend
# Press Ctrl+C to stop current backend
python -m mlb_showdown.api.main
```

**Look for these lines on startup:**
```
INFO: WebSocket manager initialized
INFO: Application startup complete.
INFO: Uvicorn running on http://0.0.0.0:8000
```

✅ If you see "WebSocket manager initialized" - backend is ready!  
❌ If you don't see it - there's a startup problem

### Step 2: Check WebSocket Manager Status

Open a new terminal and run:

```bash
curl http://localhost:8000/api/ws-status
```

**Expected response:**
```json
{
  "initialized": true,
  "active_connections": 0,
  "active_games": 0,
  "games": []
}
```

✅ If `initialized: true` - WebSocket manager is ready!  
❌ If `initialized: false` - Backend startup failed

### Step 3: Hard Refresh Browser

```
Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows/Linux)
```

This ensures you're running the updated frontend code.

### Step 4: Navigate to Game and Watch Backend Logs

When you go to `/games/{game_id}`, you should see these in the **backend console**:

```
INFO: WebSocket connection attempt for game game_... from user 1
INFO: Attempting to connect WebSocket for game game_...
INFO: WebSocket successfully connected for game game_...
```

### Step 5: Interpret the Results

#### ✅ SUCCESS: WebSocket is Working

**Backend logs show:**
- "WebSocket successfully connected"

**Browser shows:**
- Eventually: "WebSocket connected to game..."
- UI shows: "Connected" badge
- Buttons are enabled

**What to do:** Ignore the initial errors - they're from React StrictMode. Your WebSocket is working! Test the game by clicking "Roll Pitch".

#### ⚠️ PARTIAL: Reconnection Works

**Backend logs show:**
- First connection attempt
- Then another connection that succeeds

**Browser shows:**
- Initial error
- "Reconnecting (attempt 1)..."
- "WebSocket connected"

**What to do:** This is React StrictMode behavior. The reconnection is working. You can play normally!

#### ❌ FAILURE: WebSocket Not Working

**Backend logs show:**
- "WebSocket manager not initialized"
- OR no connection logs at all

**Browser shows:**
- Multiple reconnection attempts
- Never shows "WebSocket connected"
- "Disconnected" badge in UI

**What to do:** Backend issue - see troubleshooting below.

## 🐛 Troubleshooting

### Issue: "WebSocket manager not initialized"

**Backend logs:**
```
ERROR: WebSocket manager not initialized
```

**Solution:**
Check if the startup event ran. Look for:
```
INFO: WebSocket manager initialized
```

If missing, there might be a database connection error during startup. Check your `DATABASE_URL` in `.env`.

### Issue: React StrictMode Double Mounting

**Symptoms:**
- First connection fails
- Reconnection succeeds
- You see "WebSocket connected" eventually
- Game works fine after connection

**This is NORMAL in development!** React StrictMode causes components to mount twice to help detect bugs. This is not a problem.

**Options:**
1. **Ignore it** (recommended) - The reconnection works, game is functional
2. **Disable StrictMode** (not recommended) - Loses development benefits
3. **Build for production** - `npm run build && npm start` - No StrictMode

### Issue: Game Not in Database

**Backend logs:**
```
ERROR: Game not found: game_...
```

**Solution:**
The game needs to exist in the database before WebSocket can connect. Make sure you:
1. Created the game via API (`POST /api/games/`)
2. The game ID in the URL matches the created game

### Issue: Database Migration Not Applied

**Backend logs:**
```
ERROR: relation "games" does not exist
```

**Solution:**
```bash
cd backend
alembic upgrade head
```

## ✅ Quick Verification

Run these commands to verify everything:

```bash
# Check backend health
curl http://localhost:8000/health

# Expected: {"status": "healthy", "websocket_manager_initialized": true, ...}

# Check WebSocket status
curl http://localhost:8000/api/ws-status

# Expected: {"initialized": true, ...}

# Check if games exist
curl http://localhost:8000/api/games \
  -H "Authorization: Bearer YOUR_TOKEN"

# Expected: List of games
```

## 📊 What to Report

If it's still not working after trying these steps, please share:

1. **Backend console output** (especially startup and connection attempt logs)
2. **Browser console output** (especially the final messages)
3. **Backend `/health` endpoint response**
4. **Backend `/api/ws-status` endpoint response**
5. **Does the game eventually connect?** (do you see "WebSocket connected"?)
6. **Can you click buttons and play?** (if yes, then it's working!)

## 🎯 The Bottom Line

**If you see "WebSocket connected" in the console AND the game is playable**, then your WebSocket **IS working**! The initial errors are just React development mode behavior and can be safely ignored.

The real test is: **Can you play the game?** If yes, you're good to go! 🎉

