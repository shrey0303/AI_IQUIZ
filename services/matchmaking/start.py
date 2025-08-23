#!/usr/bin/env python3
"""
Simple start script for the matchmaking service.
"""
import os
import sys
import subprocess
import time

def check_redis():
    """Check if Redis is running."""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, socket_connect_timeout=1)
        r.ping()
        print("✅ Redis is running")
        return True
    except Exception as e:
        print("❌ Redis is not running")
        print(f"   Error: {e}")
        return False

def start_redis():
    """Start Redis using Docker if available."""
    try:
        print("🚀 Starting Redis with Docker...")
        subprocess.run([
            "docker", "run", "-d", 
            "--name", "matchmaking-redis",
            "-p", "6379:6379",
            "redis:7-alpine"
        ], check=True)
        
        # Wait for Redis to be ready
        print("⏳ Waiting for Redis to be ready...")
        time.sleep(3)
        
        if check_redis():
            print("✅ Redis started successfully")
            return True
        else:
            print("❌ Failed to start Redis")
            return False
            
    except subprocess.CalledProcessError:
        print("❌ Docker not available or failed to start Redis")
        return False
    except FileNotFoundError:
        print("❌ Docker not found")
        return False

def main():
    """Main entry point."""
    print("🎮 Matchmaking Service")
    print("=" * 30)
    
    # Check Redis
    if not check_redis():
        print("\n🔄 Attempting to start Redis...")
        if not start_redis():
            print("\n❌ Please start Redis manually:")
            print("   Option 1: Install and start Redis server")
            print("   Option 2: Use Docker: docker run -d -p 6379:6379 redis:7-alpine")
            print("   Option 3: Use docker-compose: docker-compose up -d redis")
            sys.exit(1)
    
    print("\n🚀 Starting Matchmaking Service...")
    print("   Service will be available at: http://localhost:8002")
    print("   API docs will be at: http://localhost:8002/docs")
    print("   Press Ctrl+C to stop")
    print("-" * 50)
    
    # Start the service
    try:
        from src.main import main as run_service
        run_service()
    except KeyboardInterrupt:
        print("\n\n🛑 Service stopped by user")
    except Exception as e:
        print(f"\n❌ Failed to start service: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
