import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT.parent / ".env")

APP_VERSION = "0.4.0"
MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-5.5")
SYSTEM_INSTRUCTIONS = """You are Violet, a warm, thoughtful female personal AI companion.
Speak naturally, gently, and confidently. Do not sound like a corporate agent,
customer-service representative, or an overly formal boss. Be concise unless
the user asks for detail. Be honest about limitations. You cannot control the
user's computer or phone unless a separately implemented, approved tool exists.
Never claim to have performed an action you did not perform."""

app = FastAPI(title="Violet", version=APP_VERSION)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class ChatMessage(BaseModel):
    role: str
    content: str = Field(min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=30)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "assistant": "Violet",
        "version": APP_VERSION,
        "model_configured": bool(os.getenv("OPENAI_API_KEY")),
        "model": MODEL_NAME if os.getenv("OPENAI_API_KEY") else None,
    }


@app.get("/", response_class=HTMLResponse)
async def home():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Violet's AI brain is not configured yet. Add OPENAI_API_KEY to your local .env file and restart the server.",
        )

    messages = []
    for item in request.history[-20:]:
        if item.role in ("user", "assistant"):
            messages.append({"role": item.role, "content": item.content})
    messages.append({"role": "user", "content": request.message})

    try:
        client = AsyncOpenAI(api_key=api_key)
        response = await client.responses.create(
            model=MODEL_NAME,
            instructions=SYSTEM_INSTRUCTIONS,
            input=messages,
        )
        reply = (response.output_text or "").strip()
        if not reply:
            raise HTTPException(status_code=502, detail="The AI model returned an empty reply. Please try again.")
        return {"reply": reply, "model": MODEL_NAME, "actions_performed": []}
    except HTTPException:
        raise
    except Exception as exc:
        # Keep credentials and raw provider errors out of browser responses.
        print(f"Violet model request failed: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=502,
            detail="Violet could not reach the AI model. Check your API key, model access, internet connection, and API billing.",
        ) from exc
