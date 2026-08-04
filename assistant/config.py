from __future__ import annotations

import os
import logging
from dataclasses import dataclass
from pathlib import Path


logger = logging.getLogger(__name__)



ROOT_DIR = Path(__file__).resolve().parents[1]
DATABASE_DIR = ROOT_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "memory.db"
SCREENSHOT_DIR = ROOT_DIR / "assets" / "screenshots"


@dataclass(frozen=True)
class Settings:
    ai_provider: str = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-5-haiku-latest"
    wake_word: str = "jarvis"
    voice_rate: int = 175
    voice_volume: float = 1.0


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


def load_settings() -> Settings:
    try:
        # Import lazily so the package can still be inspected without installing deps.
        from dotenv import load_dotenv

        load_dotenv(ROOT_DIR / ".env")
    except Exception:  # pragma: no cover - best-effort warning at runtime
        logger.debug("python-dotenv not available; skipping .env load")

    return Settings(
        ai_provider=os.getenv("AI_PROVIDER", "openai").strip().lower(),
        openai_api_key=os.getenv("OPENAI_API_KEY", "").strip(),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY", "").strip(),
        anthropic_model=os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest").strip(),
        wake_word=os.getenv("JARVIS_WAKE_WORD", "jarvis").strip().lower(),
        voice_rate=_env_int("JARVIS_VOICE_RATE", 175),
        voice_volume=_env_float("JARVIS_VOICE_VOLUME", 1.0),
    )

