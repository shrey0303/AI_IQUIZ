"""
Tests for the matchmaking worker.
"""
import pytest
import asyncio
import time
from fakeredis import aioredis
from src.matchmaking_worker import MatchmakingWorker
from src.redis_client import RedisClient
from src.models import PlayerData, Player, Match


@pytest.fixture
async def redis_mock():
    """Mock Redis for testing."""
    server = aioredis.FakeServer()
    redis = aioredis.FakeRedis(server=server)
    return redis


@pytest.fixture
async def worker(redis_mock):
    """Matchmaking worker with mocked Redis."""
    worker = MatchmakingWorker()
    # Override the Redis client
    worker.redis_client = RedisClient()
    worker.redis_client.redis = redis_mock
    return worker


@pytest.mark.asyncio
async def test_worker_initialization(worker):
    """Test worker initialization."""
    assert worker.running == False
    assert "matches_created" in worker.stats
    assert "bots_used" in worker.stats
    assert "players_matched" in worker.stats


@pytest.mark.asyncio
async def test_calculate_rating_window(worker):
    """Test rating window calculation."""
    # Base case: no wait time
    window = worker.calculate_rating_window(0)
    assert window == 100  # BASE_DELTA
    
    # Wait time less than step
    window = worker.calculate_rating_window(2000)  # 2 seconds
    assert window == 100  # Still BASE_DELTA
    
    # Wait time equal to step
    window = worker.calculate_rating_window(3000)  # 3 seconds
    assert window == 250  # BASE_DELTA * (1 + 1 * 1.5)
    
    # Wait time multiple steps
    window = worker.calculate_rating_window(9000)  # 9 seconds
    assert window == 550  # BASE_DELTA * (1 + 3 * 1.5)


@pytest.mark.asyncio
async def test_calculate_bot_rating(worker):
    """Test bot rating calculation."""
    target_rating = 1500
    rating_window = 200
    
    # Test multiple bot ratings
    for _ in range(10):
        bot_rating = worker.calculate_bot_rating(target_rating, rating_window)
        assert 0 <= bot_rating <= 10000  # Within valid range
        
        # Should be within rating window variance
        variance = int(rating_window * 0.5)  # BOT_RATING_VARIANCE
        assert target_rating - variance <= bot_rating <= target_rating + variance


@pytest.mark.asyncio
async def test_worker_start_stop(worker):
    """Test worker start and stop."""
    # Start worker
    start_task = asyncio.create_task(worker.start())
    
    # Wait a bit for worker to start
    await asyncio.sleep(0.1)
    assert worker.running == True
    
    # Stop worker
    await worker.stop()
    assert worker.running == False
    
    # Cancel the start task
    start_task.cancel()
    try:
        await start_task
    except asyncio.CancelledError:
        pass


@pytest.mark.asyncio
async def test_worker_stats(worker):
    """Test worker statistics."""
    # Initial stats
    stats = worker.get_stats()
    assert stats["matches_created"] == 0
    assert stats["bots_used"] == 0
    assert stats["players_matched"] == 0
    
    # Update stats
    worker.stats["matches_created"] = 5
    worker.stats["bots_used"] = 3
    worker.stats["players_matched"] = 12
    
    # Get updated stats
    stats = worker.get_stats()
    assert stats["matches_created"] == 5
    assert stats["bots_used"] == 3
    assert stats["players_matched"] == 12
    
    # Stats should be a copy, not reference
    stats["matches_created"] = 999
    assert worker.stats["matches_created"] == 5


@pytest.mark.asyncio
async def test_worker_process_empty_queue(worker):
    """Test worker processing empty queue."""
    # This should not raise any errors
    await worker.process_queue()


@pytest.mark.asyncio
async def test_worker_process_region(worker):
    """Test worker processing a region."""
    # This should not raise any errors
    await worker.process_region("global")


@pytest.mark.asyncio
async def test_worker_process_bucket(worker):
    """Test worker processing a bucket."""
    # This should not raise any errors
    await worker.process_bucket("global", 0)


@pytest.mark.asyncio
async def test_try_to_match_player_no_wait(worker):
    """Test matching player with no wait time."""
    # Create a test player
    player = PlayerData(
        playerId="test_player",
        rating=1500,
        joinedAt=int(time.time() * 1000),
        region="global",
        prefs={},
        status="waiting"
    )
    
    # This should not raise any errors
    await worker.try_to_match_player(player, "global")


@pytest.mark.asyncio
async def test_try_to_match_player_with_wait(worker):
    """Test matching player with wait time."""
    # Create a test player with past timestamp
    past_time = int((time.time() - 5) * 1000)  # 5 seconds ago
    player = PlayerData(
        playerId="test_player_wait",
        rating=1500,
        joinedAt=past_time,
        region="global",
        prefs={},
        status="waiting"
    )
    
    # This should not raise any errors
    await worker.try_to_match_player(player, "global")


@pytest.mark.asyncio
async def test_try_to_match_player_long_wait(worker):
    """Test matching player with long wait time (should trigger bots)."""
    # Create a test player with long past timestamp
    long_past_time = int((time.time() - 20) * 1000)  # 20 seconds ago (> 15s threshold)
    player = PlayerData(
        playerId="test_player_long_wait",
        rating=1500,
        joinedAt=long_past_time,
        region="global",
        prefs={},
        status="waiting"
    )
    
    # This should not raise any errors
    await worker.try_to_match_player(player, "global")


@pytest.mark.asyncio
async def test_try_human_match(worker):
    """Test trying to create human match."""
    # Create a test player
    player = PlayerData(
        playerId="test_player_human",
        rating=1500,
        joinedAt=int(time.time() * 1000),
        region="global",
        prefs={},
        status="waiting"
    )
    
    # This should not raise any errors
    await worker.try_human_match(player, "global", 200)


@pytest.mark.asyncio
async def test_create_match_with_bots(worker):
    """Test creating match with bots."""
    # Create a test player
    player = PlayerData(
        playerId="test_player_bots",
        rating=1500,
        joinedAt=int(time.time() * 1000),
        region="global",
        prefs={},
        status="waiting"
    )
    
    # This should not raise any errors
    await worker.create_match_with_bots(player, "global", 200)
