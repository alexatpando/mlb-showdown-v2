# CORS Error Fix & Complete Restart Guide

## 🔧 What Was Fixed

### Issue: CORS Error + UI Not Updating

**Root Causes:**
1. **Circular Import Risk**: games.py trying to import from main.py which imports games.py
2. **Multiple GameService Instances**: Each REST endpoint creating new instances
3. **Isolated Event Buses**: Events not reaching WebSocket clients

### Solution Applied:
✅ **Global GameService** set during startup  
✅ **Dependency injection** via module-level function  
✅ **No circular imports** - uses global variable pattern  
✅ **Shared event bus** - all events go to same bus  
✅ **State broadcasting** - UI updates after every action  

## 🚀 Complete Restart Procedure

### Step 1: Stop Everything

```bash
# Stop backend (Ctrl+C in backend terminal)
# Stop frontend (Ctrl+C in frontend terminal)
```

### Step 2: Restart Backend

```bash
cd backend
python -m mlb_showdown.api.main
```

**CRITICAL: Look for these 3 lines in the output:**

```
INFO: WebSocket manager initialized
INFO: Global game service initialized
INFO: Application startup complete.
```

✅ If you see all 3 - backend started successfully!  
❌ If you see errors - check them and report back

### Step 3: Verify Backend is Running

Open a new terminal:

```bash
# Test basic health check
curl http://localhost:8000/health

# Should return:
# {
#   "status": "healthy",
#   "websocket_manager_initialized": true,
#   ...
# }

# Test WebSocket manager
curl http://localhost:8000/api/ws-status

# Should return:
# {
#   "initialized": true,
#   "active_connections": 0,
#   ...
# }
```

✅ If both return successfully - backend is ready!

### Step 4: Restart Frontend

```bash
cd frontend
npm run dev
```

Wait for:
```
✓ Ready on http://localhost:3000
```

### Step 5: Hard Refresh Browser

```
Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows/Linux)
```

This clears any cached code.

### Step 6: Test CORS

Open browser console and try:

```javascript
fetch('http://localhost:8000/health')
  .then(r => r.json())
  .then(console.log)
```

✅ Should return the health check object  
❌ If CORS error - backend isn't running or crashed

### Step 7: Test Game Creation

1. Go to `http://localhost:3000/games/new`
2. Select two teams
3. Click "Create Game"

**Console should show:**
- ✅ No CORS errors
- ✅ No 401 errors
- ✅ Redirect to game page

### Step 8: Test Game Board

1. You should see "Game Setup" page
2. Click "Start Game"

**Console should show:**
```
WebSocket connected to game game_...
Received initial game state: setup
Received game state update: in_progress
```

**UI should show:**
- ✅ "Connected" badge
- ✅ "Roll Pitch" button
- ✅ Scoreboard with Inning 1
- ✅ Baseball diamond

### Step 9: Play!

1. Click "Roll Pitch" → See console log with roll value
2. Click "Roll Swing" → See result
3. Click "Continue" → Next batter
4. Repeat and enjoy! 🎉

## 🐛 Troubleshooting

### Backend Won't Start

**Symptoms:**
```
ImportError: ...
ModuleNotFoundError: ...
```

**Solutions:**
1. Check all imports are correct
2. Make sure you're in the right directory
3. Activate virtual environment if using one

### Backend Starts But CORS Still Fails

**Check backend logs for errors:**
```bash
# Look for lines like:
ERROR: ...
Exception: ...
```

If you see errors during startup, the app might have partially started but failed to initialize properly.

**Try this:**
```bash
# Kill any process on port 8000
lsof -i :8000
kill -9 <PID>

# Restart backend
python -m mlb_showdown.api.main
```

### "Game service not initialized" Error

**Symptoms:**
```
503 Service Unavailable
Game service not initialized
```

**Solution:**
- Backend startup failed
- Check backend console for errors
- Look for "Global game service initialized" message
- If missing, there's a startup error

### Still Getting CORS Errors

**Check:**
1. Is backend actually running? `curl http://localhost:8000/health`
2. Is it on the right port? Look for "Uvicorn running on http://0.0.0.0:8000"
3. Any firewall blocking localhost?
4. Try different browser (Chrome vs Firefox)

## ✅ Success Checklist

After restart, verify:

- [ ] Backend console shows "WebSocket manager initialized"
- [ ] Backend console shows "Global game service initialized"  
- [ ] Backend console shows "Application startup complete"
- [ ] `curl http://localhost:8000/health` works
- [ ] `curl http://localhost:8000/api/ws-status` returns initialized: true
- [ ] Frontend loads without CORS errors
- [ ] Can create game without errors
- [ ] WebSocket connects successfully
- [ ] UI updates when clicking "Start Game"
- [ ] Can play game (pitch, swing, continue)

## 🎯 Quick Verification

Run all these commands in sequence:

```bash
# 1. Health check
curl http://localhost:8000/health

# 2. WebSocket status
curl http://localhost:8000/api/ws-status

# 3. List games (with your auth token)
curl http://localhost:8000/api/games \
  -H "Authorization: Bearer YOUR_TOKEN"
```

All three should return JSON without CORS errors.

## 📝 Backend Startup Logs Should Show

```
INFO:     Started server process [PID]
INFO:     Waiting for application startup.
INFO:     WebSocket manager initialized
INFO:     Global game service initialized
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

If you see different logs or errors, share them and I'll help debug!

---

**After completing these steps, your Live Gameplay should be fully functional!** 🎮⚾

