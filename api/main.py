"""JARVIS AI - Secure Android API Gateway."""

import os
import secrets

from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field

from core.orchestrator import JarvisOrchestrator


app = FastAPI(
    title="JARVIS AI API",
    description="Secure Android gateway",
    version="1.1.0"
)

jarvis = JarvisOrchestrator()


def verify_token(authorization: str | None):
    expected_token = os.getenv("JARVIS_API_TOKEN", "")

    if not expected_token:
        raise HTTPException(
            status_code=503,
            detail="JARVIS API token is not configured."
        )

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Authentication required."
        )

    provided_token = authorization[7:].strip()

    if not secrets.compare_digest(provided_token, expected_token):
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token."
        )


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    history: list[dict] = Field(default_factory=list)


class ChatResponse(BaseModel):
    response: str
    status: str = "success"


@app.get("/")
def home():
    return {
        "name": "JARVIS AI",
        "status": "online",
        "version": "1.1.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    authorization: str | None = Header(default=None)
):
    verify_token(authorization)

    try:
        response = jarvis.process_message(
            request.message,
            history=request.history
        )

        return ChatResponse(response=response)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="JARVIS could not process the request."
        )
        
