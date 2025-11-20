# Game Engine Guide

## Overview

The MLB Showdown V2 game engine implements the complete rule set for the MLB Showdown card game, providing authentic gameplay mechanics with support for basic, advanced, and expert modes.

## Game Modes

### Basic Mode
- Simple pitch/swing mechanics
- Chart result processing
- Basic base running
- Recommended for beginners

### Advanced Mode
- Extra base attempts
- Double plays
- Tag-ups on fly balls
- Ground ball advancement
- Strategic baserunning

### Expert Mode
- All advanced features
- Special abilities
- Substitutions
- Pitcher fatigue
- Intentional walks
- Sacrifice bunts
- Out-of-position play
- Strategy cards (future)

## Game Flow

```
1. Game Setup
   ├── Select teams
   ├── Load lineups
   └── Choose game mode

2. Game Start
   ├── Initialize state
   ├── Set first batter
   └── Top of 1st inning

3. At-Bat Loop
   ├── Pitch Roll (d20 + Control)
   ├── Determine Advantage
   ├── Swing Roll (d20 on chart)
   ├── Process Result
   ├── Update bases/score/outs
   └── Next batter or end inning

4. Inning End
   ├── Check if 3 outs
   ├── Switch sides (top→bottom)
   ├── Reset outs and bases
   └── Next inning or game end

5. Game End
   ├── After 9+ innings
   ├── Check if tied (extra innings)
   ├── Walk-off conditions
   └── Final score
```

## Core Components

### 1. Dice Roller

**Location**: `backend/src/mlb_showdown/game/core/dice_roller.py`

**Purpose**: Handles all dice rolling mechanics

**Features:**
- Standard d20 rolls
- Fielding checks (vs 21)
- Speed checks (defense vs runner speed)
- Arm checks (catcher throwing)
- Double play attempts
- Extra base attempts
- Roll history tracking

**Usage:**
```python
roller = DiceRoller()

# Standard roll
result = roller.roll_d20()  # 1-20

# Fielding check
success, roll = roller.roll_fielding(fielding=7)
# Rolls d20 + 7 vs 21

# Speed check
safe, defense_roll = roller.roll_speed(
    runner_speed="A",  # 18
    defense_fielding=7
)
# Rolls d20 + 7 vs 18

# Extra base attempt
success, roll, description = roller.roll_extra_base(
    runner_speed="B",  # 15
    outfield_fielding=7,
    outs=2  # +5 bonus
)
```

### 2. Game State Manager

**Location**: `backend/src/mlb_showdown/game/core/game_state.py`

**Purpose**: Manages complete game state

**State Machine:**
```
SETUP → START_GAME → AT_BAT → PITCH → SWING → 
RESULT → CONTINUE_TURN → [INNING_END] → GAME_END
```

**State Properties:**
- Current inning (1-9+)
- Is top inning (true/false)
- Outs (0-3)
- Score (home/away)
- Bases (runner IDs)
- Current pitcher
- Current batter
- Batting order
- Action history
- Event log

**Key Methods:**
```python
# Initialize game
game_state = GameStateManager(
    home_team_id=1,
    away_team_id=2,
    game_mode=GameMode.BASIC
)

# Start game
game_state.start_game(home_lineup, away_lineup)

# Process pitch
game_state.process_pitch(pitcher_control=6)

# Process swing
game_state.process_swing(batter_on_base=7)

# Process result
game_state.process_result(chart_result=ResultType.SINGLE)

# Advance inning
game_state.end_inning()

# Check game end
if game_state.is_game_over():
    winner = game_state.get_winner()
```

### 3. Result Processor

**Location**: `backend/src/mlb_showdown/game/core/result_processor.py`

**Purpose**: Processes all chart results and advanced mechanics

**Chart Results:**
1. **Walk (BB)**: Batter walks to first
2. **Single (1B)**: Batter to first, runners advance 1-2 bases
3. **Single Plus (1B+)**: Batter to first, runners advance 2-3 bases
4. **Double (2B)**: Batter to second, runners advance 2-3 bases
5. **Triple (3B)**: Batter to third, all runners score
6. **Home Run (HR)**: Batter and all runners score
7. **Popup (PU)**: Out, runners don't advance
8. **Strikeout (SO)**: Out, runners don't advance
9. **Ground Ball (GB)**: Out, runners on 2nd/3rd advance
10. **Fly Ball (FB)**: Out, opportunity to tag up

