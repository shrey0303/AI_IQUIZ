from fastapi import APIRouter, HTTPException, Depends, status
from typing import Dict, Any
from model.room_model import get_player_room, rooms, get_player_join_position, get_time_ago
from controller.auth_controller import get_current_user

router = APIRouter(prefix="/players", tags=["players"])

@router.get("/me/room")
async def get_my_room_info(current_user: Dict[str, Any] = Depends(get_current_user)):
    """Get information about which room the current user is in"""
    user_id = current_user["id"]
    username = current_user.get("username", f"User_{user_id[:8]}")
    
    room_id = get_player_room(user_id)
    if not room_id:
        return {"username": username, "room_id": None, "message": "You are not in any room"}
    
    if room_id not in rooms:
        # Clean up orphaned player tracking
        from model.room_model import player_rooms
        if user_id in player_rooms:
            del player_rooms[user_id]
        return {"username": username, "room_id": None, "message": "You are not in any room"}
    
    room = rooms[room_id]
    player = next((p for p in room.players if p.id == user_id), None)
    
    if player:
        join_position = get_player_join_position(room.players, player.id)
        join_time_ago = get_time_ago(player.joined_at)
    else:
        join_position = -1
        join_time_ago = "Unknown"
    
    return {
        "username": username,
        "room_id": room_id,
        "room_name": room.name,
        "is_host": player.is_host if player else False,
        "player_count": len(room.players),
        "max_players": room.max_players,
        "join_position": join_position,
        "join_time_ago": join_time_ago,
        "joined_at": player.joined_at.isoformat() if player else None
    }
