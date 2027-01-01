# Violet — Personal AI Assistant

Violet is a voice-first personal AI assistant project for a Windows PC and Android phone, with a shared FastAPI backend and a responsive dark-glass interface.

## Current milestone

- Responsive Violet desktop/mobile interface.
- Browser speech recognition for microphone input (browser support and permissions vary).
- Browser text-to-speech with a selectable system voice.
- Real OpenAI Responses API integration on the Python backend.
- Short conversation context is sent with each chat request.
- API keys are read only by the backend from a local `.env` file.
- Device automation, persistent memory, wake-word listening and Android integration are not implemented yet.

## Requirements

- Python 3.11+
- An OpenAI API key with API billing/credits enabled. A ChatGPT subscription does not include API usage.

## Run locally in WSL

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open the local environment file and replace `your_api_key_here` with your own API key:

```bash
nano .env
```

Save in nano with Ctrl+O, Enter, then Ctrl+X. Keep the key private; never paste it into GitHub, chat messages, screenshots, or browser JavaScript.

Start Violet:

```bash
uvicorn orbit.main:app --reload
```

Open http://127.0.0.1:8000. If the server was already running when you pulled changes, stop it with Ctrl+C and start it again.

## Model configuration

The default model is `gpt-5.5`. You can change `OPENAI_MODEL` in your local `.env` file to another model available to your API project. The backend uses the OpenAI Responses API. See the [official API overview](https://developers.openai.com/api/reference/overview/).

## Voice

The browser microphone feature converts speech to text and sends it to the same AI chat endpoint. Spoken replies use the selected voice installed in the browser/operating system. Voice quality and availability depend on the browser and installed voices. This is not yet low-latency realtime audio.

## Safety and limitations

- Keep the server bound to `127.0.0.1`; do not expose the development server directly to the internet.
- Never commit API keys, passwords, tokens, or private recovery phrases.
- Violet currently answers questions; it cannot operate Windows or Android yet.
- Require explicit confirmation before any future feature sends messages, deletes or modifies files, installs software, spends money, or runs shell commands.
- Chat history is held in the browser page's current session and is not yet persistent memory.

## Roadmap

1. Core interface and local backend.
2. Real AI chat with conversation context.
3. Better natural voice experience / realtime voice.
4. User-controlled persistent memory.
5. Explicitly approved Windows automation.
6. Secure Android integration, notifications and scheduled tasks.
