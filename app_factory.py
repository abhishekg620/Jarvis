"""Flask application factory."""

from flask import Flask

from config import load_settings
from routes.assistant_routes import register_routes
from services.jarvis_service import JarvisService


def create_app() -> Flask:
    app = Flask(__name__)
    settings = load_settings()
    app.config["JARVIS_SETTINGS"] = settings
    jarvis_service = JarvisService(settings)
    register_routes(app, jarvis_service)
    return app
