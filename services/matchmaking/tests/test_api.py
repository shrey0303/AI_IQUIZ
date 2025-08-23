"""
Tests for the matchmaking service API endpoints.
"""
import pytest
import asyncio
import time
from httpx import AsyncClient
from fakeredis import aioredis
from src.api import app
from src.redis_client import redis_client
from src.matchmaking_worker import matchmaking_worker


@pytest.fixture
async def redis_mock():
    """Mock Redis for testing."""
    server = aioredis.FakeServer()
    redis = aioredis.FakeRedis(server=server)
    return redis


@pytest.fixture
async def client(redis_mock):
    """Async client for testing."""
    # Override the Redis client with mock
    redis_client.redis = redis_mock
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "redis" in data
    assert "worker" in data


@pytest.mark.asyncio
async def test_join_queue_success(client):
    """Test successful queue join."""
    request_data = {
        "playerId": "test_player_1",
        "rating": 1500,
        "region": "global"
    }
    
    response = await client.post("/join", json=request_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "queued"
    assert data["playerId"] == "test_player_1"
    assert "joinedAt" in data


@pytest.mark.asyncio
async def test_join_queue_duplicate_player(client):
    """Test joining queue with duplicate player ID."""
    request_data = {
        "playerId": "test_player_2",
        "rating": 1500
    }
    
    # First join should succeed
    response = await client.post("/join", json=request_data)
    assert response.status_code == 200
    
    # Second join should fail
    response = await client.post("/join", json=request_data)
    assert response.status_code == 400
    assert "already in the queue" in response.json()["detail"]


@pytest.mark.asyncio
async def test_leave_queue_success(client):
    """Test successful queue leave."""
    # First join
    join_data = {
        "playerId": "test_player_3",
        "rating": 1600
    }
    await client.post("/join", json=join_data)
    
    # Then leave
    leave_data = {"playerId": "test_player_3"}
    response = await client.post("/leave", json=leave_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "left"
    assert data["playerId"] == "test_player_3"


@pytest.mark.asyncio
async def test_leave_queue_player_not_found(client):
    """Test leaving queue with non-existent player."""
    leave_data = {"playerId": "nonexistent_player"}
    response = await client.post("/leave", json=leave_data)
    assert response.status_code == 404
    assert "not found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_player_status_none(client):
    """Test getting status for player not in queue."""
    response = await client.get("/status/nonexistent_player")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "none"
    assert data["playerId"] == "nonexistent_player"
    assert data["waitedMs"] == 0


@pytest.mark.asyncio
async def test_get_player_status_waiting(client):
    """Test getting status for player waiting in queue."""
    # Join queue
    join_data = {
        "playerId": "test_player_4",
        "rating": 1700
    }
    await client.post("/join", json=join_data)
    
    # Get status
    response = await client.get("/status/test_player_4")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "waiting"
    assert data["playerId"] == "test_player_4"
    assert data["waitedMs"] >= 0
    assert "queuePosition" in data


@pytest.mark.asyncio
async def test_submit_match_result(client):
    """Test submitting match result."""
    request_data = {
        "matchId": "test_match_123",
        "resultPayload": {"winner": "player1", "score": "3-1"}
    }
    
    response = await client.post("/matches/result", json=request_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "acknowledged"
    assert data["matchId"] == "test_match_123"


@pytest.mark.asyncio
async def test_get_stats(client):
    """Test getting service statistics."""
    response = await client.get("/stats")
    assert response.status_code == 200
    
    data = response.json()
    assert "worker" in data
    assert "queue" in data
    assert "total_players" in data["queue"]


@pytest.mark.asyncio
async def test_join_with_timestamp_and_prefs(client):
    """Test joining queue with timestamp and preferences."""
    request_data = {
        "playerId": "test_player_5",
        "rating": 1800,
        "timestamp": 1690000000000,
        "region": "us-east",
        "prefs": {"gameMode": "competitive", "maxWaitTime": 30000}
    }
    
    response = await client.post("/join", json=request_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "queued"
    assert data["playerId"] == "test_player_5"
    assert data["joinedAt"] == 1690000000000


@pytest.mark.asyncio
async def test_join_validation_rating_too_high(client):
    """Test joining queue with rating above maximum."""
    request_data = {
        "playerId": "test_player_6",
        "rating": 15000,  # Above max of 10000
        "region": "global"
    }
    
    response = await client.post("/join", json=request_data)
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_join_validation_rating_negative(client):
    """Test joining queue with negative rating."""
    request_data = {
        "playerId": "test_player_7",
        "rating": -100,
        "region": "global"
    }
    
    response = await client.post("/join", json=request_data)
    assert response.status_code == 422  # Validation error
