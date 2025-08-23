"""
Main entry point for the matchmaking service.
"""
import uvicorn
import logging
from src.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

if __name__ == "__main__":
    uvicorn.run(
        "src.api:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=False,  # Set to True for development
        log_level="info"
    )
