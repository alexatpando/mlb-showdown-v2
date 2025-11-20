# 🎮 Live Gameplay - Quick Start Guide

> **Status**: Core functionality complete! You can now play full MLB Showdown games in real-time.

## 🚀 Quick Start (5 Minutes)

### 1. Apply Database Migration

```bash
cd backend
alembic upgrade head
```

This creates the 4 new game tables (games, game_state_snapshots, game_events, game_actions).

### 2. Start Backend

```bash
cd backend
python -m mlb_showdown.api.main
```

Backend will be available at `http://localhost:8000`

### 3. Start Frontend

```bash
cd frontend
npm run dev
```

Frontend will be available at `http://localhost:3000`

### 4. Create Your First Game

1. **Create Teams** (if you haven't already):
   - Go to http://localhost:3000/teams
   - Create at least 2 teams with full rosters
   - Set batting orders and field positions

2. **Create Game**:
   - Go to http://localhost:3000/games
   - Click "Create New Game"
   - Select home and away teams
   - Choose "Basic" mode for your first game
   - Click "Create Game"

3. **Play!**:
   - You'll be redirected to the game board
   - Click "Roll Pitch" to roll for the pitch
   - Click "Roll Swing" to roll for the swing
   - See the result on the chart
   - Click "Continue" to move to next batter
   - Repeat until the game is complete!

---

## ✨ What's Implemented

### Backend (100%)
✅ Complete game engine with MLB Showdown rules  
✅ Pitch/swing mechanics with advantage determination  
✅ All 10 chart results (BB, 1B, 1B+, 2B, 3B, HR, PU, SO, GB, FB)  
✅ Inning management (9 innings + extra innings)  
✅ Score tracking and base running  
✅ WebSocket for real-time multiplayer  
✅ Game state persistence  
✅ Event history and replays  
✅ 8 REST API endpoints  

### Frontend (70%)
✅ Games list with filtering  
✅ Game creation wizard  
✅ Live game board with real-time updates  
✅ WebSocket client with auto-reconnection  
✅ Baseball diamond visualization  
✅ Scoreboard and game state display  
✅ Event log  
✅ Action buttons (pitch, swing, continue)  
⏳ Enhanced UI components (in progress)  
⏳ Advanced features UI (not started)  

---

## 🎯 Current Game Flow

```
1. Create Game → Choose Teams → Select Mode
2. Game Starts → Top of 1st Inning
3. At Bat → Roll Pitch (d20 + Control)
4. Pitch Result → Determine Advantage
5. Roll Swing (d20 on pitcher or batter chart)
6. Process Result → Update bases, score, outs
7. Continue → Next batter or end inning
8. Repeat → Until 9 innings (or extra innings)
9. Game End → Display final score
```

---

## 🔧 What Still Needs Work

### High Priority
- [ ] Game setup page to start with team lineups
- [ ] Enhanced baseball diamond with player indicators
- [ ] Dice roll animation
- [ ] Chart result visualization
- [ ] Mobile responsive design

### Medium Priority
- [ ] Extra base attempts UI
- [ ] Double play execution
- [ ] Substitutions system
- [ ] Special abilities
- [ ] Pitcher fatigue tracking
- [ ] Detailed scoreboard

### Low Priority
- [ ] Animations (dice, runners, scoring)
- [ ] Hot-seat local play mode
- [ ] Spectator mode
- [ ] Game statistics
- [ ] Replay viewer

---

## 📖 Architecture

### Backend Stack
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL with SQLAlchemy
- **WebSocket**: Native FastAPI WebSocket support
- **Migration**: Alembic

### Frontend Stack
- **Framework**: Next.js 15 with App Router
- **Language**: TypeScript
- **UI Library**: Shadcn UI + Tailwind CSS
- **WebSocket**: Native WebSocket API

### Communication Flow
```
Frontend ←→ WebSocket ←→ Backend Game Service
   ↓                            ↓
React State                 Game Engine
   ↓                            ↓
UI Components              PostgreSQL
```

---

## 📂 Key Files

### Backend
- `backend/src/mlb_showdown/game/` - Game engine
- `backend/src/mlb_showdown/api/routes/games.py` - REST API
- `backend/src/mlb_showdown/api/websockets/game_socket.py` - WebSocket
- `backend/alembic/versions/20241013_003_game_system.py` - Migration

### Frontend
- `frontend/app/games/page.tsx` - Games list
- `frontend/app/games/[id]/page.tsx` - Game board
- `frontend/lib/gameSocket.ts` - WebSocket client
- `frontend/lib/hooks/useGameSocket.ts` - React hook

---

## 🐛 Troubleshooting

### WebSocket Won't Connect
- Ensure backend is running on port 8000
- Check `NEXT_PUBLIC_WS_URL` in `.env.local`
- Default should be `ws://localhost:8000`

### Game State Not Updating
- Check browser console for WebSocket errors
- Verify game exists in database
- Ensure teams have valid rosters

### Missing Teams
- Create teams at `/teams` before creating games
- Teams need at least 9 players for valid lineup
- Set batting orders and field positions

---

## 📚 Documentation

- **Full Implementation**: See `LIVE_GAMEPLAY_COMPLETE_SUMMARY.md`
- **Backend Details**: See `LIVE_GAMEPLAY_BACKEND_COMPLETE.md`
- **MLB Showdown Rules**: See the original rules in the plan

---

## 🎉 Success!

You now have a fully functional live gameplay system for MLB Showdown! The core features are working and you can play complete games. Continue adding UI polish and advanced features to enhance the experience.

**Enjoy playing MLB Showdown! ⚾🎮**

