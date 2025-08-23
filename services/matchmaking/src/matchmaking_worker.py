"""
Background worker for matchmaking logic.
"""
import asyncio
import logging
import time
from typing import List, Optional, Tuple
from src.config import settings
from src.redis_client import redis_client
from src.models import PlayerData, Player, Match

logger = logging.getLogger(__name__)


class MatchmakingWorker:
    """Background worker that processes the matchmaking queue."""
    
    def __init__(self):
        """Initialize the matchmaking worker."""
        self.running = False
        self.stats = {
            "matches_created": 0,
            "bots_used": 0,
            "players_matched": 0
        }
    
    async def start(self):
        """Start the matchmaking worker."""
        if self.running:
            logger.warning("Matchmaking worker is already running")
            return
        
        self.running = True
        logger.info("Starting matchmaking worker")
        
        try:
            while self.running:
                await self.process_queue()
                await asyncio.sleep(settings.WORKER_INTERVAL_MS / 1000)
        except Exception as e:
            logger.error(f"Matchmaking worker error: {e}")
            self.running = False
            raise
    
    async def stop(self):
        """Stop the matchmaking worker."""
        self.running = False
        logger.info("Stopping matchmaking worker")
    
    async def process_queue(self):
        """Process the matchmaking queue to find matches."""
        try:
            # Process each region (for now, just global)
            regions = ["global"]  # TODO: Support multiple regions
            
            for region in regions:
                await self.process_region(region)
                
        except Exception as e:
            logger.error(f"Error processing queue: {e}")
    
    async def process_region(self, region: str):
        """Process matchmaking for a specific region."""
        # Get all buckets for this region
        # For simplicity, we'll scan a reasonable range of buckets
        # In production, you might want to track active buckets
        max_bucket = 100  # Support ratings up to 10,000
        
        for bucket_id in range(max_bucket):
            await self.process_bucket(region, bucket_id)
    
    async def process_bucket(self, region: str, bucket_id: int):
        """Process a specific rating bucket for matches."""
        try:
            # Get oldest players from this bucket
            players = await redis_client.get_players_in_bucket(
                region, bucket_id, settings.WORKER_SCAN_LIMIT
            )
            
            if not players:
                return
            
            # Process each player as a potential match candidate
            for player in players:
                if not self.running:
                    return
                
                await self.try_to_match_player(player, region)
                
        except Exception as e:
            logger.error(f"Error processing bucket {bucket_id}: {e}")
    
    async def try_to_match_player(self, candidate: PlayerData, region: str):
        """Try to find a match for a specific player."""
        try:
            # Calculate rating window based on wait time
            current_time = int(time.time() * 1000)
            wait_time_ms = current_time - candidate.joinedAt
            rating_window = self.calculate_rating_window(wait_time_ms)
            
            # Check if we should use bots
            if wait_time_ms >= settings.MAX_WAIT_BEFORE_BOTS_MS:
                await self.create_match_with_bots(candidate, region, rating_window)
                return
            
            # Try to find human players for a match
            await self.try_human_match(candidate, region, rating_window)
            
        except Exception as e:
            logger.error(f"Error trying to match player {candidate.playerId}: {e}")
    
    def calculate_rating_window(self, wait_time_ms: int) -> int:
        """Calculate the rating window based on wait time."""
        step_seconds = wait_time_ms / 1000
        expansion = int(step_seconds // settings.STEP_SECS) * settings.EXPANSION_FACTOR
        return int(settings.BASE_DELTA * (1 + expansion))
    
    async def try_human_match(self, candidate: PlayerData, region: str, rating_window: int):
        """Try to create a match with human players only."""
        min_rating = candidate.rating - rating_window
        max_rating = candidate.rating + rating_window
        
        # Find other players in the rating range
        other_players = await redis_client.get_players_in_rating_range(
            region, min_rating, max_rating, settings.WORKER_SCAN_LIMIT
        )
        
        # Filter out the candidate and already matched players
        available_players = [
            p for p in other_players 
            if p.playerId != candidate.playerId and p.status == "waiting"
        ]
        
        # Check if we have enough players for a match
        if len(available_players) >= settings.MIN_PLAYERS - 1:
            # Take the oldest players
            match_players = [candidate] + available_players[:settings.MIN_PLAYERS - 1]
            
            # Create the match
            match = await redis_client.create_match(match_players)
            
            if match:
                self.stats["matches_created"] += 1
                self.stats["players_matched"] += len(match_players)
                logger.info(f"Created human match {match.matchId} with {len(match_players)} players")
    
    async def create_match_with_bots(self, candidate: PlayerData, region: str, rating_window: int):
        """Create a match using bots to fill empty slots."""
        try:
            # Calculate how many bots we need
            bots_needed = settings.MIN_PLAYERS - 1
            
            # Create bot players
            bot_players = []
            for i in range(bots_needed):
                bot_rating = self.calculate_bot_rating(candidate.rating, rating_window)
                bot_player = PlayerData(
                    playerId=f"BOT_{int(time.time())}_{i}",
                    rating=bot_rating,
                    joinedAt=int(time.time() * 1000),
                    region=region,
                    prefs={},
                    status="matched"
                )
                bot_players.append(bot_player)
            
            # Create the match with candidate and bots
            match_players = [candidate] + bot_players
            
            # Convert bot PlayerData to Player models for the match
            match = await redis_client.create_match(
                match_players, 
                bots_used=True, 
                bot_count=bots_needed
            )
            
            if match:
                self.stats["matches_created"] += 1
                self.stats["bots_used"] += bots_needed
                self.stats["players_matched"] += 1  # Only count human player
                logger.info(f"Created bot-filled match {match.matchId} for player {candidate.playerId}")
                
        except Exception as e:
            logger.error(f"Error creating bot match: {e}")
    
    def calculate_bot_rating(self, target_rating: int, rating_window: int) -> int:
        """Calculate a bot rating within the rating window."""
        variance = int(rating_window * settings.BOT_RATING_VARIANCE)
        min_rating = max(0, target_rating - variance)
        max_rating = min(10000, target_rating + variance)
        
        # Simple random-like distribution within the range
        import random
        return random.randint(min_rating, max_rating)
    
    def get_stats(self) -> dict:
        """Get current worker statistics."""
        return self.stats.copy()


# Global worker instance
matchmaking_worker = MatchmakingWorker()