**Advanced Mechanics:**

#### Extra Base Attempts
```python
# Runner on first tries for third on a single
success, roll, desc = processor.attempt_extra_base(
    runner_speed="A",      # 18 target
    from_base=1,
    to_base=3,
    outfield_fielding=7,   # d20 + 7
    outs=0,                # No bonus
    dice_roll=None         # Optional for testing
)

# Bonuses:
# +5 if going home (3rd → home)
# +5 if 2 outs
```

#### Tag-Up on Fly Ball
```python
# Runner on third tags up on fly ball
success, roll, desc = processor.attempt_tag_up(
    runner_speed="B",      # 15 target
    from_base=3,
    outfield_fielding=6,
    outs=1
)
```

#### Double Play Attempts
```python
# Runner on first with ground ball
success, roll, desc = processor.attempt_double_play(
    batter_speed="C",      # 12 target
    infield_fielding=8,    # d20 + 8
    dice_roll=None
)
# Runner on first is ALWAYS out
# Batter out if defense roll > speed
```

#### Ground Ball with Runners
```python
# Runners on 2nd and 3rd with GB
scores, advances = processor.process_ground_ball_with_runners(
    bases={2: player_id_1, 3: player_id_2},
    outs=2
)
# Runner on 2nd → 3rd
# Runner on 3rd → home (unless 3rd out)
```

### 4. Player Manager

**Location**: `backend/src/mlb_showdown/game/core/player_manager.py`

**Purpose**: Manages players, positions, and lineups

**Features:**
- Position eligibility checking
- Lineup validation (9 players, no duplicates)
- Fielding validation (all positions filled)
- Infield/outfield fielding totals
- Team roster organization

**Position Eligibility:**
```python
# Check if player can play position
can_play = player_manager.can_play_position(
    player_card=player,
    position="SS"
)

# Wildcards:
# "IF" can play 1B, 2B, 3B, SS
# "OF" can play LF, CF, RF
```

**Lineup Validation:**
```python
# Validate batting order
is_valid, errors = player_manager.validate_lineup(lineup)

# Checks:
# - Exactly 9 players
# - No duplicates
# - All players exist in roster
```

**Fielding Validation:**
```python
# Validate defensive positions
is_valid, errors = player_manager.validate_fielding(positions)

# Required positions:
# P, C, 1B, 2B, 3B, SS, LF, CF, RF
```

### 5. Special Abilities Service

**Location**: `backend/src/mlb_showdown/game/services/special_abilities_service.py`

**Purpose**: Manages special ability usage and tracking

**Special Abilities:**

| Icon | Ability | Usage Limit | Effect |
|------|---------|-------------|--------|
| K | Strikeout | Once per game | Change any result to SO |
| G | Gold Glove | Once per game | +10 to Fielding |
| HR | Home Run | Once per game | Change 2B/3B to HR |
| V | MVP | Twice per game | Reroll any out |
| SB | Stolen Base | Once per game | Steal without throw |
| 20 | 20-Game Winner | Once per inning | +3 to Control |
| CY | Cy Young | Unlimited | +1 IP for 1-2-3 inning |
| RP | Relief Pitcher | Once per game | +3 Control for inning after 6th |
| S | Silver Slugger | Once per game | Change 1B/1B+ to 2B |
| R | Rookie | With strategy cards | Varies |
| RY | Rookie of Year | With strategy cards | Varies |

**Usage:**
```python
abilities = SpecialAbilitiesService()
abilities.initialize_player(player_card)

# Use Strikeout ability
success, new_result, msg = abilities.use_strikeout(
    player_id=player.id,
    result_type=ResultType.SINGLE
)

if success:
    # Result changed to strikeout!
    print(msg)  # "Strikeout ability used!"

# Check available abilities
available = abilities.get_available_abilities(
    player_id=player.id,
    game_state="in_progress"
)

# Get usage info
info = abilities.get_usage_info(player.id)
print(f"MVP uses: {info.uses_remaining}")

# Start new inning (resets per-inning counters)
abilities.start_new_inning()
```

### 6. Substitution Service

**Location**: `backend/src/mlb_showdown/game/services/substitution_service.py`

**Purpose**: Manages player substitutions

**Substitution Types:**

