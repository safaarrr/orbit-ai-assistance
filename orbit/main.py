import os
from pathlib import Path

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT.parent / ".env")

APP_VERSION = "0.5.0"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen3:4b")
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
    ollama_status = "offline"
    installed_models = []
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            response.raise_for_status()
            data = response.json()
            installed_models = [
                item.get("name", "") for item in data.get("models", [])
            ]
            ollama_status = "online"
    except Exception:
        pass

    return {
        "status": "ok",
        "assistant": "Violet",
        "version": APP_VERSION,
        "provider": "local_ollama",
        "ollama_status": ollama_status,
        "model": MODEL_NAME,
        "model_installed": MODEL_NAME in installed_models
        or MODEL_NAME.split(":")[0] in installed_models,
        "installed_models": installed_models,
    }


@app.get("/", response_class=HTMLResponse)
async def home():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    messages = [{"role": "system", "content": SYSTEM_INSTRUCTIONS}]
    for item in request.history[-20:]:
        if item.role in ("user", "assistant"):
            messages.append({"role": item.role, "content": item.content})
    messages.append({"role": "user", "content": request.message})

    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(180.0, connect=5.0)) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": MODEL_NAME,
                    "messages": messages,
                    "stream": False,
                    "options": {"temperature": 0.7},
                },
            )
        if response.status_code == 404:
            raise HTTPException(
                status_code=503,
                detail=f"Violet cannot find model {MODEL_NAME}. In your terminal, run: ollama pull {MODEL_NAME}",
            )
        response.raise_for_status()
        data = response.json()
        reply = data.get("message", {}).get("content", "").strip()
        if not reply:
            raise HTTPException(
                status_code=502,
                detail="The local model returned an empty reply. Please try again.",
            )
        return {
            "reply": reply,
            "model": MODEL_NAME,
            "provider": "local_ollama",
            "actions_performed": [],
        }
    except HTTPException:
        raise
    except httpx.ConnectError as exc:
        raise HTTPException(
            status_code=503,
            detail="Violet cannot connect to Ollama. Install and start Ollama, then try again.",
        ) from exc
    except httpx.TimeoutException as exc:
        raise HTTPException(
            status_code=504,
            detail="The local model took too long to respond. Try again or use a smaller model.",
        ) from exc
    except httpx.HTTPStatusError as exc:
        print(f"Violet local model returned HTTP {exc.response.status_code}")
        raise HTTPException(
            status_code=502,
            detail="Ollama returned an error. Check that the model is installed and running.",
        ) from exc
    except Exception as exc:
        print(f"Violet local model request failed: {type(exc).__name__}: {exc}")
        raise HTTPException(
            status_code=502,
            detail="Violet could not get a response from the local model. Check the Ollama service.",
        ) from exc
