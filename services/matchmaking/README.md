# Matchmaking Service

A skill-based matchmaking service for 3-player games built with FastAPI, Redis, and async Python.

## Features

- **Skill-based matchmaking** with configurable rating windows
- **Automatic bot filling** after 15 seconds of waiting
- **Redis-backed queue** with rating buckets for efficient matching
- **Async background worker** for continuous match processing
- **RESTful API** with comprehensive endpoints
- **Production-ready** with health checks and monitoring

## Architecture

### Core Components

1. **API Layer** (`src/api.py`) - FastAPI endpoints for player management
2. **Worker** (`src/matchmaking_worker.py`) - Background async worker for matchmaking logic
3. **Redis Client** (`src/redis_client.py`) - Async Redis operations and data management
4. **Models** (`src/models.py`) - Pydantic models for data validation
5. **Configuration** (`src/config.py`) - Environment-based configuration management

### Matchmaking Algorithm

The service uses a dynamic rating window system:

- **Base Delta**: 100 rating points
- **Step Seconds**: 3 seconds (rating window expands every 3 seconds)
- **Expansion Factor**: 1.5x (rating window grows by 50% each step)
- **Formula**: `ratingWindow = baseDelta * (1 + floor(waitMs / stepSecs) * expansionFactor)`

### Redis Data Model

- `z:queue:{region}:{bucketId}` - ZSET of player IDs (score = joinedAt)
- `h:player:{playerId}` - Hash of player data (rating, joinedAt, region, prefs, status)
- `h:match:{matchId}` - Hash of match data (players, botsUsed, createdAt, countForRating)

## Quick Start

### Prerequisites

- Python 3.10+
- Redis server
- pip or poetry

### Installation

1. **Clone and navigate to the service directory:**
   ```bash
   cd services/matchmaking
   ```

2. **Install dependencies:**
   ```bash
   pip install -e .
   # or for development with tests:
   pip install -e ".[test]"
   ```

3. **Set up environment variables:**
   ```bash
   cp env.example .env
   # Edit .env with your Redis configuration
   ```

4. **Start Redis:**
   ```bash
   # Using Docker
   docker run -d -p 6379:6379 redis:7-alpine
   
   # Or start your local Redis server
   redis-server
   ```

5. **Run the service:**
   ```bash
   python src/main.py
   ```

The service will start on `http://localhost:8002` with automatic API documentation at `/docs`.

## API Endpoints

### Join Queue

**POST** `/join`

Join the matchmaking queue with your skill rating.

**Request:**
```json
{
  "playerId": "p123",
  "rating": 1520,
  "region": "global",
  "prefs": {"gameMode": "competitive"}
}
```

**Response:**
```json
{
  "status": "queued",
  "playerId": "p123",
  "joinedAt": 1690000000000
}
```

### Leave Queue

**POST** `/leave`

Leave the matchmaking queue.

**Request:**
```json
{
  "playerId": "p123"
}
```

**Response:**
```json
{
  "status": "left",
  "playerId": "p123"
}
```

### Get Player Status

**GET** `/status/{playerId}`

Get current player status and queue information.

**Response:**
```json
{
  "status": "waiting",
  "playerId": "p123",
  "waitedMs": 5000,
  "queuePosition": 3
}
```

**Status values:**
- `waiting` - Player is in queue
- `matched` - Player has been matched
- `none` - Player not found in queue

### Submit Match Result

**POST** `/matches/result`

Submit match results (stub implementation).

**Request:**
```json
{
  "matchId": "abcd1234",
  "resultPayload": {
    "winner": "p123",
    "score": "3-1",
    "duration": 1800
  }
}
```

**Response:**
```json
{
  "status": "acknowledged",
  "matchId": "abcd1234"
}
```

### Health Check

**GET** `/health`

Service health and status information.

**Response:**
```json
{
  "status": "healthy",
  "redis": "connected",
  "worker": "running",
  "stats": {
    "matches_created": 15,
    "bots_used": 8,
    "players_matched": 45
  }
}
```

### Service Statistics

**GET** `/stats`

Detailed service statistics.

**Response:**
```json
{
  "worker": {
    "matches_created": 15,
    "bots_used": 8,
    "players_matched": 45
  },
  "queue": {
    "total_players": 23
  }
}
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `REDIS_URL` | `redis://localhost:6379` | Redis connection string |
| `BASE_DELTA` | `100` | Base rating difference for matching |
| `STEP_SECS` | `3` | Seconds between rating window expansions |
| `EXPANSION_FACTOR` | `1.5` | Rating window growth multiplier |
| `MAX_WAIT_BEFORE_BOTS_MS` | `15000` | Milliseconds before using bots |
| `BUCKET_SIZE` | `100` | Rating range per bucket |
| `WORKER_INTERVAL_MS` | `500` | Worker processing interval |
| `WORKER_SCAN_LIMIT` | `50` | Max players to scan per bucket |
| `BOT_RATING_VARIANCE` | `0.5` | Bot rating variance factor |
| `APP_HOST` | `0.0.0.0` | Service host binding |
| `APP_PORT` | `8002` | Service port |