#### Pitching Changes
```python
# Make pitching change
success, sub, msg = substitution_service.make_pitching_change(
    current_pitcher=starter,
    new_pitcher=reliever,
    current_inning=7,
    runs_allowed=3,
    forced=False
)

# Rules:
# - Can't remove starter before inning 4 (unless 10+ runs or forced)
# - Must bring in reliever or closer (not another starter)
# - Runs charged to pitcher who allowed runner
```

#### Pinch Hitters
```python
# Pinch hit for current batter
success, sub, msg = substitution_service.make_pinch_hit(
    current_player=weak_hitter,
    new_player=pinch_hitter,
    batting_order_position=7
)

# Rules:
# - Can substitute before any at-bat
# - New player takes batting order spot
# - Old player cannot return
```

#### Pinch Runners
```python
# Pinch run for player on base
success, sub, msg = substitution_service.make_pinch_run(
    current_player=slow_runner,
    new_player=speedster,
    base=1
)

# Rules:
# - Must enter before next batter
# - Takes batting order spot
```

#### Defensive Replacements
```python
# Defensive replacement
success, sub, msg = substitution_service.make_defensive_replacement(
    current_player=poor_fielder,
    new_player=gold_glover,
    position="SS"
)

# Rules:
# - Can substitute when team takes field
# - Double-switch supported
```

**Run Charging:**
```python
# Charge run to pitcher
substitution_service.charge_run_to_pitcher(
    pitcher_id=starter.id,
    inning=7
)

# Tracks runs charged for statistics
```

### 7. Pitcher Fatigue Service

**Location**: `backend/src/mlb_showdown/game/services/pitcher_fatigue_service.py`

**Purpose**: Tracks pitcher usage and fatigue penalties

**Features:**
- IP tracking with fractional innings (5.1, 5.2)
- Automatic fatigue penalty calculation
- Run charging to responsible pitcher
- Expert mode run-based IP reduction

**Usage:**
```python
fatigue = PitcherFatigueService()

# Record outs
fatigue.record_out(pitcher_id)
fatigue.record_out(pitcher_id)
fatigue.record_out(pitcher_id)
# IP = 1.0

# Check fatigue
is_fatigued = fatigue.is_pitcher_fatigued(
    pitcher_id=pitcher.id,
    max_ip=6
)
# True if IP > max_ip

# Get fatigue penalty
penalty = fatigue.get_fatigue_penalty(
    pitcher_id=pitcher.id,
    max_ip=6
)
# Returns: -1, -2, -3, etc.

# Apply to pitch roll
pitch_roll = roll_d20() + pitcher.control + penalty

# Expert mode: Charge runs
fatigue.record_batter_reached_base(
    pitcher_id=pitcher.id,
    batter_id=batter.id
)

fatigue.charge_run(
    pitcher_id=pitcher.id,
    batter_id=batter.id
)

# Expert mode: -1 IP per 3 runs
fatigue.apply_expert_run_penalty(
    pitcher_id=pitcher.id,
    runs_charged=6
)
# IP reduced by 2
```

## Event System

**Location**: `backend/src/mlb_showdown/game/services/event_system.py`

**Purpose**: Pub/sub event system for real-time updates

**Event Types:**
- `game_created`
- `game_started`
- `game_ended`
- `pitch_rolled`
- `swing_rolled`
- `result_processed`
- `inning_ended`
- `player_substituted`
- `ability_used`
- `score_updated`

**Usage:**
```python
# Create event bus
event_bus = EventBus()

# Subscribe to events
def handle_pitch(event: GameEvent):
    print(f"Pitch rolled: {event.data['roll']}")

event_bus.subscribe("pitch_rolled", handle_pitch)

# Wildcard subscription
event_bus.subscribe("game_*", log_all_game_events)

# Publish event
event = GameEventFactory.create_pitch_event(
    game_id="game_123",
    pitcher_id=1,
    batter_id=2,
    pitch_data={"roll": 15, "control": 6, "total": 21}
)

event_bus.publish("pitch_rolled", event)
```

## Action System

**Location**: `backend/src/mlb_showdown/game/services/action_system.py`

**Purpose**: Handles turn-based actions

**Action Types:**
- `CREATE_GAME`
- `START_GAME`
- `PITCH`
- `SWING`
- `CONTINUE_TURN`
- `SUBSTITUTE`
- `USE_ABILITY`
- `EXTRA_BASE_ATTEMPT`
- `INTENTIONAL_WALK`
- `SACRIFICE_BUNT`

