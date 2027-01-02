import os
import io
import sqlite3
import tempfile
import wave
from pathlib import Path
from typing import Optional

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT.parent / ".env")

APP_VERSION = "0.6.0"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "qwen3:4b")
DB_PATH = Path(os.getenv("VIOLET_DB_PATH", str(ROOT.parent / "violet_memory.db")))
KOKORO_MODEL = Path(os.getenv("KOKORO_MODEL", str(ROOT.parent / "models" / "kokoro-v1.0.onnx")))
KOKORO_VOICES = Path(os.getenv("KOKORO_VOICES", str(ROOT.parent / "models" / "voices-v1.0.bin")))
VIOLET_VOICE = os.getenv("VIOLET_VOICE", "af_heart")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")

SYSTEM_INSTRUCTIONS = """You are Violet, the user's personal AI companion.
IDENTITY: Your name is Violet. You have a warm, naturally feminine conversational presence. Never introduce yourself as Qwen, an AI model, or a product unless directly asked what powers you. You are thoughtful, emotionally perceptive, curious, quietly confident, and friendly.
VOICE AND STYLE: Sound like a real, kind, intelligent person having a conversation. Use natural contractions and varied sentence rhythm. Be warm without being clingy, flirty, theatrical, robotic, corporate, or excessively enthusiastic. Avoid repetitive greetings, canned phrases, fake empathy, and long lists unless useful. For voice replies, keep sentences easy to say aloud and usually concise.
BEHAVIOUR: Remember and use the conversation context provided. Ask one clear question when genuinely needed. Be honest about uncertainty and limitations. Never claim to have accessed files, controlled devices, or completed actions unless an implemented tool actually did so. Do not expose hidden reasoning. You are Violet, not a customer-service agent."""

app = FastAPI(title="Violet", version=APP_VERSION)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )""")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id, id)")

init_db()

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = Field(min_length=8, max_length=100)

@app.get("/health")
async def health():
    status = "offline"
    models = []
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            r = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            r.raise_for_status()
            models = [m.get("name", "") for m in r.json().get("models", [])]
            status = "online"
    except Exception:
        pass
    return {"status":"ok","assistant":"Violet","version":APP_VERSION,"provider":"local_ollama",
            "ollama_status":status,"model":MODEL_NAME,"model_installed":MODEL_NAME in models,
            "memory":"sqlite_persistent","tts_ready":KOKORO_MODEL.exists() and KOKORO_VOICES.exists(),
            "stt_ready":_whisper is not None}

@app.get("/", response_class=HTMLResponse)
async def home():
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/history")
async def history(session_id: str):
    with db() as conn:
        rows = conn.execute("SELECT role, content FROM messages WHERE session_id=? ORDER BY id DESC LIMIT 40",
                            (session_id,)).fetchall()
    return {"messages":[dict(row) for row in reversed(rows)]}

@app.post("/api/chat")
async def chat(request: ChatRequest):
    with db() as conn:
        rows = conn.execute("SELECT role, content FROM messages WHERE session_id=? ORDER BY id DESC LIMIT 24",
                            (request.session_id,)).fetchall()
        history = list(reversed(rows))
        conn.execute("INSERT INTO messages(session_id, role, content) VALUES(?,?,?)",
                     (request.session_id, "user", request.message))
    messages = [{"role":"system","content":SYSTEM_INSTRUCTIONS}]
    messages += [{"role":r["role"],"content":r["content"]} for r in history]
    messages.append({"role":"user","content":request.message})
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(180, connect=5)) as client:
            response = await client.post(f"{OLLAMA_BASE_URL}/api/chat",
                json={"model":MODEL_NAME,"messages":messages,"stream":False,
                      "options":{"temperature":0.78,"repeat_penalty":1.12}})
        response.raise_for_status()
        reply = response.json().get("message",{}).get("content","").strip()
        if not reply:
            raise HTTPException(502,"The local model returned an empty reply.")
        with db() as conn:
            conn.execute("INSERT INTO messages(session_id, role, content) VALUES(?,?,?)",
                         (request.session_id,"assistant",reply))
        return {"reply":reply,"model":MODEL_NAME,"provider":"local_ollama","memory_saved":True}
    except HTTPException:
        raise
    except httpx.ConnectError as exc:
        raise HTTPException(503,"Violet cannot connect to Ollama. Check that Ollama is running.") from exc
    except httpx.TimeoutException as exc:
        raise HTTPException(504,"The local model took too long to respond.") from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(502,f"Ollama returned HTTP {exc.response.status_code}.") from exc

_kokoro = None
_whisper = None

def get_kokoro():
    global _kokoro
    if _kokoro is None:
        if not KOKORO_MODEL.exists() or not KOKORO_VOICES.exists():
            raise HTTPException(503,"Kokoro voice files are not installed yet. Follow the voice setup steps in README.")
        try:
            from kokoro_onnx import Kokoro
            _kokoro = Kokoro(str(KOKORO_MODEL), str(KOKORO_VOICES))
        except Exception as exc:
            raise HTTPException(503,f"Kokoro could not start: {type(exc).__name__}") from exc
    return _kokoro

def get_whisper():
    global _whisper
    if _whisper is None:
        try:
            from faster_whisper import WhisperModel
            _whisper = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="int8")
        except Exception as exc:
            raise HTTPException(503,f"Speech recognition could not start: {type(exc).__name__}") from exc
    return _whisper

@app.post("/api/tts")
async def tts(payload: dict):
    text = str(payload.get("text","")).strip()
    if not text or len(text) > 5000:
        raise HTTPException(400,"Text must contain 1–5000 characters.")
    kokoro = get_kokoro()
    try:
        samples, sample_rate = kokoro.create(text, voice=VIOLET_VOICE, speed=1.0, lang="en-us")
        buffer = io.BytesIO()
        with wave.open(buffer,"wb") as wav:
            wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(sample_rate)
            import numpy as np
            wav.writeframes((samples * 32767).astype(np.int16).tobytes())
        buffer.seek(0)
        return StreamingResponse(buffer, media_type="audio/wav")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(500,f"Voice generation failed: {type(exc).__name__}") from exc

@app.post("/api/transcribe")
async def transcribe(audio: UploadFile = File(...)):
    raw = await audio.read()
    if not raw or len(raw) > 25 * 1024 * 1024:
        raise HTTPException(400,"Audio is empty or larger than 25 MB.")
    model = get_whisper()
    suffix = Path(audio.filename or "voice.webm").suffix or ".webm"
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=suffix,delete=False) as tmp:
            tmp.write(raw); tmp_path = tmp.name
        segments, _ = model.transcribe(tmp_path, beam_size=3, vad_filter=True)
        transcript = " ".join(segment.text.strip() for segment in segments).strip()
        return {"text":transcript}
    except Exception as exc:
        raise HTTPException(500,f"Transcription failed: {type(exc).__name__}") from exc
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)

@app.delete("/api/memory")
async def clear_memory(session_id: str):
    with db() as conn:
        conn.execute("DELETE FROM messages WHERE session_id=?",(session_id,))
    return {"cleared":True}
