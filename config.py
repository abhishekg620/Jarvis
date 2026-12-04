"""Centralised environment configuration for JARVIS."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    ollama_model: str
    ollama_url: str
    tavily_api_key: str
    timezone: str
    host: str
    port: int


def load_settings() -> Settings:
    """Read configuration once when the Flask application starts."""
    try:
        port = int(os.getenv("JARVIS_PORT", "5000"))
    except ValueError as error:
        raise ValueError("JARVIS_PORT must be a number") from error

    return Settings(
        ollama_model=os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b"),
        ollama_url=os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat"),
        tavily_api_key=os.getenv("TAVILY_API_KEY", "").strip(),
        timezone=os.getenv("JARVIS_TIMEZONE", "Asia/Kolkata"),
        host=os.getenv("JARVIS_HOST", "0.0.0.0"),
        port=port,
    )
