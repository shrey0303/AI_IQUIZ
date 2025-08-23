from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from dotenv import load_dotenv

# Import controllers
from controller.room_controller import router as room_router
from controller.player_controller import router as player_router
from controller.websocket_controller import router as websocket_router
from controller.utility_controller import router as utility_router

# Load environment variables
load_dotenv()

app = FastAPI(title="Room Service", description="Room creation and management service for multiplayer games")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(room_router)
app.include_router(player_router)
app.include_router(websocket_router)
app.include_router(utility_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 