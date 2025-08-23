"""
FastAPI endpoints for the matchmaking service.
"""
import time
import logging
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from src.models import (
    JoinRequest, JoinResponse, LeaveRequest, LeaveResponse,
    PlayerStatus, MatchResultRequest, MatchResultResponse
)
from src.redis_client import redis_client
from src.matchmaking_worker import matchmaking_worker

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Matchmaking Service",
    description="Skill-based matchmaking service for 3-player games",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Start the matchmaking worker on startup."""
    try:
        await redis_client.connect()
        logger.info("Connected to Redis")
        
        # Start the matchmaking worker
        asyncio.create_task(matchmaking_worker.start())
        logger.info("Started matchmaking worker")
        
    except Exception as e:
        logger.error(f"Failed to start service: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Stop the matchmaking worker on shutdown."""
    try:
        await matchmaking_worker.stop()
        await redis_client.disconnect()
        logger.info("Service shutdown complete")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


@app.post("/join", response_model=JoinResponse)
async def join_queue(request: JoinRequest):
    """Join the matchmaking queue."""
    try:
        # Check if player is already in queue
        existing_player = await redis_client.get_player_data(request.playerId)
        if existing_player:
            raise HTTPException(
                status_code=400, 
                detail=f"Player {request.playerId} is already in the queue"
            )
        
        # Create player data
        from src.models import PlayerData
        player_data = PlayerData(
            playerId=request.playerId,
            rating=request.rating,
            joinedAt=request.timestamp or int(time.time() * 1000),
            region=request.region or "global",
            prefs=request.prefs or {},
            status="waiting"
        )
        
        # Add to queue
        success = await redis_client.add_player_to_queue(player_data)
        if not success:
            raise HTTPException(
                status_code=500, 
                detail="Failed to add player to queue"
            )
        
        logger.info(f"Player {request.playerId} joined queue with rating {request.rating}")
        
        return JoinResponse(
            status="queued",
            playerId=request.playerId,
            joinedAt=player_data.joinedAt
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error joining queue: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/leave", response_model=LeaveResponse)
async def leave_queue(request: LeaveRequest):
    """Leave the matchmaking queue."""
    try:
        # Check if player exists in queue
        existing_player = await redis_client.get_player_data(request.playerId)
        if not existing_player:
            raise HTTPException(
                status_code=404, 
                detail=f"Player {request.playerId} not found in queue"
            )
        
        # Remove from queue
        success = await redis_client.remove_player_from_queue(
            request.playerId, 
            existing_player.region
        )
        
        if not success:
            raise HTTPException(
                status_code=500, 
                detail="Failed to remove player from queue"
            )
        
        logger.info(f"Player {request.playerId} left queue")
        
        return LeaveResponse(
            status="left",
            playerId=request.playerId
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error leaving queue: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/status/{player_id}", response_model=PlayerStatus)
async def get_player_status(player_id: str):
    """Get the current status of a player."""
    try:
        player_data = await redis_client.get_player_data(player_id)
        if not player_data:
            return PlayerStatus(
                status="none",
                playerId=player_id,
                waitedMs=0
            )
        
        current_time = int(time.time() * 1000)
        wait_time_ms = current_time - player_data.joinedAt
        
        if player_data.status == "matched":
            # Get match ID from player data
            from src.redis_client import redis_client
            redis = await redis_client.get_redis()
            match_id = await redis.hget(f"h:player:{player_id}", "matchId")
            match_id = match_id.decode() if match_id else None
            
            return PlayerStatus(
                status="matched",
                playerId=player_id,
                waitedMs=wait_time_ms,
                matchId=match_id
            )
        else:
            # Get queue position
            queue_position = await redis_client.get_queue_position(
                player_id, 
                player_data.region
            )
            
            return PlayerStatus(
                status="waiting",
                playerId=player_id,
                waitedMs=wait_time_ms,
                queuePosition=queue_position
            )
            
    except Exception as e:
        logger.error(f"Error getting player status: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/matches/result", response_model=MatchResultResponse)
async def submit_match_result(request: MatchResultRequest):
    """Submit match results (stub implementation)."""
    try:
        # For now, just acknowledge the result
        # TODO: Implement actual result processing (rating updates, statistics, etc.)
        logger.info(f"Received match result for match {request.matchId}")
        
        return MatchResultResponse(
            status="acknowledged",
            matchId=request.matchId
        )
        
    except Exception as e:
        logger.error(f"Error processing match result: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check Redis connection
        redis = await redis_client.get_redis()
        await redis.ping()
        
        # Get worker stats
        worker_stats = matchmaking_worker.get_stats()
        
        return {
            "status": "healthy",
            "redis": "connected",
            "worker": "running" if matchmaking_worker.running else "stopped",
            "stats": worker_stats
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@app.get("/stats")
async def get_stats():
    """Get service statistics."""
    try:
        worker_stats = matchmaking_worker.get_stats()
        
        # Get queue statistics from Redis
        redis = await redis_client.get_redis()
        
        # Count players in queue (approximate)
        queue_count = 0
        for bucket_id in range(100):  # Scan first 100 buckets
            bucket_key = f"z:queue:global:{bucket_id}"
            count = await redis.zcard(bucket_key)
            queue_count += count
        
        return {
            "worker": worker_stats,
            "queue": {
                "total_players": queue_count
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


# Import asyncio for the startup event
import asyncio
