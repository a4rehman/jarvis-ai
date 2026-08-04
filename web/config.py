from __future__ import annotations

from dataclasses import replace

from assistant.config import Settings, load_settings


def _secret(key: str) -> str | None:
    try:
        import streamlit as st

        return st.secrets.get(key)
    except Exception:
        return None


def resolve_settings() -> Settings:
    """Load settings from Streamlit secrets first, then .env / environment."""
    settings = load_settings()
    mapping = {
        "ai_provider": "AI_PROVIDER",
        "openai_api_key": "OPENAI_API_KEY",
        "openai_model": "OPENAI_MODEL",
        "anthropic_api_key": "ANTHROPIC_API_KEY",
        "anthropic_model": "ANTHROPIC_MODEL",
    }
    for attr, env_key in mapping.items():
        value = _secret(env_key)
        if value not in (None, ""):
            settings = replace(settings, **{attr: str(value).strip()})
    return settings
