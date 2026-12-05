"""Centralised environment configuration for JARVIS."""

from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_model: str
    tavily_api_key: str
    timezone: str
    host: str
    port: int
    secret_key: str
    database_path: str
    guest_chat_limit: int


def load_settings() -> Settings:
    """Read configuration once when the Flask application starts."""
    try:
        port = int(os.getenv("PORT", os.getenv("JARVIS_PORT", "5000")))
    except ValueError as error:
        raise ValueError("JARVIS_PORT must be a number") from error

    try:
        guest_chat_limit = int(os.getenv("JARVIS_GUEST_CHAT_LIMIT", "10"))
    except ValueError as error:
        raise ValueError("JARVIS_GUEST_CHAT_LIMIT must be a number") from error

    if guest_chat_limit < 0:
        raise ValueError("JARVIS_GUEST_CHAT_LIMIT cannot be negative")

    database_path = os.getenv("JARVIS_DATABASE_PATH", "jarvis.db").strip()
    if not database_path:
        raise ValueError("JARVIS_DATABASE_PATH cannot be empty")

    return Settings(
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
        tavily_api_key=os.getenv("TAVILY_API_KEY", "").strip(),
        timezone=os.getenv("JARVIS_TIMEZONE", "Asia/Kolkata"),
        host=os.getenv("JARVIS_HOST", "0.0.0.0"),
        port=port,
        secret_key=os.getenv("JARVIS_SECRET_KEY", "").strip(),
        database_path=str(Path(database_path)),
        guest_chat_limit=guest_chat_limit,
    )
