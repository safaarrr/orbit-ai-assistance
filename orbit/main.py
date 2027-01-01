from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent

app = FastAPI(title="Orbit", version="0.1.0")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


@app.get("/health")
async def health():
    return {"status": "ok", "assistant": "Orbit", "version": "0.1.0"}


@app.get("/", response_class=HTMLResponse)
async def home():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    # Placeholder until a model provider is configured.
    # Do not pretend an action was performed when it was not.
    return {
        "reply": (
            "Orbit is online. The chat interface is connected, but the AI "
            "model is not configured yet. Your message was: "
            + request.message
        ),
        "actions_performed": [],
    }
