"""
Pydantic models for the matchmaking service.
"""
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class JoinRequest(BaseModel):
    """Request model for joining the matchmaking queue."""
    playerId: str = Field(..., description="Unique player identifier")
    rating: int = Field(..., ge=0, le=10000, description="Player's skill rating")
    timestamp: Optional[int] = Field(None, description="Optional timestamp when request was made")
    region: Optional[str] = Field("global", description="Player's region for matchmaking")
    prefs: Optional[Dict] = Field(default_factory=dict, description="Player preferences")


class JoinResponse(BaseModel):
    """Response model for join request."""
    status: str = Field("queued", description="Status of the join request")
    playerId: str = Field(..., description="Player identifier")
    joinedAt: int = Field(..., description="Timestamp when player joined queue")


class LeaveRequest(BaseModel):
    """Request model for leaving the matchmaking queue."""
    playerId: str = Field(..., description="Player identifier to remove from queue")


class LeaveResponse(BaseModel):
    """Response model for leave request."""
    status: str = Field("left", description="Status of the leave request")
    playerId: str = Field(..., description="Player identifier")


class PlayerStatus(BaseModel):
    """Model for player status information."""
    status: str = Field(..., description="Current status: waiting, matched, or none")
    playerId: str = Field(..., description="Player identifier")
    waitedMs: int = Field(..., description="Time waited in milliseconds")
    queuePosition: Optional[int] = Field(None, description="Position in queue")
    matchId: Optional[str] = Field(None, description="Match identifier if matched")


class MatchResultRequest(BaseModel):
    """Request model for submitting match results."""
    matchId: str = Field(..., description="Match identifier")
    resultPayload: Dict = Field(..., description="Match result data")


class MatchResultResponse(BaseModel):
    """Response model for match result submission."""
    status: str = Field("acknowledged", description="Status of result submission")
    matchId: str = Field(..., description="Match identifier")


class Player(BaseModel):
    """Model for a player in a match."""
    playerId: str = Field(..., description="Player identifier")
    rating: int = Field(..., description="Player's skill rating")
    isBot: bool = Field(False, description="Whether this player is a bot")


class Match(BaseModel):
    """Model for a match."""
    matchId: str = Field(..., description="Unique match identifier")
    players: List[Player] = Field(..., description="List of players in the match")
    botsUsed: bool = Field(False, description="Whether bots were used to fill the match")
    botCount: int = Field(0, description="Number of bots used")
    createdAt: int = Field(..., description="Timestamp when match was created")
    countForRating: bool = Field(True, description="Whether this match counts for rating calculations")


class PlayerData(BaseModel):
    """Model for player data stored in Redis."""
    playerId: str = Field(..., description="Player identifier")
    rating: int = Field(..., description="Player's skill rating")
    joinedAt: int = Field(..., description="Timestamp when player joined")
    region: str = Field("global", description="Player's region")
    prefs: Dict = Field(default_factory=dict, description="Player preferences")
    status: str = Field("waiting", description="Current player status")
