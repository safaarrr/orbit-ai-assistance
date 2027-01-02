# Violet — Local Personal AI

Violet uses Ollama for chat, Kokoro for one consistent neural female voice, Faster-Whisper for local speech recognition, and SQLite for persistent conversation history.

## Requirements
- Python 3.10+
- Ollama running with the configured model (default `qwen3:4b`)
- For voice: Kokoro ONNX model and voice pack (download instructions below)
- First run of Faster-Whisper downloads its selected model automatically.

## Install
```bash
cd ~/orbit-ai-assistance
source .venv/bin/activate
pip install -r requirements.txt
```

## Install the dedicated Violet voice
Create the models folder and download the two Kokoro files:
```bash
mkdir -p models
curl -L "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.onnx" -o models/kokoro-v1.0.onnx
curl -L "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin" -o models/voices-v1.0.bin
```
Violet uses the fixed Kokoro voice ID `af_heart`. There is no browser voice picker and no system voice fallback. Change `VIOLET_VOICE` in `.env` only if you deliberately want a different single voice.

## Run
```bash
uvicorn orbit.main:app --reload
```
Open http://127.0.0.1:8000

## Local memory and privacy
Conversation history is stored in `violet_memory.db` in the project root, keyed to a browser-generated session ID. It survives page reloads and browser restarts on the same browser profile. Use **Clear memory** in the sidebar to delete that browser session's saved messages. Audio is transcribed locally and is not retained.

## Notes
- First speech recognition request downloads the Faster-Whisper `small` model and may take time. Set `WHISPER_MODEL=base` in `.env` for a smaller/faster first setup.
- Whisper is configured for CPU int8 for broad compatibility. Ollama remains your local LLM.
- Keep the API bound to localhost. Do not expose it publicly without authentication and access controls.
