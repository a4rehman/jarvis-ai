from __future__ import annotations

import logging
import sys
from dataclasses import replace
from typing import Iterator, Optional

from assistant.ai_chat import AIChat
from assistant.automation import Automation
from assistant.commands import CommandRouter
from assistant.config import DATABASE_PATH, Settings
from assistant.memory import MemoryStore
from assistant.utils import normalize_text

logger = logging.getLogger(__name__)


class WebJarvis:
    """Web-friendly Jarvis core.

    Always provides AI chat with SQLite memory. On a Windows machine it also
    exposes the local desktop command router (open apps, system control, ...).
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.memory = MemoryStore(DATABASE_PATH)
        self.ai_chat = AIChat(settings, self.memory)
        self.local_router: Optional[CommandRouter] = None
        self.local_available = False
        if sys.platform == "win32":
            self._try_local()

    def _try_local(self) -> None:
        try:
            from assistant.windows_control import WindowsController

            self.local_router = CommandRouter(Automation(), WindowsController(), self.ai_chat, self.memory)
            self.local_available = True
        except Exception:
            logger.exception("Desktop integration unavailable in this environment")

    def configure(self, provider: str, openai_key: str, anthropic_key: str, model: str) -> None:
        provider = provider if provider in {"openai", "anthropic"} else "openai"
        settings = replace(
            self.settings,
            ai_provider=provider,
            openai_api_key=openai_key or self.settings.openai_api_key,
            anthropic_api_key=anthropic_key or self.settings.anthropic_api_key,
            openai_model=model if provider == "openai" else self.settings.openai_model,
            anthropic_model=model if provider == "anthropic" else self.settings.anthropic_model,
        )
        self.settings = settings
        self.ai_chat = AIChat(settings, self.memory)
        if self.local_router is not None:
            self.local_router.ai_chat = self.ai_chat

    def process(self, text: str, allow_local: bool = False) -> tuple[Optional[str], str]:
        """Returns (local_response, ai_text). ai_text is empty when handled locally."""
        command = normalize_text(text)
        if not command:
            return "I did not catch that.", ""
        if allow_local and self.local_router is not None:
            result = self.local_router.handle_local(command)
            if result is not None:
                return result.response, ""
        return None, command

    def stream_reply(self, text: str) -> Iterator[str]:
        yield from self.ai_chat.reply_stream(text)

    def reset_conversation(self) -> None:
        self.memory.clear_messages()
        self.memory.clear_logs()
