from __future__ import annotations

from assistant.utils import normalize_text, strip_wake_word


class WakeWordDetector:
    def __init__(self, wake_word: str = "jarvis") -> None:
        self.wake_word = normalize_text(wake_word)

    def is_addressed(self, text: str, continuous_mode: bool = False) -> bool:
        normalized = normalize_text(text)
        return continuous_mode or normalized.startswith(self.wake_word)

    def extract_command(self, text: str, continuous_mode: bool = False) -> str:
        if continuous_mode:
            return normalize_text(text)
        return strip_wake_word(text, self.wake_word)

