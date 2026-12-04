# JARVIS AI

A voice-enabled Flask assistant with command-specific operations, live search, and a local Ollama fallback.

## Project structure

```text
Jarvis/
├── main.py                         # Development entry point / Gunicorn target
├── app_factory.py                  # Creates the Flask application
├── config.py                       # Environment configuration
├── routes/
│   └── assistant_routes.py          # Browser and /ask API routes
├── operations/                     # One file per deterministic command type
│   ├── datetime_operation.py        # Current date and time
│   ├── greeting_operation.py        # Greeting response
│   └── help_operation.py            # Supported-command response
├── services/
│   ├── command_router.py            # Picks the matching operation
│   ├── search_service.py            # Tavily live search
│   ├── ai_service.py                # Ollama fallback
│   └── jarvis_service.py            # Request orchestration
├── Dockerfile                       # Production application image
├── docker-compose.yml               # JARVIS + Ollama + HTTPS proxy
└── Caddyfile                        # Automatic HTTPS configuration
```

## How a command is handled

```text
Question → command_router → matching operation → fixed operation response
                         └→ no match → live search if needed → Ollama response
```

For example, `Hey Jarvis, time kya hua hai?` is handled by `operations/datetime_operation.py`. A question such as `Python kya hai?` goes to `services/ai_service.py`.

## Add a new operation

1. Create a file in `operations/`, for example `weather_operation.py`.
2. Implement `can_handle(question)` and `execute(question)` using `operations/base.py`.
3. Add the new operation to the list in `services/command_router.py`.

This keeps the response and logic for each supported command separate from the AI fallback.

## Run locally

1. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

2. Start Ollama and download the model:

   ```powershell
   ollama pull qwen2.5:1.5b
   ```

3. Start JARVIS:

   ```powershell
   python main.py
   ```

4. Open `http://localhost:5000` in Chrome or Edge and allow microphone access.

## Use from a phone on the same Wi-Fi

1. Keep the computer and phone on the same Wi-Fi network.
2. Start JARVIS with `python main.py`.
3. Run `ipconfig` on the computer and copy the Wi-Fi IPv4 address, for example `192.168.1.12`.
4. On the phone, open `http://192.168.1.12:5000`.

Text chat works over this address. Mobile browser microphone access needs HTTPS, so use the production deployment below for “Hey Jarvis” voice control.

## Production deployment: VPS + domain

This deployment keeps the current local Ollama model architecture. You need:

- A Linux VPS with Docker Compose installed; start with at least 8 GB RAM for a dependable Ollama setup.
- A domain or subdomain, for example `jarvis.example.com`.
- DNS `A` record pointing that domain to the VPS public IP.
- Firewall and cloud security rules allowing inbound TCP ports `80` and `443`.

### Deploy

1. Copy the project to the VPS:

   ```bash
   git clone <your-private-repository-url> jarvis
   cd jarvis
   ```

2. Create private environment settings:

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set `JARVIS_DOMAIN` to the real domain. Add `TAVILY_API_KEY` only if live web search is required. Never commit `.env`.

3. Start the app, AI model server, and automatic HTTPS proxy:

   ```bash
   docker compose up -d --build
   ```

4. Download the model into the persistent Ollama volume:

   ```bash
   docker compose exec ollama ollama pull qwen2.5:1.5b
   ```

5. Check that JARVIS is online:

   ```bash
   curl https://jarvis.example.com/health
   ```

Open `https://jarvis.example.com` on desktop or mobile. Caddy obtains and renews the HTTPS certificate once the domain DNS and ports are configured.

## Production notes

- Do not publish a raw Ollama or Flask port; only Caddy exposes ports `80` and `443`.
- Keep the server, Ollama volume, and Docker images updated.
- Add authentication and rate limiting before sharing a public JARVIS URL. Otherwise, anyone who knows the URL can consume your AI and search API resources.
- Browser wake-word recognition works only while the web page is open. True background wake-word behavior requires a native Android/iOS app.
