from __future__ import annotations

import logging
from typing import Iterator, Protocol

from assistant.config import Settings
from assistant.memory import MemoryStore


logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are Jarvis, a friendly, fast, intelligent Windows voice assistant. "
    "Keep answers concise when spoken aloud, but be useful and practical. "
    "Ask a short follow-up only when needed."
)


class ChatClient(Protocol):
    def reply(self, user_text: str) -> str:
        ...


class AIChat:
    def __init__(self, settings: Settings, memory: MemoryStore) -> None:
        self.settings = settings
        self.memory = memory

    def reply(self, user_text: str) -> str:
        provider = self.settings.ai_provider
        try:
            if provider == "anthropic":
                return self._anthropic_reply(user_text)
            return self._openai_reply(user_text)
        except Exception:
            logger.exception("AI chat failed")
            return "I could not reach the AI service right now. Please check your API key and internet connection."

    def reply_stream(self, user_text: str) -> Iterator[str]:
        provider = self.settings.ai_provider
        if provider == "anthropic":
            yield from self._anthropic_stream(user_text)
        else:
            yield from self._openai_stream(user_text)

    def _conversation(self, user_text: str) -> list[dict[str, str]]:
        history = [{"role": message.role, "content": message.content} for message in self.memory.recent_messages()]
        return [{"role": "system", "content": SYSTEM_PROMPT}, *history, {"role": "user", "content": user_text}]

    def _openai_reply(self, user_text: str) -> str:
        if not self.settings.openai_api_key:
            return "OpenAI is not configured yet. Add your OPENAI_API_KEY to the .env file."

        from openai import OpenAI

        client = OpenAI(api_key=self.settings.openai_api_key)
        response = client.chat.completions.create(
            model=self.settings.openai_model,
            messages=self._conversation(user_text),
            temperature=0.6,
        )
        answer = response.choices[0].message.content or ""
        self._remember(user_text, answer)
        return answer.strip()

    def _anthropic_reply(self, user_text: str) -> str:
        if not self.settings.anthropic_api_key:
            return "Claude is not configured yet. Add your ANTHROPIC_API_KEY to the .env file."

        from anthropic import Anthropic

        history = [message for message in self.memory.recent_messages() if message.role in {"user", "assistant"}]
        messages = [{"role": message.role, "content": message.content} for message in history]
        messages.append({"role": "user", "content": user_text})

        client = Anthropic(api_key=self.settings.anthropic_api_key)
        response = client.messages.create(
            model=self.settings.anthropic_model,
            system=SYSTEM_PROMPT,
            messages=messages,
            max_tokens=700,
            temperature=0.6,
        )
        answer = "".join(block.text for block in response.content if getattr(block, "type", "") == "text")
        self._remember(user_text, answer)
        return answer.strip()

    def _remember(self, user_text: str, answer: str) -> None:
        self.memory.add_message("user", user_text)
        self.memory.add_message("assistant", answer)

    def _openai_stream(self, user_text: str) -> Iterator[str]:
        if not self.settings.openai_api_key:
            yield "OpenAI is not configured yet. Add your OPENAI_API_KEY to the .env file."
            return
        try:
            from openai import OpenAI

            client = OpenAI(api_key=self.settings.openai_api_key)
            stream = client.chat.completions.create(
                model=self.settings.openai_model,
                messages=self._conversation(user_text),
                temperature=0.6,
                stream=True,
            )
            parts: list[str] = []
            for chunk in stream:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta.content
                if delta:
                    parts.append(delta)
                    yield delta
            self._remember(user_text, "".join(parts))
        except Exception:
            logger.exception("OpenAI streaming failed")
            yield "I could not reach OpenAI right now. Please check your API key and internet connection."

    def _anthropic_stream(self, user_text: str) -> Iterator[str]:
        if not self.settings.anthropic_api_key:
            yield "Claude is not configured yet. Add your ANTHROPIC_API_KEY to the .env file."
            return
        try:
            from anthropic import Anthropic

            history = [message for message in self.memory.recent_messages() if message.role in {"user", "assistant"}]
            messages = [{"role": message.role, "content": message.content} for message in history]
            messages.append({"role": "user", "content": user_text})

            client = Anthropic(api_key=self.settings.anthropic_api_key)
            parts: list[str] = []
            with client.messages.stream(
                model=self.settings.anthropic_model,
                system=SYSTEM_PROMPT,
                messages=messages,
                max_tokens=700,
                temperature=0.6,
            ) as stream:
                for text in stream.text_stream:
                    parts.append(text)
                    yield text
            self._remember(user_text, "".join(parts))
        except Exception:
            logger.exception("Anthropic streaming failed")
            yield "I could not reach Claude right now. Please check your API key and internet connection."

