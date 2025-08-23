"""
Configuration settings for the matchmaking service.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Redis configuration
    REDIS_URL: str = "redis://localhost:6379"
    
    # Matchmaking algorithm parameters
    BASE_DELTA: int = 100
    STEP_SECS: int = 3
    EXPANSION_FACTOR: float = 1.5
    MAX_WAIT_BEFORE_BOTS_MS: int = 15000  # 15 seconds
    BUCKET_SIZE: int = 100
    WORKER_INTERVAL_MS: int = 500
    MIN_PLAYERS: int = 3
    
    # Worker configuration
    WORKER_SCAN_LIMIT: int = 50  # Limit scanning to oldest 50 players per bucket
    
    # Bot configuration
    BOT_RATING_VARIANCE: float = 0.5  # Bot rating will be ±(ratingWindow * this factor)
    
    # Application configuration
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8002
    APP_TITLE: str = "Matchmaking Service"
    APP_DESCRIPTION: str = "Skill-based matchmaking service for 3-player games"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()
