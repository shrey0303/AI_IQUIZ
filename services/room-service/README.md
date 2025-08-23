# Room Service

A FastAPI-based service for creating and managing multiplayer game rooms. Supports 2-7 players per room with real-time updates via WebSocket.

## Features

- Create rooms with unique IDs
- Join rooms via room ID or URL
- Real-time room updates via WebSocket
- Player management (join, leave, host transfer)
- Room status management (waiting, playing, finished)
- Support for 2-7 players per room
- Automatic host reassignment when host leaves

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the service:
```bash
python main.py
```

The service will start on `http://localhost:8000`

## API Endpoints

### Create Room
```http
POST /rooms
Content-Type: application/json

{
    "name": "My Quiz Room",
    "host_username": "Player1",
    "max_players": 5,
    "game_type": "quiz"
}
```

Response:
```json
{
    "id": "A1B2C3D4",
    "name": "My Quiz Room",
    "host_id": "uuid-here",
    "players": [
        {
            "id": "uuid-here",
            "username": "Player1",
            "is_host": true,
            "joined_at": "2024-01-01T12:00:00"
        }
    ],
    "max_players": 5,
    "min_players": 2,
    "status": "waiting",
    "created_at": "2024-01-01T12:00:00",
    "game_type": "quiz",
    "join_url": "/room/A1B2C3D4"
}
```

### Get Room Information
```http
GET /rooms/{room_id}
```

### Join Room
```http
POST /rooms/{room_id}/join
Content-Type: application/json

{
    "username": "Player2"
}
```

### Leave Room
```http
DELETE /rooms/{room_id}/leave?player_id={player_id}
```

### Start Game (Host Only)
```http
PUT /rooms/{room_id}/start?host_id={host_id}
```

### List Available Rooms
```http
GET /rooms
```

### Health Check
```http
GET /health
```

## WebSocket Connection

Connect to WebSocket for real-time updates:
```javascript
const ws = new WebSocket(`ws://localhost:8000/ws/${roomId}`);

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    if (data.type === 'room_update') {
        // Handle room updates
        console.log('Room updated:', data.room);
    }
};
```

## Room States

- **waiting**: Room is waiting for players to join
- **playing**: Game is in progress
- **finished**: Game has ended

## Player Management

- Each room has a host (first player to create the room)
- Host can start the game when minimum players are met
- If host leaves, the next player becomes host
- If no players remain, the room is deleted

## Room URLs

Rooms can be accessed via:
- Room ID: `A1B2C3D4`
- Join URL: `/room/A1B2C3D4`

## Error Handling

The service returns appropriate HTTP status codes:
- `400`: Bad request (room full, invalid parameters)
- `403`: Forbidden (host-only actions)
- `404`: Not found (room doesn't exist)
- `500`: Internal server error

## Development

### Running with uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### API Documentation
Once running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Production Considerations

- Replace in-memory storage with a proper database (PostgreSQL, Redis)
- Implement proper authentication and authorization
- Configure CORS properly for your domains
- Add rate limiting
- Implement proper WebSocket connection management
- Add logging and monitoring
- Use environment variables for configuration 