## Matchmaking Logic

### Rating Buckets

Players are organized into rating buckets of size 100:
- Rating 0-99 → Bucket 0
- Rating 100-199 → Bucket 1
- Rating 1500-1599 → Bucket 15
- etc.

### Matching Process

1. **Worker scans** each bucket every 500ms (configurable)
2. **Rating window** expands based on wait time
3. **Human matching** attempts to find compatible players
4. **Bot filling** occurs after 15 seconds of waiting
5. **Match creation** removes players from queue and stores match data

### Bot Behavior

- Bots are created server-side only (no persistent accounts)
- Bot ratings are within `targetRating ± (ratingWindow/2)`
- Bot-filled matches don't count for rating calculations
- Bot players are marked with `isBot: true`

## Example Match Data

### Stored in Redis (`h:match:abcd1234`)

```json
{
  "matchId": "abcd1234",
  "players": [
    {"playerId": "p1", "rating": 1510, "isBot": false},
    {"playerId": "p2", "rating": 1530, "isBot": false},
    {"playerId": "BOT_1690000005_0", "rating": 1525, "isBot": true}
  ],
  "botsUsed": true,
  "botCount": 1,
  "createdAt": 1690000005000,
  "countForRating": false
}
```

## Testing

### Run Tests

```bash
# Install test dependencies
pip install -e ".[test]"

# Run all tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_api.py

# Run with verbose output
pytest -v
```

### Test Scenarios

The test suite covers:

1. **API Endpoints** - All HTTP endpoints with various scenarios
2. **Worker Logic** - Matchmaking algorithm and bot creation
3. **Redis Operations** - Data storage and retrieval
4. **Edge Cases** - Validation, error handling, and boundary conditions

### Test Examples

- Three compatible players join and a match is created
- Single player waits ≥15s and match is created with bots
- Rating window expansion causes successful match after a few seconds
- Duplicate player joins are rejected
- Invalid ratings are validated

## Development

### Project Structure

```
matchmaking/
├── src/
│   ├── __init__.py
│   ├── api.py              # FastAPI endpoints
│   ├── config.py           # Configuration management
│   ├── main.py             # Application entry point
│   ├── matchmaking_worker.py # Background worker
│   ├── models.py           # Pydantic models
│   └── redis_client.py     # Redis operations
├── tests/
│   ├── __init__.py
│   ├── test_api.py         # API endpoint tests
│   └── test_worker.py      # Worker logic tests
├── pyproject.toml          # Project configuration
├── requirements.txt         # Dependencies
├── env.example             # Environment template
└── README.md               # This file
```

### Adding New Features

1. **Models** - Add new Pydantic models in `src/models.py`
2. **API** - Add new endpoints in `src/api.py`
3. **Worker** - Extend matchmaking logic in `src/matchmaking_worker.py`
4. **Tests** - Add corresponding tests in `tests/`
5. **Configuration** - Add new settings in `src/config.py`

## Production Considerations

### TODO Items

- [ ] **Leader Election** - Implement Redlock for worker coordination
- [ ] **Observability** - Add structured logging and metrics
- [ ] **Rate Limiting** - Implement API rate limiting
- [ ] **Authentication** - Add JWT or API key authentication
- [ ] **Database** - Consider persistent storage for match history
- [ ] **Scaling** - Implement horizontal scaling with multiple workers

### Monitoring

- Health check endpoint (`/health`)
- Statistics endpoint (`/stats`)
- Worker status and metrics
- Redis connection monitoring

### Security

- Input validation via Pydantic models
- Rate limiting (to be implemented)
- Authentication (to be implemented)
- CORS configuration

## Troubleshooting

### Common Issues

1. **Redis Connection Failed**
   - Check Redis server is running
   - Verify `REDIS_URL` in environment
   - Check Redis port and authentication

2. **Worker Not Starting**
   - Check Redis connection
   - Verify environment variables
   - Check application logs

3. **Matches Not Creating**
   - Verify worker is running (`/health` endpoint)
   - Check Redis data structure
   - Verify rating bucket logic

### Logs

The service provides detailed logging:
- Application startup/shutdown
- Player join/leave events
- Match creation events
- Worker processing status
- Error conditions and stack traces

## License

This project is part of the AI_IQUIZ system.

## Support

For issues and questions:
1. Check the logs for error details
2. Verify Redis connection and data
3. Test with the provided test suite
4. Review configuration and environment variables
