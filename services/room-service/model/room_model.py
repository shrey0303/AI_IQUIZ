from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

# Data models
class Player(BaseModel):
    id: str
    username: str
    is_host: bool = False
    joined_at: datetime

class Room(BaseModel):
    id: str
    name: str
    host_id: str
    players: List[Player]
    max_players: int = 7
    min_players: int = 2
    status: str = "waiting"  # waiting, playing, finished
    created_at: datetime
    game_type: Optional[str] = None

class CreateRoomRequest(BaseModel):
    name: str
    max_players: Optional[int] = 7
    game_type: Optional[str] = None

class JoinRoomRequest(BaseModel):
    pass  # No additional data needed, user info comes from token

class RoomResponse(BaseModel):
    id: str
    name: str
    host_id: str
    players: List[Player]
    max_players: int
    min_players: int
    status: str
    created_at: datetime
    game_type: Optional[str] = None
    join_url: str
    players_by_join_order: Optional[List[dict]] = None

# In-memory storage (use a proper database in production)
rooms: Dict[str, Room] = {}
active_connections: Dict[str, Any] = {}
# Track which players are in which rooms (user_id -> room_id)
player_rooms: Dict[str, str] = {}

def generate_room_id() -> str:
    """Generate a unique 8-character room ID"""
    return str(uuid.uuid4())[:8].upper()

def get_room_url(room_id: str) -> str:
    """Generate the join URL for a room"""
    return f"/room/{room_id}"

def get_player_room(user_id: str) -> Optional[str]:
    """Get the room ID where a player is currently located"""
    return player_rooms.get(user_id)

def get_players_by_join_order(players: List[Player]) -> List[Player]:
    """Sort players by join time (earliest first)"""
    return sorted(players, key=lambda p: p.joined_at)

def get_player_join_position(players: List[Player], player_id: str) -> int:
    """Get the position of a player in join order (1-based)"""
    sorted_players = get_players_by_join_order(players)
    for i, player in enumerate(sorted_players):
        if player.id == player_id:
            return i + 1
    return -1

def get_time_ago(join_time: datetime) -> str:
    """Get a human-readable time ago string"""
    now = datetime.utcnow()
    diff = now - join_time
    
    if diff.days > 0:
        return f"{diff.days} day{'s' if diff.days != 1 else ''} ago"
    elif diff.seconds >= 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif diff.seconds >= 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    else:
        return "Just now"

def create_players_join_order(players: List[Player]) -> List[dict]:
    """Create players by join order information"""
    players_by_join_order = []
    sorted_players = get_players_by_join_order(players)
    for i, player in enumerate(sorted_players):
        players_by_join_order.append({
            "position": i + 1,
            "username": player.username,
            "is_host": player.is_host,
            "joined_at": player.joined_at.isoformat(),
            "join_time_ago": get_time_ago(player.joined_at)
        })
    return players_by_join_order