**Action Execution:**
```python
# Create action
action = TurnAction(
    action_type=ActionType.PITCH,
    game_id="game_123",
    player_id=pitcher.id
)

# Execute via game service
result = await game_service.execute_action(action)

# Result contains:
# - success: bool
# - game_state: Updated state
# - events: List of events
# - dice_rolls: Dict of rolls
# - available_actions: Next actions
# - error_message: If failed
```

## Game Service

**Location**: `backend/src/mlb_showdown/game/services/game_service.py`

**Purpose**: Orchestrates all game operations

**Responsibilities:**
- Action execution
- State management
- Event publishing
- Database persistence
- Player card loading
- Validation

**Usage:**
```python
# Initialize service
game_service = GameService(db_session)

# Create game
game = await game_service.create_game(
    home_team_id=1,
    away_team_id=2,
    game_mode=GameMode.BASIC
)

# Execute actions
result = await game_service.execute_action(
    TurnAction(
        action_type=ActionType.START_GAME,
        game_id=game.id
    )
)

# Get current state
state = game_service.get_game_state(game.id)

# List events
events = game_service.get_game_events(game.id)
```

## Database Integration

**Models:**
- `Game`: Game sessions
- `GameStateSnapshot`: Full state saves
- `GameEvent`: Event log
- `GameAction`: Action history

**Repositories:**
- `GameRepository`: CRUD operations
- `GameStateRepository`: State management
- `GameEventRepository`: Event logging
- `GameActionRepository`: Action tracking

## WebSocket Integration

**Location**: `backend/src/mlb_showdown/api/websockets/game_socket.py`

**Purpose**: Real-time game updates

**Flow:**
```
Client connects → WS /ws/games/{id}
    ↓
GameWebSocketManager adds connection
    ↓
Action received via WebSocket
    ↓
GameService executes action
    ↓
Events published to EventBus
    ↓
WebSocketManager receives events
    ↓
Broadcasts to all clients in game
    ↓
Clients update UI
```

**Messages:**
```json
// Client → Server (action)
{
  "action_type": "PITCH",
  "player_id": 123
}

// Server → Client (event)
{
  "type": "pitch_rolled",
  "game_id": "game_abc",
  "data": {
    "pitcher_id": 123,
    "batter_id": 456,
    "roll": 15,
    "total": 21
  },
  "timestamp": "2025-10-13T12:00:00Z"
}

// Server → Client (state update)
{
  "type": "game_state_update",
  "game_id": "game_abc",
  "data": {
    "state": "at_bat",
    "inning": 1,
    "outs": 0,
    "score": {"home": 0, "away": 0}
  }
}
```

## Testing

**Test Files:**
- `test_dice_roller.py` (38 tests)
- `test_game_state.py` (21 tests)
- `test_result_processor.py`
- `test_player_manager.py` (25 tests)
- `test_special_abilities.py` (26 tests)
- `test_substitutions.py` (13 tests)
- `test_advanced_results.py` (15 tests)

**Coverage Target:** 80%+ for game engine

## Common Scenarios

### Starting a Game
```python
1. Create game (API: POST /api/games)
2. Load team lineups from database
3. Execute START_GAME action
4. GameState initializes to AT_BAT
5. First batter steps up
```

### Processing an At-Bat
```python
1. PITCH action → Roll d20 + Control
2. Compare to batter On-Base
3. Determine advantage (pitcher or batter)
4. SWING action → Roll on appropriate chart
5. Get chart result (HR, 1B, SO, etc.)
6. Process result → Update bases/score/outs
7. CONTINUE action → Next batter or end inning
```

### Ending an Inning
```python
1. Check if 3 outs
2. Switch sides (top → bottom)
3. Reset bases and outs
4. Next inning or game end
5. Publish inning_ended event
```

### Extra Innings
```python
1. After 9 innings, check score
2. If tied, continue to inning 10+
3. Play until not tied at end of inning
4. Walk-off if home team takes lead in bottom
```

## Performance Considerations

- **In-Memory State**: Active games cached in memory
- **Player Card Caching**: Cards loaded once per game
- **Event Batching**: Multiple events sent together
- **Database Persistence**: State saved asynchronously
- **WebSocket Pooling**: Efficient connection management

## Future Enhancements

- Strategy cards system
- Advanced baserunning AI
- Pitch count tracking
- Injury simulation
- Weather effects
- Momentum system
- Playoffs/tournaments
- Season simulation

---

The game engine provides a complete, authentic MLB Showdown experience with faithful rule implementation and support for all game modes and advanced features.

