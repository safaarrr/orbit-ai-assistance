# Violet — Personal AI Assistant

Violet is a premium, voice-first personal assistant project for a Windows PC and Android phone, with a shared backend and a responsive interface.

## Current milestone

- FastAPI backend with a health endpoint.
- Premium dark-glass violet interface for desktop and mobile.
- Browser speech-recognition input where supported.
- Chat API placeholder, ready for an AI model provider.
- No real AI reasoning or device automation is enabled yet.

## Requirements

- Python 3.11+
- Windows 10/11 or WSL2 with Python 3.11+

## Run locally in WSL

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn orbit.main:app --reload
```

Open http://127.0.0.1:8000 on the same PC.

If the server was already running when you pulled new changes, stop it with Ctrl+C and start it again so the updated files load.

## Voice input

The interface uses the browser Speech Recognition API when available. Browser support and microphone permissions vary. Voice input currently converts speech to text and sends it to the same placeholder chat endpoint; a real AI model and spoken AI responses are future milestones.

## Safety

Violet must ask before sending messages, deleting or modifying files, installing software, spending money, or running arbitrary shell commands. Never commit API keys, passwords, tokens, or private recovery phrases. Do not expose the development server directly to the public internet.

## Roadmap

1. Premium desktop/mobile interface and local backend.
2. Real AI model integration.
3. Natural speech-to-text and text-to-speech conversation.
4. Persistent, user-controlled memory.
5. Explicitly approved Windows automation.
6. Secure Android integration, notifications and scheduled tasks.
