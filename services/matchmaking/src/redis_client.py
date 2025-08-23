"""
Redis client for the matchmaking service.
"""
import json
import time
import uuid
from typing import List, Optional, Dict, Any
from redis.asyncio import Redis, ConnectionPool
from src.config import settings
from src.models import PlayerData, Match, Player


class RedisClient:
    """Async Redis client for matchmaking operations."""
    
    def __init__(self):
        """Initialize Redis connection pool."""
        self.pool = ConnectionPool.from_url(settings.REDIS_URL)
        self.redis: Optional[Redis] = None
    
    async def connect(self):
        """Connect to Redis."""
        if not self.redis:
            self.redis = Redis(connection_pool=self.pool)
    
    async def disconnect(self):
        """Disconnect from Redis."""
        if self.redis:
            await self.redis.close()
    
    async def get_redis(self) -> Redis:
        """Get Redis client instance."""
        if not self.redis:
            await self.connect()
        return self.redis
    
    def _get_bucket_key(self, region: str, bucket_id: int) -> str:
        """Get Redis key for a rating bucket."""
        return f"z:queue:{region}:{bucket_id}"
    
    def _get_player_key(self, player_id: str) -> str:
        """Get Redis key for player data."""
        return f"h:player:{player_id}"
    
    def _get_match_key(self, match_id: str) -> str:
        """Get Redis key for match data."""
        return f"h:match:{match_id}"
    
    def _get_rating_bucket(self, rating: int) -> int:
        """Get bucket ID for a given rating."""
        return rating // settings.BUCKET_SIZE
    
    async def add_player_to_queue(self, player_data: PlayerData) -> bool:
        """Add a player to the matchmaking queue."""
        redis = await self.get_redis()
        
        # Store player data
        player_key = self._get_player_key(player_data.playerId)
        await redis.hset(player_key, mapping=player_data.dict())
        
        # Add to rating bucket
        bucket_id = self._get_rating_bucket(player_data.rating)
        bucket_key = self._get_bucket_key(player_data.region, bucket_id)
        await redis.zadd(bucket_key, {player_data.playerId: player_data.joinedAt})
        
        return True
    
    async def remove_player_from_queue(self, player_id: str, region: str = "global") -> bool:
        """Remove a player from the matchmaking queue."""
        redis = await self.get_redis()
        
        # Get player data to find rating
        player_key = self._get_player_key(player_id)
        player_data = await redis.hgetall(player_key)
        
        if not player_data:
            return False
        
        rating = int(player_data.get(b"rating", 0))
        bucket_id = self._get_rating_bucket(rating)
        bucket_key = self._get_bucket_key(region, bucket_id)
        
        # Remove from bucket
        await redis.zrem(bucket_key, player_id)
        
        # Remove player data
        await redis.delete(player_key)
        
        return True
    
    async def get_player_data(self, player_id: str) -> Optional[PlayerData]:
        """Get player data from Redis."""
        redis = await self.get_redis()
        player_key = self._get_player_key(player_id)
        player_data = await redis.hgetall(player_key)
        
        if not player_data:
            return None
        
        # Convert bytes to proper types
        return PlayerData(
            playerId=player_data[b"playerId"].decode(),
            rating=int(player_data[b"rating"]),
            joinedAt=int(player_data[b"joinedAt"]),
            region=player_data[b"region"].decode(),
            prefs=json.loads(player_data[b"prefs"]) if b"prefs" in player_data else {},
            status=player_data[b"status"].decode()
        )
    
    async def get_players_in_bucket(self, region: str, bucket_id: int, limit: int = 50) -> List[PlayerData]:
        """Get players from a rating bucket, ordered by join time (oldest first)."""
        redis = await self.get_redis()
        bucket_key = self._get_bucket_key(region, bucket_id)
        
        # Get oldest players from bucket
        player_ids = await redis.zrange(bucket_key, 0, limit - 1, withscores=True)
        
        players = []
        for player_id, joined_at in player_ids:
            player_data = await self.get_player_data(player_id.decode())
            if player_data:
                players.append(player_data)
        
        return players
    
    async def get_players_in_rating_range(self, region: str, min_rating: int, max_rating: int, limit: int = 50) -> List[PlayerData]:
        """Get players within a rating range across multiple buckets."""
        min_bucket = self._get_rating_bucket(min_rating)
        max_bucket = self._get_rating_bucket(max_rating)
        
        all_players = []
        for bucket_id in range(min_bucket, max_bucket + 1):
            bucket_players = await self.get_players_in_bucket(region, bucket_id, limit)
            all_players.extend(bucket_players)
        
        # Sort by join time and limit
        all_players.sort(key=lambda p: p.joinedAt)
        return all_players[:limit]
    
    async def create_match(self, players: List[PlayerData], bots_used: bool = False, bot_count: int = 0) -> Match:
        """Create a new match and store it in Redis."""
        redis = await self.get_redis()
        match_id = str(uuid.uuid4())[:8]
        
        # Convert PlayerData to Player models
        match_players = [
            Player(
                playerId=p.playerId,
                rating=p.rating,
                isBot=False
            ) for p in players
        ]
        
        match = Match(
            matchId=match_id,
            players=match_players,
            botsUsed=bots_used,
            botCount=bot_count,
            createdAt=int(time.time() * 1000),
            countForRating=not bots_used  # Don't count bot-filled matches for rating
        )
        
        # Store match in Redis
        match_key = self._get_match_key(match_id)
        await redis.hset(match_key, mapping=match.dict())
        
        # Update player statuses
        for player in players:
            player_key = self._get_player_key(player.playerId)
            await redis.hset(player_key, "status", "matched")
            await redis.hset(player_key, "matchId", match_id)
        
        return match
    
    async def get_match(self, match_id: str) -> Optional[Match]:
        """Get match data from Redis."""
        redis = await self.get_redis()
        match_key = self._get_match_key(match_id)
        match_data = await redis.hgetall(match_key)
        
        if not match_data:
            return None
        
        # Convert bytes to proper types
        return Match(
            matchId=match_data[b"matchId"].decode(),
            players=json.loads(match_data[b"players"]),
            botsUsed=match_data[b"botsUsed"].decode() == "true",
            botCount=int(match_data[b"botCount"]),
            createdAt=int(match_data[b"createdAt"]),
            countForRating=match_data[b"countForRating"].decode() == "true"
        )
    
    async def get_queue_position(self, player_id: str, region: str = "global") -> Optional[int]:
        """Get player's position in the queue."""
        redis = await self.get_redis()
        player_data = await self.get_player_data(player_id)
        
        if not player_data:
            return None
        
        bucket_id = self._get_rating_bucket(player_data.rating)
        bucket_key = self._get_bucket_key(region, bucket_id)
        
        # Get position in bucket (0-indexed, so add 1 for human-readable position)
        position = await redis.zrank(bucket_key, player_id)
        return position + 1 if position is not None else None
    
    async def cleanup_dead_connections(self):
        """Clean up any dead connections (placeholder for future implementation)."""
        # TODO: Implement cleanup of dead WebSocket connections if needed
        pass


# Global Redis client instance
redis_client = RedisClient()
