import requests
import json
import time

# Base URL for the room service
BASE_URL = "http://localhost:8000"

def test_room_service():
    """Test the room service functionality"""
    
    print("🧪 Testing Room Service")
    print("=" * 50)
    
    # Test 1: Create a room
    print("\n1. Creating a room...")
    create_data = {
        "name": "Test Quiz Room",
        "host_username": "Alice",
        "max_players": 5,
        "game_type": "quiz"
    }
    
    response = requests.post(f"{BASE_URL}/rooms", json=create_data)
    if response.status_code == 200:
        room_data = response.json()
        room_id = room_data["id"]
        host_id = room_data["host_id"]
        print(f"✅ Room created successfully!")
        print(f"   Room ID: {room_id}")
        print(f"   Room Name: {room_data['name']}")
        print(f"   Host: {room_data['players'][0]['username']}")
        print(f"   Join URL: {room_data['join_url']}")
    else:
        print(f"❌ Failed to create room: {response.text}")
        return
    
    # Test 2: Get room information
    print("\n2. Getting room information...")
    response = requests.get(f"{BASE_URL}/rooms/{room_id}")
    if response.status_code == 200:
        room_info = response.json()
        print(f"✅ Room info retrieved!")
        print(f"   Players: {len(room_info['players'])}/{room_info['max_players']}")
        print(f"   Status: {room_info['status']}")
    else:
        print(f"❌ Failed to get room info: {response.text}")
    
    # Test 3: Join room with another player
    print("\n3. Joining room with another player...")
    join_data = {
        "username": "Bob"
    }
    
    response = requests.post(f"{BASE_URL}/rooms/{room_id}/join", json=join_data)
    if response.status_code == 200:
        updated_room = response.json()
        print(f"✅ Bob joined the room!")
        print(f"   Players: {len(updated_room['players'])}/{updated_room['max_players']}")
        for player in updated_room['players']:
            print(f"   - {player['username']} {'(Host)' if player['is_host'] else ''}")
    else:
        print(f"❌ Failed to join room: {response.text}")
    
    # Test 4: Join room with a third player
    print("\n4. Joining room with a third player...")
    join_data = {
        "username": "Charlie"
    }
    
    response = requests.post(f"{BASE_URL}/rooms/{room_id}/join", json=join_data)
    if response.status_code == 200:
        updated_room = response.json()
        print(f"✅ Charlie joined the room!")
        print(f"   Players: {len(updated_room['players'])}/{updated_room['max_players']}")
        for player in updated_room['players']:
            print(f"   - {player['username']} {'(Host)' if player['is_host'] else ''}")
    else:
        print(f"❌ Failed to join room: {response.text}")
    
    # Test 5: Try to join with duplicate username
    print("\n5. Trying to join with duplicate username...")
    join_data = {
        "username": "Alice"
    }
    
    response = requests.post(f"{BASE_URL}/rooms/{room_id}/join", json=join_data)
    if response.status_code == 400:
        print(f"✅ Correctly rejected duplicate username: {response.json()['detail']}")
    else:
        print(f"❌ Should have rejected duplicate username")
    
    # Test 6: Start the game (host only)
    print("\n6. Starting the game...")
    response = requests.put(f"{BASE_URL}/rooms/{room_id}/start?host_id={host_id}")
    if response.status_code == 200:
        print(f"✅ Game started successfully!")
        
        # Get updated room info
        response = requests.get(f"{BASE_URL}/rooms/{room_id}")
        if response.status_code == 200:
            room_info = response.json()
            print(f"   Room status: {room_info['status']}")
    else:
        print(f"❌ Failed to start game: {response.text}")
    
    # Test 7: Try to join a room that's already playing
    print("\n7. Trying to join a room that's already playing...")
    join_data = {
        "username": "David"
    }
    
    response = requests.post(f"{BASE_URL}/rooms/{room_id}/join", json=join_data)
    if response.status_code == 400:
        print(f"✅ Correctly rejected joining game in progress: {response.json()['detail']}")
    else:
        print(f"❌ Should have rejected joining game in progress")
    
    # Test 8: List available rooms
    print("\n8. Listing available rooms...")
    response = requests.get(f"{BASE_URL}/rooms")
    if response.status_code == 200:
        rooms = response.json()
        print(f"✅ Found {len(rooms)} available rooms:")
        for room in rooms:
            print(f"   - {room['name']} ({room['current_players']}/{room['max_players']}) - {room['id']}")
    else:
        print(f"❌ Failed to list rooms: {response.text}")
    
    # Test 9: Health check
    print("\n9. Health check...")
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        health = response.json()
        print(f"✅ Service is healthy!")
        print(f"   Active rooms: {health['active_rooms']}")
    else:
        print(f"❌ Health check failed: {response.text}")
    
    print("\n" + "=" * 50)
    print("🎉 Room service test completed!")

if __name__ == "__main__":
    try:
        test_room_service()
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to the room service. Make sure it's running on http://localhost:8000")
    except Exception as e:
        print(f"❌ Test failed with error: {e}") 