# Security

- Keep the first server bound to `127.0.0.1` unless you are deliberately testing on a trusted local network.
- Do not port-forward this development server or expose it directly to the internet.
- Do not commit `.env` files, API keys, access tokens, passwords, or wallet recovery phrases.
- Treat voice input and AI-generated instructions as untrusted input.
- Require explicit confirmation before sending communications, deleting or changing files, installing software, making purchases, or executing arbitrary commands.
- Add authentication and encrypted transport before remote phone-to-PC access.
