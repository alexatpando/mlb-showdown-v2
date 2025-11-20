# API Reference

## Base URL

```
http://localhost:8000
```

Production URL will vary based on deployment.

## Authentication

Most endpoints require authentication via JWT tokens.

### Getting a Token

```bash
POST /api/auth/login
Content-Type: application/json

{
  "username": "user@example.com",
  "password": "yourpassword"
}

Response:
{
  "access_token": "eyJ0eXAiOiJKV1QiLC...",
  "token_type": "bearer"
}
```

### Using the Token

Include the token in the Authorization header:

```bash
Authorization: Bearer eyJ0eXAiOiJKV1QiLC...
```

## API Documentation

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

## Authentication Endpoints

### Register

Create a new user account.

```
POST /api/auth/register
```

**Request Body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "securepassword"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "created_at": "2025-10-13T12:00:00Z"
}
```

**Errors:**
- `400 Bad Request`: Invalid input or user already exists
- `422 Unprocessable Entity`: Validation errors

### Login

Authenticate and receive a JWT token.

```
POST /api/auth/login
```

**Request Body:**
```json
{
  "username": "john@example.com",
  "password": "securepassword"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

**Errors:**
- `401 Unauthorized`: Invalid credentials

### Get Current User

Get authenticated user information.

```
GET /api/auth/me
Authorization: Bearer {token}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "username": "john_doe",
  "email": "john@example.com",
  "created_at": "2025-10-13T12:00:00Z"
}
```

## DynamoDB Public API (Read-only)

- Base URL: `https://1nu08mpgm4.execute-api.us-east-1.amazonaws.com`
- Methods: GET only, public

### Products
- `GET /products?year={year}[&brand={brand}][&limit={n}][&nextToken={token}]`
- `GET /product?year={year}&brand={brand}&product={product}`

### Sets
- `GET /sets?year={year}&brand={brand}&product={product}[&limit={n}][&nextToken={token}]`
- `GET /set?year={year}&brand={brand}&product={product}&set={set}`

### Cards
- `GET /cards?year={year}&brand={brand}&product={product}&set={set}[&limit={n}][&nextToken={token}]`
- `GET /card?year={year}&brand={brand}&product={product}&set={set}&checklistId={id}`

### Players
- `GET /players/{playerName}/cards[?limit={n}][&nextToken={token}]`

Responses for list endpoints include:
```json
{
  "items": [ ... ],
  "count": 50,
  "nextToken": "{...}" // pass back to paginate
}
```

---

## API Documentation (Backend)

Interactive API documentation is available at:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

## Card Endpoints

### List Cards

Get a paginated list of player cards with filtering.

```
GET /api/cards
```

**Query Parameters:**
- `page` (integer, default: 1): Page number
- `size` (integer, default: 20): Results per page
- `search` (string): Search by player name
- `set_id` (integer): Filter by card set
- `season` (integer): Filter by season year
- `team_id` (integer): Filter by MLB team
- `player_type` (string): "HITTER" or "PITCHER"
- `min_points` (integer): Minimum point value
- `max_points` (integer): Maximum point value
- `min_command` (integer): Minimum command/on-base
- `max_command` (integer): Maximum command/on-base

**Example Request:**
```
GET /api/cards?search=jeter&set_id=2&page=1&size=10
```

**Response:** `200 OK`
```json
{
  "items": [
    {
      "id": 1,
      "name": "Derek Jeter",
      "set": "2001",
      "season": 2001,
      "team": "NYY",
      "player_type": "HITTER",
      "points": 460,
      "command": 7,
      "outs": null,
      "chart": {
        "1-2": "SO",
        "3-4": "GB",
        "5-6": "FB",
        "7-10": "1B",
        "11-13": "1B+",
        "14-17": "2B",
        "18-19": "3B",
        "20": "HR"
      },
      "speed": "B",
      "fielding": 3,
      "positions": ["SS", "IF"],
      "icons": []
    }
  ],
  "total": 1,
  "page": 1,
  "size": 10,
  "pages": 1
}
```

### Get Card Details

Get detailed information about a specific card.

```
GET /api/cards/{card_id}
```

**Path Parameters:**
- `card_id` (integer): Card ID

**Response:** `200 OK`
```json
{
  "id": 1,
  "name": "Derek Jeter",
  "set": "2001",
  "season": 2001,
  "team": "NYY",
  "team_name": "New York Yankees",
  "player_type": "HITTER",
  "points": 460,
  "command": 7,
  "outs": null,
  "chart": { ... },
  "speed": "B",
  "fielding": 3,
  "positions": ["SS", "IF"],
  "icons": [],
  "real_stats": {
    "avg": 0.311,
    "hr": 21,
    "rbi": 74,
    "sb": 27
  },
  "projected_stats": {
    "avg": 0.308,
    "hr": 22,
    "rbi": 73
  }
}
```

**Errors:**
- `404 Not Found`: Card does not exist

### Get Card Image

Get the generated PNG image for a card.

```
GET /api/cards/{card_id}/image
```

**Response:** `200 OK` (image/png)

Returns a PNG image of the card.

**Errors:**
- `404 Not Found`: Card does not exist
- `500 Internal Server Error`: Image generation failed

## Set Endpoints

### List Sets

Get all available MLB Showdown card sets.

```
GET /api/sets
```

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "name": "2000",
    "year": 2000,
    "description": "MLB Showdown 2000 Base Set"
  },
  {
    "id": 2,
    "name": "2001",
    "year": 2001,
    "description": "MLB Showdown 2001 Base Set"
  }
]
```

### Get Set Details

Get information about a specific set.

```
GET /api/sets/{set_id}
```

**Response:** `200 OK`
```json
{
  "id": 2,
  "name": "2001",
  "year": 2001,
  "description": "MLB Showdown 2001 Base Set",
  "card_count": 450
}
```

## Team Endpoints

### List MLB Teams

Get all MLB teams.

```
GET /api/teams
```

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "abbreviation": "NYY",
    "full_name": "New York Yankees",
    "city": "New York",
    "primary_color": "#003087",
    "secondary_color": "#E4002B"
  }
]
```

