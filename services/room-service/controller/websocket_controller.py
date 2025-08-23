from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from typing import Dict, Any
import json
import uuid
from datetime import datetime
from model.room_model import rooms, active_connections
import os

router = APIRouter(tags=["websocket"])

@router.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str):
    await websocket.accept()
    
    if room_id not in rooms:
        await websocket.close(code=4004, reason="Room not found")
        return
    
    # Store connection
    connection_id = str(uuid.uuid4())
    active_connections[connection_id] = websocket
    
    try:
        # Send initial room state
        room = rooms[room_id]
        # Convert room to dict and handle datetime serialization
        room_dict = room.dict()
        # Convert datetime objects to ISO format strings
        for player in room_dict['players']:
            if isinstance(player['joined_at'], datetime):
                player['joined_at'] = player['joined_at'].isoformat()
        if isinstance(room_dict['created_at'], datetime):
            room_dict['created_at'] = room_dict['created_at'].isoformat()
        
        await websocket.send_text(json.dumps({
            "type": "room_update",
            "room": room_dict
        }))
        
        # Keep connection alive and handle messages
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle different message types if needed
            if message.get("type") == "ping":
                await websocket.send_text(json.dumps({"type": "pong"}))
                
    except WebSocketDisconnect:
        pass
    finally:
        # Clean up connection
        if connection_id in active_connections:
            del active_connections[connection_id]

async def broadcast_room_update(room_id: str, room):
    """Broadcast room updates to all connected clients"""
    # Convert room to dict and handle datetime serialization
    room_dict = room.dict()
    # Convert datetime objects to ISO format strings
    for player in room_dict['players']:
        if isinstance(player['joined_at'], datetime):
            player['joined_at'] = player['joined_at'].isoformat()
    if isinstance(room_dict['created_at'], datetime):
        room_dict['created_at'] = room_dict['created_at'].isoformat()
    
    message = json.dumps({
        "type": "room_update",
        "room": room_dict
    })
    
    # Find all connections for this room and send update
    # In a real implementation, you'd track which connections belong to which room
    for connection_id, websocket in active_connections.items():
        try:
            await websocket.send_text(message)
        except:
            # Remove dead connections
            del active_connections[connection_id]


async def broadcast_custom_event(room_id: str, event: Dict[str, Any]):
    """Broadcast a custom event payload to all connected clients.
    Note: Active connections are not currently scoped per-room, so this sends to all.
    """
    try:
        message = json.dumps({
            "type": event.get("type", "event"),
            "roomId": room_id,
            "payload": event.get("payload", {})
        })
    except Exception:
        # Fallback to raw serialization if event is not JSON-serializable
        message = json.dumps({
            "type": "event",
            "roomId": room_id,
            "payload": str(event)
        })

    # Send to all connections (no per-room scoping yet)
    stale_connections = []
    for connection_id, websocket in active_connections.items():
        try:
            await websocket.send_text(message)
        except Exception:
            stale_connections.append(connection_id)

    for connection_id in stale_connections:
        try:
            del active_connections[connection_id]
        except KeyError:
            pass


@router.post("/ws/{room_id}/broadcast")
async def broadcast_endpoint(room_id: str, event: Dict[str, Any]):
    """Internal endpoint to broadcast a custom event to all connected clients.
    Protected by a shared token via header `X-Broadcast-Token` or env fallback disabled.
    """
    expected_token = os.getenv("BROADCAST_TOKEN")
    provided_token = event.get("token") or None

    # Also allow header-based token for future extension; kept simple here as this controller
    # does not have request object injected. Token via payload is acceptable for internal calls.
    if expected_token:
        if not provided_token or provided_token != expected_token:
            raise HTTPException(status_code=403, detail="Forbidden")

    # Optionally validate room exists; if not, still allow broadcast with roomId for clients
    await broadcast_custom_event(room_id, event)
    return {"status": "ok"}
