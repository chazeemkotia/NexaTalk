import os
from typing import Any
from collections import defaultdict, deque
from time import monotonic
import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

APP_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL = os.getenv("AI_MODEL", "gemini-2.5-flash")
API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"

app = FastAPI(title="NEXA TALK API", docs_url=None, redoc_url=None)

# Lightweight in-memory per-IP request limit; not production-grade abuse protection.
_RATE_WINDOW_SECONDS = 60
_RATE_MAX_REQUESTS = 15
_request_times: dict[str, deque[float]] = defaultdict(deque)

def check_rate_limit(request: Request) -> None:
    forwarded = request.headers.get("x-forwarded-for", "")
    client_ip = forwarded.split(",", 1)[0].strip() or (request.client.host if request.client else "unknown")
    now = monotonic()
    recent = _request_times[client_ip]
    while recent and now - recent[0] > _RATE_WINDOW_SECONDS:
        recent.popleft()
    if len(recent) >= _RATE_MAX_REQUESTS:
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a minute and try again.")
    recent.append(now)

class ChatRequest(BaseModel):
    contents: list[dict[str, Any]] = Field(min_length=1, max_length=80)
    system_instruction: str = Field(default="", max_length=12000)

@app.get("/health")
async def health():
    return {"status": "ok", "api_key_configured": bool(os.getenv("GEMINI_API_KEY"))}

@app.post("/api/chat")
async def chat(payload: ChatRequest, request: Request):
    check_rate_limit(request)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(status_code=503, detail="AI service is not configured. Add GEMINI_API_KEY in your Render service Environment settings, then redeploy.")
    body = {
        "contents": payload.contents,
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048},
    }
    if payload.system_instruction.strip():
        body["system_instruction"] = {"parts": [{"text": payload.system_instruction.strip()}]}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(55.0, connect=15.0)) as client:
            response = await client.post(
                API_URL,
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
                json=body,
            )
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="The AI provider took too long to respond. Please try again.")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="Could not connect to the AI provider. Please try again shortly.")
    try:
        data = response.json()
    except ValueError:
        data = {}
    if response.status_code >= 400:
        provider_message = data.get("error", {}).get("message", "The AI provider rejected the request.")
        # Do not return credentials or request headers to the browser.
        raise HTTPException(status_code=502, detail=f"AI provider error ({response.status_code}): {provider_message[:500]}")
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    answer = "".join(part.get("text", "") for part in parts if isinstance(part, dict)).strip()
    if not answer:
        raise HTTPException(status_code=502, detail="The AI provider returned no text. Please try again.")
    return {"answer": answer}

@app.get("/")
async def index():
    return FileResponse(os.path.join(APP_DIR, "index.html"))

app.mount("/static", StaticFiles(directory=APP_DIR), name="static")
