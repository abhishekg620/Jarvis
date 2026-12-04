"""Development entry point and production Gunicorn target."""

from app_factory import create_app


app = create_app()


if __name__ == "__main__":
    settings = app.config["JARVIS_SETTINGS"]
    app.run(host=settings.host, port=settings.port)
