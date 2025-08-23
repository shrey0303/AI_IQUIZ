import os
import asyncio
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import httpx


class StartOnlineRequest(BaseModel):
    userId: str
    rating: float
    region: Optional[str] = None
    prefs: Dict[str, Any] = Field(default_factory=dict)


class StartFriendsRequest(BaseModel):
    roomId: str
    userId: str


class SubmitAnswerRequest(BaseModel):
    roomId: str
    userId: str
    questionId: str
    answer: Any
    elapsedMs: int


app = FastAPI(title="MCP Orchestrator", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


MATCHMAKING_URL = os.getenv("MATCHMAKING_URL", "http://matchmaking-service:8002")
ROOM_SERVICE_URL = os.getenv("ROOM_SERVICE_URL", "http://room-service:8000")
AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://ai-service:8020")
BROADCAST_TOKEN = os.getenv("BROADCAST_TOKEN", "change-me")


async def broadcast(room_id: str, event: Dict[str, Any]):
    async with httpx.AsyncClient(timeout=10) as client:
        payload = {**event, "token": BROADCAST_TOKEN}
        await client.post(f"{ROOM_SERVICE_URL}/ws/{room_id}/broadcast", json=payload)


async def ensure_room_ready(room_id: str):
    # no-op placeholder: could poll room-service state
    return True


async def generate_questions(num_questions: int, game_type: str, room_id: str) -> List[Dict[str, Any]]:
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(f"{AI_SERVICE_URL}/questions", json={"count": num_questions, "gameType": game_type, "roomId": room_id})
        resp.raise_for_status()
        data = resp.json()
        return data.get("questions", [])


async def analyze_and_rate(room_id: str, telemetry: Dict[str, Any]):
    async with httpx.AsyncClient(timeout=30) as client:
        # Analysis
        analysis = None
        try:
            a = await client.post(f"{AI_SERVICE_URL}/analysis", json={"roomId": room_id, **telemetry})
            a.raise_for_status()
            analysis = a.json()
        except Exception:
            analysis = {"status": "unavailable"}

        # Ratings update (stub)
        try:
            await client.post(f"{MATCHMAKING_URL}/matches/result", json={
                "matchId": room_id,
                "results": telemetry.get("results", [])
            })
        except Exception:
            pass

        return analysis


@app.post("/play/online")
async def play_online(payload: StartOnlineRequest):
    async with httpx.AsyncClient(timeout=10) as client:
        # Join matchmaking
        jr = await client.post(f"{MATCHMAKING_URL}/join", json={
            "playerId": payload.userId,
            "rating": payload.rating,
            "region": payload.region,
            "prefs": payload.prefs,
        })
        jr.raise_for_status()

        # Poll until matched or timeout
        match_id = None
        for _ in range(60):  # up to ~60s
            sr = await client.get(f"{MATCHMAKING_URL}/status/{payload.userId}")
            sr.raise_for_status()
            s = sr.json()
            if s.get("status") == "matched" and s.get("matchId"):
                match_id = s["matchId"]
                break
            await asyncio.sleep(1)

        if not match_id:
            raise HTTPException(status_code=504, detail="Matchmaking timeout")

        room_id = match_id

        # If players < min, request bots
        await broadcast(room_id, {"type": "status", "payload": {"phase": "match_ready", "roomId": room_id}})

        # Generate questions
        questions = await generate_questions(num_questions=10, game_type="quiz", room_id=room_id)
        await broadcast(room_id, {"type": "questions_ready", "payload": {"count": len(questions)}})

        # Initialize game state
        game_state = {
            "roomId": room_id,
            "questions": questions,
            "index": 0,
            "answers": [],
        }

        await broadcast(room_id, {"type": "game_start", "payload": {"firstQuestion": questions[0] if questions else None}})
        return {"roomId": room_id, "status": "started"}


@app.post("/play/friends")
async def play_friends(payload: StartFriendsRequest):
    # Verify room exists
    async with httpx.AsyncClient(timeout=10) as client:
        r = await client.get(f"{ROOM_SERVICE_URL}/rooms/{payload.roomId}")
        if r.status_code == 404:
            raise HTTPException(status_code=404, detail="Room not found")

    # Generate questions
    questions = await generate_questions(num_questions=10, game_type="quiz", room_id=payload.roomId)
    await broadcast(payload.roomId, {"type": "questions_ready", "payload": {"count": len(questions)}})
    await broadcast(payload.roomId, {"type": "game_start", "payload": {"firstQuestion": questions[0] if questions else None}})
    return {"roomId": payload.roomId, "status": "started"}


@app.post("/answer")
async def submit_answer(payload: SubmitAnswerRequest):
    # This is a minimal stub; a persistent game state store would be required.
    await broadcast(payload.roomId, {"type": "answer_received", "payload": {
        "userId": payload.userId,
        "questionId": payload.questionId,
        "elapsedMs": payload.elapsedMs,
    }})
    return {"status": "ok"}


@app.post("/game/end/{room_id}")
async def end_game(room_id: str, telemetry: Dict[str, Any]):
    analysis = await analyze_and_rate(room_id, telemetry)
    await broadcast(room_id, {"type": "game_end", "payload": {"analysis": analysis}})
    return {"roomId": room_id, "status": "ended", "analysis": analysis}


if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=int(os.getenv("APP_PORT", "8010")))


