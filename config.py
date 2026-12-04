"""Centralised environment configuration for JARVIS."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_model: str
    tavily_api_key: str
    timezone: str
    host: str
    port: int


def load_settings() -> Settings:
    """Read configuration once when the Flask application starts."""
    try:
        port = int(os.getenv("PORT", os.getenv("JARVIS_PORT", "5000")))
    except ValueError as error:
        raise ValueError("JARVIS_PORT must be a number") from error

    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
        tavily_api_key=os.getenv("TAVILY_API_KEY", "").strip(),
        timezone=os.getenv("JARVIS_TIMEZONE", "Asia/Kolkata"),
        host=os.getenv("JARVIS_HOST", "0.0.0.0"),
        port=port,
    )
