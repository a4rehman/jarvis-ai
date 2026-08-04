from __future__ import annotations

import logging
from typing import Callable, Optional

from assistant.ai_chat import AIChat
from assistant.automation import Automation
from assistant.commands import CommandRouter
from assistant.config import DATABASE_PATH, Settings
from assistant.memory import MemoryStore
from assistant.utils import EventBus
from assistant.voice import SpeechRecognizer, TextToSpeech
from assistant.wakeword import WakeWordDetector
from assistant.windows_control import WindowsController


logger = logging.getLogger(__name__)


class JarvisAssistant:
    def __init__(self, settings: Settings, confirm: Optional[Callable[[str], bool]] = None) -> None:
        self.settings = settings
        self.events = EventBus()
        self.memory = MemoryStore(DATABASE_PATH)
        self.tts = TextToSpeech(rate=settings.voice_rate, volume=settings.voice_volume)
        self.recognizer = SpeechRecognizer()
        self.wakeword = WakeWordDetector(settings.wake_word)
        self.automation = Automation()
        self.windows = WindowsController(confirm=confirm)
        self.ai_chat = AIChat(settings, self.memory)
        self.router = CommandRouter(self.automation, self.windows, self.ai_chat, self.memory)
        self.continuous_mode = False
        self.listening = False

    def start_listening(self) -> None:
        if self.listening:
            return
        self.listening = True
        self.events.publish("status", "Listening")
        self.recognizer.start_background(self.handle_voice_text)

    def stop_listening(self) -> None:
        self.listening = False
        self.recognizer.stop_background()
        self.events.publish("status", "Idle")

    def push_to_talk(self) -> None:
        self.events.publish("status", "Listening once")
        try:
            text = self.recognizer.listen_once()
        except Exception as exc:
            logger.exception("Push-to-talk failed")
            self.respond(f"I could not listen through the microphone: {exc}", speak=True)
            return
        self.handle_voice_text(text, force=True)

    def handle_voice_text(self, text: str, force: bool = False) -> None:
        self.events.publish("user_text", text)
        if not force and not self.wakeword.is_addressed(text, self.continuous_mode):
            return

        command = self.wakeword.extract_command(text, self.continuous_mode or force)
        if command:
            self.tts.interrupt()
            self.execute_text(command)

    def execute_text(self, text: str) -> str:
        self.events.publish("status", "Thinking")
        result = self.router.handle(text)
        if text.lower() in {"stop speaking", "be quiet", "silence"}:
            self.tts.interrupt()
        self.respond(result.response, speak=True)
        self.events.publish("status", "Listening" if self.listening else "Idle")
        return result.response

    def respond(self, text: str, speak: bool = True) -> None:
        self.events.publish("assistant_text", text)
        if speak and text:
            self.tts.say(text)

    def set_continuous_mode(self, enabled: bool) -> None:
        self.continuous_mode = enabled
        mode = "continuous" if enabled else f"wake word: {self.settings.wake_word}"
        self.events.publish("status", f"Voice mode set to {mode}")

    def shutdown(self) -> None:
        self.stop_listening()
        self.tts.shutdown()
