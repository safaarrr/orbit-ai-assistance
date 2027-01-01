from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent

app = FastAPI(title="Violet", version="0.2.0")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


@app.get("/health")
async def health():
    return {"status": "ok", "assistant": "Violet", "version": "0.2.0"}


@app.get("/", response_class=HTMLResponse)
async def home():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    # The model provider will be connected in the next milestone.
    # Be transparent: do not pretend an AI response or action happened.
    return {
        "reply": (
            "Violet is online. The interface is connected, but the AI model "
            "has not been configured yet. I received your message: "
            + request.message
        ),
        "actions_performed": [],
    }
