# Orbit — Personal AI Assistant

Orbit is a voice-first personal assistant designed to work across a Windows PC and an Android phone through a shared local/web interface.

## Current milestone

This repository starts with a small, safe foundation:
- FastAPI backend with a health endpoint.
- Browser interface that works on desktop and mobile.
- A command API with an allowlist for basic, non-destructive PC actions.
- Clear separation between the assistant interface and future AI/voice providers.

## Requirements

- Python 3.11+
- Windows 10/11 (recommended for the first desktop milestone)

## Run locally

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn orbit.main:app --host 127.0.0.1 --port 8000 --reload
```

Open http://127.0.0.1:8000 on your PC.

For phone testing on the same trusted Wi-Fi, run the server with `--host 0.0.0.0` and open the PC's LAN IP on the phone. Do not expose this development server to the public internet.

## Safety

Orbit must ask before sending messages, deleting or modifying files, installing software, spending money, or running arbitrary shell commands. Never commit API keys, passwords, tokens, or private recovery phrases.

## Roadmap

1. Browser chat interface and backend foundation.
2. Streaming speech recognition and text-to-speech.
3. AI model integration and persistent, user-controlled memory.
4. Explicitly approved Windows automation.
5. Secure remote access and Android integration.
6. Scheduled tasks and proactive notifications.

See [SECURITY.md](SECURITY.md) before enabling network access or automation.
