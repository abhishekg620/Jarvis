# JARVIS AI

Voice-enabled Flask assistant with separate command operations, Tavily live search, and OpenAI cloud AI responses. No local Ollama installation is required.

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
│   ├── ai_service.py                # OpenAI fallback
│   └── jarvis_service.py            # Request orchestration
├── Dockerfile                       # Optional self-hosting image
└── docker-compose.yml               # Optional HTTPS self-hosting stack
```

## Command flow

```text
Question → command_router → matching operation → fixed response
                         └→ no match → live search if needed → OpenAI response
```

For example, `Hey Jarvis, time kya hua hai?` is handled by `operations/datetime_operation.py`. A normal question such as `Python kya hai?` is answered through `services/ai_service.py`.

## Add a new operation

1. Create a file in `operations/`, for example `weather_operation.py`.
2. Implement `can_handle(question)` and `execute(question)` using `operations/base.py`.
3. Register the operation in `services/command_router.py`.

## Run locally

1. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

2. Set an API key for the current PowerShell session. Do not commit the key:

   ```powershell
   $env:OPENAI_API_KEY="your_api_key"
   ```

3. Start JARVIS:

   ```powershell
   python main.py
   ```

4. Open `http://localhost:5000` in Chrome or Edge and allow microphone access.

## Install as an app

After deploying over HTTPS, open the JARVIS site in Chrome or Edge. Use the **Install app** button when it appears, or select **Install app** from the browser menu. JARVIS will then open from its own icon in a standalone app window. The interface loads offline after its first visit, while AI replies and voice recognition still require an internet connection.

## Deploy on Render

Before deploying, create an OpenAI API key in the OpenAI developer platform. Keep it private: it belongs only in Render's environment-variable screen, never in source code or GitHub.

1. In Render, click **New +** → **Web Service**.
2. Connect GitHub and select this repository.
3. Use these service settings:

   | Render field | Value |
   | --- | --- |
   | Language | `Python 3` |
   | Branch | `main` |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `gunicorn --workers 1 --threads 4 --bind 0.0.0.0:$PORT main:app` |
   | Health Check Path | `/health` |

4. In **Environment Variables**, add:

   | Key | Value |
   | --- | --- |
   | `OPENAI_API_KEY` | Your secret API key |
   | `OPENAI_MODEL` | `gpt-6-luna` |
   | `JARVIS_TIMEZONE` | `Asia/Kolkata` |
   | `TAVILY_API_KEY` | Optional; enables live weather/news/search |
| `JARVIS_SECRET_KEY` | A long random value; keeps account sessions valid after a restart |
| `JARVIS_DATABASE_PATH` | `/var/data/jarvis.db` when using a Render persistent disk; defaults to `jarvis.db` locally |
| `JARVIS_SECURE_COOKIES` | Set to `true` if your production host does not set Render's `RENDER=true` variable |
| `JARVIS_GUEST_CHAT_LIMIT` | Optional; defaults to `10` free guest chats |

5. Click **Create Web Service**.
6. When the deploy status becomes **Live**, open the generated `https://...onrender.com` URL. HTTPS enables mobile microphone access.

After every local code change, update the deployment with:

```powershell
git add .
git commit -m "Describe the change"
git push
```

## Production notes

- Set an API usage/spend limit before publishing the link widely.
- Add login and rate limiting before sharing a public JARVIS URL.
- Guests can ask 10 questions before they must create an account or log in. Accounts and guest counters use SQLite. Render's free service has no persistent disk, so attach a persistent disk or use an external database before relying on accounts in production.
- JARVIS replies in the same language as the latest question. For voice input, select Hindi, Marathi, or English before speaking; typed questions can use any language supported by the AI model.
- The built-in **Energetic assistant** voice uses the browser's available Hindi, Marathi, or English voice and increases its pace slightly. The exact voice depends on the phone or browser.
- **Armor Mission Mode** starts an original high-tech armored-hero role-play. It keeps the last six exchanges only for the current browser session and uses the same guest-chat limit as normal chat.
- Browser wake-word recognition works while the web page is open. True background wake-word behavior needs a native Android/iOS app.
- `docker-compose.yml` is optional for self-hosting. It uses OpenAI; it does not run Ollama.
