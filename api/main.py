"""JARVIS AI - Secure Android API Gateway."""

import os
import secrets
import logging

from fastapi import FastAPI, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from core.orchestrator import JarvisOrchestrator


# Configuración de registros de errores.
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("JARVIS")


app = FastAPI(
    title="JARVIS AI API",
    description="Secure Android gateway",
    version="1.3.1"
)


# CORS: permite la comunicación con la interfaz web de JARVIS.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


# Inicialización del cerebro de JARVIS.
jarvis = JarvisOrchestrator()

bearer_scheme = HTTPBearer(auto_error=False)


def verify_token(
    credentials: HTTPAuthorizationCredentials | None
):
    expected_token = os.getenv("JARVIS_API_TOKEN", "").strip()

    if not expected_token:
        raise HTTPException(
            status_code=503,
            detail="JARVIS API token is not configured."
        )

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication required."
        )

    provided_token = credentials.credentials.strip()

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
        "version": "1.3.1"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    credentials: HTTPAuthorizationCredentials | None = Security(
        bearer_scheme
    )
):
    verify_token(credentials)

    try:
        response = jarvis.process_message(
            request.message,
            history=request.history
        )

        return ChatResponse(response=response)

    except Exception:
        logger.exception("JARVIS processing error")

        raise HTTPException(
            status_code=500,
            detail="JARVIS could not process the request."
        )
        
