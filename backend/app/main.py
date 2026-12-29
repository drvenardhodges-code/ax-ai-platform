"""AX public-facing API boundary. Chat is gated until a private key and model exist."""

from __future__ import annotations

import hmac
import os
import time
from collections import defaultdict, deque
from typing import Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from app.engine import MODEL_ID, ModelEngine

app = FastAPI(
    title="AX API",
    version="0.1.0",
    description="API gateway for the independently developed AX model.",
)
origins = [
    item.strip()
    for item in os.getenv("AX_ALLOWED_ORIGINS", "http://localhost:3000").split(",")
    if item.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

engine = ModelEngine()


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    model: str = Field(default=MODEL_ID, max_length=80)
    messages: list[ChatMessage] = Field(min_length=1, max_length=12)
    max_tokens: int = Field(default=64, ge=1, le=128)


def require_api_key(authorization: str | None = Header(default=None)) -> None:
    expected = os.getenv("AX_API_KEY", "")
    if not expected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AX API authentication is not configured",
        )
    supplied = authorization.removeprefix("Bearer ").strip() if authorization else ""
    if not hmac.compare_digest(supplied, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


# Lightweight development guard only. Replace with a shared Redis-backed limiter
# before multi-instance public production traffic.
_ip_hits: dict[str, deque[float]] = defaultdict(deque)


@app.middleware("http")
async def development_rate_guard(request: Request, call_next):
    if request.url.path.startswith("/v1/") and request.method == "POST":
        client_ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        hits = _ip_hits[client_ip]
        while hits and now - hits[0] > 60:
            hits.popleft()
        if len(hits) >= 30:
            return JSONResponse(
                status_code=429, content={"detail": "Too many requests; try again shortly."}
            )
        hits.append(now)
    return await call_next(request)


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "ax-api"}


@app.get("/readyz")
def readyz():
    return {
        "status": "ready" if engine.ready else "waiting_for_model",
        "model_loaded": engine.ready,
    }


@app.get("/v1/models", dependencies=[Depends(require_api_key)])
def list_models():
    return {
        "data": [
            {
                "id": MODEL_ID,
                "object": "model",
                "owned_by": "ax",
                "status": "ready" if engine.ready else "not_configured",
            }
        ]
    }


@app.post("/v1/chat/completions", dependencies=[Depends(require_api_key)])
def chat_completions(payload: ChatRequest):
    if payload.model != MODEL_ID:
        raise HTTPException(status_code=404, detail="Unknown AX model")
    if not engine.ready:
        raise HTTPException(
            status_code=503,
            detail="AX model is not deployed yet. Train and enable an AX checkpoint first.",
        )

    prompt = "\n".join(f"{message.role}: {message.content}" for message in payload.messages)
    prompt += "\nassistant:"
    try:
        answer = engine.generate(prompt, payload.max_tokens)
    except Exception as exc:
        # Avoid returning internal paths, stack traces, or checkpoint details.
        raise HTTPException(status_code=503, detail="AX inference is temporarily unavailable") from exc

    return {
        "id": f"chatcmpl-{uuid4().hex}",
        "object": "chat.completion",
        "model": MODEL_ID,
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": answer},
                "finish_reason": "length",
            }
        ],
    }
