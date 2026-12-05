"""Flask application factory."""

import os
import secrets

from flask import Flask

from config import load_settings
from routes.assistant_routes import register_routes
from services.account_store import AccountStore
from services.jarvis_service import JarvisService


def create_app() -> Flask:
    app = Flask(__name__)
    settings = load_settings()
    # A configured key keeps browser sessions valid across restarts. The random
    # fallback is safe for local development but logs everyone out on restart.
    app.secret_key = settings.secret_key or secrets.token_urlsafe(32)
    app.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        # Render serves the public app over HTTPS. Local development stays
        # usable on http://localhost unless explicitly overridden.
        SESSION_COOKIE_SECURE=os.getenv("RENDER") == "true"
        or os.getenv("JARVIS_SECURE_COOKIES") == "true",
    )
    app.config["JARVIS_SETTINGS"] = settings
    jarvis_service = JarvisService(settings)
    account_store = AccountStore(settings.database_path)
    account_store.initialize()
    register_routes(app, jarvis_service, account_store)
    return app
