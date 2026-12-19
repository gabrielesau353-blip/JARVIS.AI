"""JARVIS AI - Android API Gateway."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from core.orchestrator import JarvisOrchestrator

app = FastAPI(
    title="JARVIS AI API",
    description="Backend for the JARVIS Android application",
    version="1.0.0"
)

# One orchestrator instance for this server process.
jarvis = JarvisOrchestrator()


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
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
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
      
