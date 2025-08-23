#!/usr/bin/env python3
"""
Room Service Startup Script
Provides easy commands to run the room service
"""

import sys
import subprocess
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🚀 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running command: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("""
🎮 Room Service Startup Script

Usage:
    python start.py [command]

Commands:
    install    - Install dependencies
    run        - Run the service locally
    docker     - Run with Docker
    test       - Run tests
    help       - Show this help
        """)
        return

    command = sys.argv[1].lower()

    if command == "install":
        print("📦 Installing dependencies...")
        run_command("pip install -r requirements.txt", "Installing Python dependencies")
        
    elif command == "run":
        print("🏃 Starting room service...")
        print("📍 Service will be available at: http://localhost:8000")
        print("📚 API docs will be available at: http://localhost:8000/docs")
        print("🔄 Press Ctrl+C to stop")
        run_command("uvicorn main:app --reload --host 0.0.0.0 --port 8000", "Starting FastAPI server")
        
    elif command == "docker":
        print("🐳 Starting room service with Docker...")
        run_command("docker-compose up --build", "Starting Docker container")
        
    elif command == "test":
        print("🧪 Running tests...")
        # First check if service is running
        if run_command("curl -f http://localhost:8000/health", "Checking if service is running"):
            run_command("python test_room_service.py", "Running room service tests")
        else:
            print("❌ Room service is not running. Start it first with 'python start.py run'")
            
    elif command == "help":
        print("""
🎮 Room Service Commands:

1. Install dependencies:
   python start.py install

2. Run locally:
   python start.py run

3. Run with Docker:
   python start.py docker

4. Run tests:
   python start.py test

5. Show help:
   python start.py help

📚 API Documentation:
   Once running, visit http://localhost:8000/docs
        """)
        
    else:
        print(f"❌ Unknown command: {command}")
        print("Use 'python start.py help' for available commands")

if __name__ == "__main__":
    main() 