### Get Team by ID

```
GET /api/teams/{team_id}
```

### Get Team by Abbreviation

```
GET /api/teams/by-abbreviation/{abbreviation}
```

**Example:**
```
GET /api/teams/by-abbreviation/NYY
```

## Team Building Endpoints

All team building endpoints require authentication.

### List User Teams

Get all teams created by the authenticated user.

```
GET /api/teams
Authorization: Bearer {token}
```

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "name": "My All-Star Team",
    "user_id": 1,
    "total_points": 4850,
    "player_count": 23,
    "is_valid": true,
    "description": "Best players from 2001",
    "created_at": "2025-10-13T12:00:00Z"
  }
]
```

### Create Team

Create a new team.

```
POST /api/teams
Authorization: Bearer {token}
```

**Request Body:**
```json
{
  "name": "My Team",
  "description": "Team description"
}
```

**Response:** `201 Created`
```json
{
  "id": 1,
  "name": "My Team",
  "user_id": 1,
  "total_points": 0,
  "player_count": 0,
  "is_valid": false,
  "description": "Team description",
  "created_at": "2025-10-13T12:00:00Z"
}
```

### Get Team with Roster

Get team details including full roster.

```
GET /api/teams/{team_id}
Authorization: Bearer {token}
```

**Response:** `200 OK`
```json
{
  "id": 1,
  "name": "My Team",
  "total_points": 4850,
  "player_count": 23,
  "is_valid": true,
  "roster": [
    {
      "card_id": 1,
      "name": "Derek Jeter",
      "points": 460,
      "player_type": "HITTER",
      "batting_order": 1,
      "position": "SS",
      "is_starter": true
    }
  ]
}
```

### Update Team

Update team name or description.

```
PUT /api/teams/{team_id}
Authorization: Bearer {token}
```

**Request Body:**
```json
{
  "name": "Updated Team Name",
  "description": "New description"
}
```

### Delete Team

Delete a team.

```
DELETE /api/teams/{team_id}
Authorization: Bearer {token}
```

**Response:** `204 No Content`

### Add Player to Roster

Add a player card to team roster.

```
POST /api/teams/{team_id}/players
Authorization: Bearer {token}
```

**Request Body:**
```json
{
  "card_id": 1
}
```

**Response:** `201 Created`
```json
{
  "card_id": 1,
  "team_id": 1,
  "added_at": "2025-10-13T12:00:00Z"
}
```

**Errors:**
- `400 Bad Request`: Validation errors
  - Team at 25 player limit
  - Would exceed 5000 point limit
  - Player already on roster

### Remove Player from Roster

Remove a player from team roster.

```
DELETE /api/teams/{team_id}/players/{card_id}
Authorization: Bearer {token}
```

**Response:** `204 No Content`

### Update Player Lineup Info

Update a player's batting order, position, or starter status.

```
PUT /api/teams/{team_id}/players/{card_id}
Authorization: Bearer {token}
```

**Request Body:**
```json
{
  "batting_order": 1,
  "position": "SS",
  "is_starter": true
}
```

**Response:** `200 OK`

### Validate Team

Check if team meets all requirements.

```
GET /api/teams/{team_id}/validate
Authorization: Bearer {token}
```

**Response:** `200 OK`
```json
{
  "is_valid": true,
  "errors": [],
  "warnings": [
    "Consider adding more relief pitchers"
  ],
  "stats": {
    "total_points": 4850,
    "total_players": 23,
    "total_hitters": 18,
    "total_pitchers": 5,
    "starting_pitchers": 4
  }
}
```

### Export Team

Export team as JSON.

```
GET /api/teams/{team_id}/export
Authorization: Bearer {token}
```

**Response:** `200 OK`
```json
{
  "name": "My Team",
  "description": "...",
  "roster": [
    {
      "card_id": 1,
      "batting_order": 1,
      "position": "SS",
      "is_starter": true
    }
  ],
  "exported_at": "2025-10-13T12:00:00Z",
  "version": "1.0"
}
```

### Import Team

Create a team from imported JSON.

```
POST /api/teams/import
Authorization: Bearer {token}
```

**Request Body:**
```json
{
  "name": "Imported Team",
  "description": "...",
  "roster": [...]
}
```

**Response:** `201 Created`

## Game Endpoints

### List Games

Get all games, optionally filtered.

```
GET /api/games
Authorization: Bearer {token}
```

**Query Parameters:**
- `status` (string): "setup", "in_progress", "completed", "abandoned"
- `user_id` (integer): Filter by user

**Response:** `200 OK`
```json
[
  {
    "id": "game_abc123",
    "home_team_id": 1,
    "away_team_id": 2,
    "status": "in_progress",
    "game_mode": "basic",
    "score": {"home": 3, "away": 2},
    "inning": 5,
    "is_top_inning": false,
    "created_at": "2025-10-13T12:00:00Z"
  }
]
```

### Create Game

Create a new game.

```
POST /api/games
Authorization: Bearer {token}
```

**Request Body:**
```json
{
  "home_team_id": 1,
  "away_team_id": 2,
  "game_mode": "basic"
}
```

**Response:** `201 Created`
```json
{
  "id": "game_abc123",
  "home_team_id": 1,
  "away_team_id": 2,
  "status": "setup",
  "game_mode": "basic",
  "created_at": "2025-10-13T12:00:00Z"
}
```

### Get Game Details

Get game information.

```
GET /api/games/{game_id}
Authorization: Bearer {token}
```

**Response:** `200 OK`

### Get Game State

Get current game state.

```
GET /api/games/{game_id}/state
Authorization: Bearer {token}
```

**Response:** `200 OK`
```json
{
  "state": "at_bat",
  "inning": 5,
  "is_top_inning": false,
  "outs": 1,
  "score": {"home": 3, "away": 2},
  "bases": {
    "1": 5,
    "2": null,
    "3": 12
  },
  "current_pitcher_id": 20,
  "current_batter_id": 5,
  "last_pitch": {"roll": 15, "total": 21},
  "last_swing": {"roll": 14, "result": "1B"}
}
```

### Start Game

Start a created game.

```
POST /api/games/{game_id}/start
Authorization: Bearer {token}
```

**Response:** `200 OK`

### Execute Action

Execute a game action (pitch, swing, etc.).

```
POST /api/games/{game_id}/actions
Authorization: Bearer {token}
```

**Request Body:**
```json
{
  "action_type": "PITCH",
  "player_id": 20
}
```

**Response:** `200 OK`
```json
{
  "success": true,
  "game_state": { ... },
  "events": [
    {
      "type": "pitch_rolled",
      "data": {"roll": 15, "total": 21}
    }
  ],
  "dice_rolls": {"pitch": 15},
  "available_actions": ["SWING"]
}
```

### Get Game Events

Get event history.

```
GET /api/games/{game_id}/events
Authorization: Bearer {token}
```

**Query Parameters:**
- `event_type` (string): Filter by event type
- `limit` (integer): Max events to return

**Response:** `200 OK`
```json
[
  {
    "id": 1,
    "game_id": "game_abc123",
    "event_type": "pitch_rolled",
    "data": { ... },
    "timestamp": "2025-10-13T12:30:00Z"
  }
]
```

### Delete Game

Delete a game.

```
DELETE /api/games/{game_id}
Authorization: Bearer {token}
```

**Response:** `204 No Content`

## WebSocket

### Connect to Game

Establish WebSocket connection for real-time updates.

```
WS /ws/games/{game_id}
```

**Authentication:**
Pass JWT token as query parameter:
```
ws://localhost:8000/ws/games/game_abc123?token=eyJ0eXAiOiJKV1Qi...
```

**Messages from Client:**
```json
{
  "action_type": "PITCH",
  "player_id": 20
}
```

**Messages from Server:**
```json
{
  "type": "game_state_update",
  "game_id": "game_abc123",
  "data": { ... },
  "timestamp": "2025-10-13T12:30:00Z"
}
```

**Event Types:**
- `game_state_update`: Full state update
- `pitch_rolled`: Pitch was rolled
- `swing_rolled`: Swing was rolled
- `result_processed`: Chart result processed
- `inning_ended`: Inning ended
- `game_ended`: Game completed
- `player_substituted`: Player replaced
- `ability_used`: Special ability activated

## Health & Status

### Health Check

Check API health.

```
GET /health
```

**Response:** `200 OK`
```json
{
  "status": "healthy",
  "database": "connected",
  "websocket_manager_initialized": true,
  "timestamp": "2025-10-13T12:00:00Z"
}
```

### WebSocket Status

Check WebSocket manager status.

```
GET /api/ws-status
```

**Response:** `200 OK`
```json
{
  "initialized": true,
  "active_connections": 5,
  "active_games": 3,
  "games": ["game_abc123", "game_def456", "game_ghi789"]
}
```

## Error Responses

All endpoints return consistent error responses:

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Common Status Codes:**
- `200 OK`: Success
- `201 Created`: Resource created
- `204 No Content`: Success with no response body
- `400 Bad Request`: Invalid input
- `401 Unauthorized`: Authentication required
- `403 Forbidden`: Not authorized
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server error

## Rate Limiting

Rate limiting is not currently implemented but may be added in the future.

## Pagination

List endpoints support pagination:

**Query Parameters:**
- `page` (integer, default: 1)
- `size` (integer, default: 20, max: 100)

**Response Format:**
```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "size": 20,
  "pages": 5
}
```

## CORS

CORS is configured to allow requests from:
- `http://localhost:3000` (development)
- Production frontend URL (when deployed)

## API Versioning

Currently at version 1. All endpoints are prefixed with `/api`.

Future versions may use `/api/v2/` prefix.

---

For interactive API documentation with request/response examples, visit http://localhost:8000/api/docs when the backend is running.

