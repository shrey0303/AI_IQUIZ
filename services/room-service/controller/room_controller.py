from fastapi import APIRouter, HTTPException, Depends, status
from typing import Dict, Any, List
from datetime import datetime
import json
from model.room_model import (
    Room, Player, CreateRoomRequest, JoinRoomRequest, RoomResponse,
    rooms, player_rooms, generate_room_id, get_room_url, get_player_room,
    create_players_join_order
)
from controller.auth_controller import get_current_user
from controller.websocket_controller import broadcast_room_update

router = APIRouter(prefix="/rooms", tags=["rooms"])

@router.post("", response_model=RoomResponse)
async def create_room(request: CreateRoomRequest, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Create a new room"""
    if request.max_players < 2 or request.max_players > 7:
        raise HTTPException(status_code=400, detail="Max players must be between 2 and 7")
    
    room_id = generate_room_id()
    user_id = current_user["id"]
    username = current_user.get("username", f"User_{user_id[:8]}")
    
    host_player = Player(
        id=user_id,
        username=username,
        is_host=True,
        joined_at=datetime.utcnow()
    )
    
    room = Room(
        id=room_id,
        name=request.name,
        host_id=user_id,
        players=[host_player],
        max_players=request.max_players,
        game_type=request.game_type,
        created_at=datetime.utcnow()
    )
    
    rooms[room_id] = room
    
    # Track the host player
    player_rooms[user_id] = room_id
    
    return RoomResponse(
        **room.dict(),
        join_url=get_room_url(room_id),
        players_by_join_order=create_players_join_order(room.players)
    )

@router.get("/{room_id}", response_model=RoomResponse)
async def get_room(room_id: str):
    """Get room information"""
    if room_id not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room = rooms[room_id]
    return RoomResponse(
        **room.dict(),
        join_url=get_room_url(room_id),
        players_by_join_order=create_players_join_order(room.players)
    )

@router.post("/{room_id}/join", response_model=RoomResponse)
async def join_room(room_id: str, request: JoinRoomRequest, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Join an existing room"""
    if room_id not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room = rooms[room_id]
    user_id = current_user["id"]
    username = current_user.get("username", f"User_{user_id[:8]}")
    
    # Check if room is full
    if len(room.players) >= room.max_players:
        raise HTTPException(status_code=400, detail="Room is full")
    
    # Check if room is already playing
    if room.status == "playing":
        raise HTTPException(status_code=400, detail="Game is already in progress")
    
    # Check if user is already in this room
    if any(player.id == user_id for player in room.players):
        raise HTTPException(status_code=400, detail="You are already in this room")
    
    # Check if player is already in another room
    if user_id in player_rooms:
        current_room_id = player_rooms[user_id]
        if current_room_id != room_id:
            raise HTTPException(status_code=400, detail="You are already in another room. Please leave that room first.")
    
    # Create new player
    new_player = Player(
        id=user_id,
        username=username,
        joined_at=datetime.utcnow()
    )
    
    room.players.append(new_player)
    
    # Track the player in this room
    player_rooms[user_id] = room_id
    
    # Notify other players via WebSocket if they're connected
    await broadcast_room_update(room_id, room)
    
    return RoomResponse(
        **room.dict(),
        join_url=get_room_url(room_id),
        players_by_join_order=create_players_join_order(room.players)
    )

@router.delete("/{room_id}/leave")
async def leave_room(room_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Leave a room"""
    if room_id not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room = rooms[room_id]
    user_id = current_user["id"]
    player = next((p for p in room.players if p.id == user_id), None)
    
    if not player:
        raise HTTPException(status_code=404, detail="You are not in this room")
    
    room.players.remove(player)
    
    # Remove player from tracking
    if user_id in player_rooms:
        del player_rooms[user_id]
    
    # If host leaves, assign new host or delete room
    if player.is_host:
        if len(room.players) == 0:
            del rooms[room_id]
            return {"message": "Room deleted"}
        else:
            # Find the player who joined earliest (excluding the leaving host)
            earliest_player = min(room.players, key=lambda p: p.joined_at)
            earliest_player.is_host = True
            room.host_id = earliest_player.id
    
    # Notify other players
    await broadcast_room_update(room_id, room)
    
    return {"message": "Left room successfully"}

@router.put("/{room_id}/start")
async def start_game(room_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    """Start the game (host only)"""
    if room_id not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")
    
    room = rooms[room_id]
    user_id = current_user["id"]
    
    if room.host_id != user_id:
        raise HTTPException(status_code=403, detail="Only host can start the game")
    
    if len(room.players) < room.min_players:
        raise HTTPException(status_code=400, detail=f"Need at least {room.min_players} players to start")
    
    room.status = "playing"
    
    # Notify all players
    await broadcast_room_update(room_id, room)
    
    return {"message": "Game started"}

@router.get("")
async def list_rooms():
    """List all available rooms"""
    available_rooms = []
    for room in rooms.values():
        if room.status == "waiting" and len(room.players) < room.max_players:
            available_rooms.append({
                "id": room.id,
                "name": room.name,
                "current_players": len(room.players),
                "max_players": room.max_players,
                "game_type": room.game_type,
                "join_url": get_room_url(room.id)
            })
    
    return available_rooms