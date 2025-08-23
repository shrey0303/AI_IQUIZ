import requests
import json
import asyncio
import websockets
from typing import Optional

class RoomServiceClient:
    """Client for interacting with the room service"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.websocket: Optional[websockets.WebSocketServerProtocol] = None
    
    def create_room(self, name: str, host_username: str, max_players: int = 7, game_type: str = None):
        """Create a new room"""
        data = {
            "name": name,
            "host_username": host_username,
            "max_players": max_players,
            "game_type": game_type
        }
        
        response = requests.post(f"{self.base_url}/rooms", json=data)
        response.raise_for_status()
        return response.json()
    
    def get_room(self, room_id: str):
        """Get room information"""
        response = requests.get(f"{self.base_url}/rooms/{room_id}")
        response.raise_for_status()
        return response.json()
    
    def join_room(self, room_id: str, username: str):
        """Join an existing room"""
        data = {"username": username}
        response = requests.post(f"{self.base_url}/rooms/{room_id}/join", json=data)
        response.raise_for_status()
        return response.json()
    
    def leave_room(self, room_id: str, player_id: str):
        """Leave a room"""
        response = requests.delete(f"{self.base_url}/rooms/{room_id}/leave?player_id={player_id}")
        response.raise_for_status()
        return response.json()
    
    def start_game(self, room_id: str, host_id: str):
        """Start the game (host only)"""
        response = requests.put(f"{self.base_url}/rooms/{room_id}/start?host_id={host_id}")
        response.raise_for_status()
        return response.json()
    
    def list_rooms(self):
        """List all available rooms"""
        response = requests.get(f"{self.base_url}/rooms")
        response.raise_for_status()
        return response.json()
    
    async def connect_websocket(self, room_id: str, on_message=None):
        """Connect to room WebSocket for real-time updates"""
        ws_url = f"ws://localhost:8000/ws/{room_id}"
        
        try:
            self.websocket = await websockets.connect(ws_url)
            print(f"🔌 Connected to WebSocket for room {room_id}")
            
            # Send ping to keep connection alive
            await self.websocket.send(json.dumps({"type": "ping"}))
            
            async for message in self.websocket:
                data = json.loads(message)
                
                if on_message:
                    await on_message(data)
                else:
                    print(f"📨 Received: {data}")
                    
        except websockets.exceptions.ConnectionClosed:
            print("🔌 WebSocket connection closed")
        except Exception as e:
            print(f"❌ WebSocket error: {e}")
        finally:
            if self.websocket:
                await self.websocket.close()
    
    async def disconnect_websocket(self):
        """Disconnect from WebSocket"""
        if self.websocket:
            await self.websocket.close()

# Example usage
async def example_usage():
    """Example of how to use the room service client"""
    
    client = RoomServiceClient()
    
    print("🎮 Room Service Client Example")
    print("=" * 40)
    
    # Create a room
    print("\n1. Creating a room...")
    room_data = client.create_room(
        name="Fun Quiz Night",
        host_username="Alice",
        max_players=5,
        game_type="quiz"
    )
    
    room_id = room_data["id"]
    host_id = room_data["host_id"]
    
    print(f"✅ Room created: {room_id}")
    print(f"   Join URL: {room_data['join_url']}")
    
    # Join with another player
    print("\n2. Joining with another player...")
    updated_room = client.join_room(room_id, "Bob")
    print(f"✅ Bob joined! Players: {len(updated_room['players'])}/{updated_room['max_players']}")
    
    # WebSocket message handler
    async def handle_websocket_message(data):
        if data.get("type") == "room_update":
            room = data["room"]
            print(f"🔄 Room updated: {len(room['players'])} players, status: {room['status']}")
        elif data.get("type") == "pong":
            print("🏓 Pong received")
    
    # Connect to WebSocket
    print("\n3. Connecting to WebSocket...")
    websocket_task = asyncio.create_task(
        client.connect_websocket(room_id, handle_websocket_message)
    )
    
    # Wait a bit for connection
    await asyncio.sleep(2)
    
    # Join with a third player (this will trigger WebSocket update)
    print("\n4. Joining with a third player...")
    client.join_room(room_id, "Charlie")
    
    # Wait for WebSocket update
    await asyncio.sleep(1)
    
    # Start the game
    print("\n5. Starting the game...")
    client.start_game(room_id, host_id)
    
    # Wait for WebSocket update
    await asyncio.sleep(1)
    
    # Cancel WebSocket task
    websocket_task.cancel()
    
    print("\n✅ Example completed!")

if __name__ == "__main__":
    # Run the example
    asyncio.run(example_usage()) 