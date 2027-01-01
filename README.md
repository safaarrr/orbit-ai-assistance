# Violet — Personal AI Assistant

Violet is a voice-first personal AI assistant for a Windows PC and Android phone, with a shared FastAPI backend and a responsive dark-glass interface.

## Current milestone

- Responsive Violet desktop/mobile interface.
- Browser speech recognition for microphone input (browser support and permissions vary).
- Browser text-to-speech with a selectable system voice.
- Local AI chat through Ollama; no paid model API key is required.
- Default local model: `qwen3:4b`.
- Recent conversation context is sent with each chat request.
- Local model status is available at `/health`.
- Persistent memory, wake-word listening and device automation are not implemented yet.

## Requirements

- Python 3.11+
- Ollama for Windows or Linux
- A downloaded local model (default: `qwen3:4b`)

## Install and run Ollama

Install Ollama from https://ollama.com/download and keep its local service running.

Download the starter model in a terminal:

```bash
ollama pull qwen3:4b
```

The Qwen 3 four-billion-parameter Q4_K_M model is approximately 2.5 GB. Actual memory use also depends on context length and runtime settings.

## Run Violet in WSL

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn orbit.main:app --reload
```

Open http://127.0.0.1:8000.

If Ollama is installed on Windows while Violet runs in WSL2, the WSL localhost address may not reach the Windows Ollama service in every networking configuration. First test `curl http://127.0.0.1:11434/api/tags` inside WSL. If it fails, configure `OLLAMA_BASE_URL` in `.env` to the reachable Windows host address on your trusted local machine. Do not expose Ollama to the public internet.

## Configuration

The local `.env` file supports:

```env
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen3:4b
```

You can change the model to another model already downloaded in Ollama. The backend calls Ollama's local `/api/chat` endpoint with streaming disabled and sends the recent conversation history.

Check the backend and model status at http://127.0.0.1:8000/health.

## Voice

The browser microphone converts speech to text and sends it to the local AI endpoint. Spoken replies use the selected voice installed in the browser/operating system. Voice availability and quality depend on installed voices. This is not yet low-latency realtime audio or an always-on wake-word assistant.

## Safety and limitations

- Keep the Violet development server bound to `127.0.0.1`.
- Keep Ollama on a trusted local interface; do not expose it directly to the internet.
- Violet currently answers questions; it cannot operate Windows or Android yet.
- Require explicit confirmation before future features send messages, delete or modify files, install software, spend money, or run shell commands.
- Chat history is held in the browser page's current session and is not yet persistent memory.

## Roadmap

1. Local AI assistant with Ollama.
2. User-controlled persistent memory.
3. Better natural voice / realtime voice.
4. Explicitly approved Windows automation.
5. Secure Android integration, notifications and scheduled tasks.
6. Violet Engine: our own model manager and runtime components, developed later.
