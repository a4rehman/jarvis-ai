from __future__ import annotations

import logging
import queue
import threading
from dataclasses import dataclass
from typing import Callable, Optional

pyttsx3 = None
sr = None


logger = logging.getLogger(__name__)


@dataclass
class VoiceConfig:
    energy_threshold: int = 300
    pause_threshold: float = 0.8
    phrase_time_limit: int = 8
    timeout: int = 5
    language: str = "en-US"


class SpeechRecognizer:
    def __init__(self, config: Optional[VoiceConfig] = None) -> None:
        self.config = config or VoiceConfig()
        global sr
        try:
            if sr is None:
                import speech_recognition as _sr

                sr = _sr
        except Exception as exc:
            raise RuntimeError("speech_recognition is required for SpeechRecognizer but is not installed") from exc

        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = self.config.energy_threshold
        self.recognizer.pause_threshold = self.config.pause_threshold
        self._microphone: Optional[sr.Microphone] = None
        self._stop_event = threading.Event()

    def calibrate(self, duration: float = 1.0) -> None:
        with sr.Microphone() as source:
            logger.info("Calibrating microphone for ambient noise")
            self.recognizer.adjust_for_ambient_noise(source, duration=duration)

    def listen_once(self) -> str:
        with sr.Microphone() as source:
            logger.info("Listening for speech")
            audio = self.recognizer.listen(
                source,
                timeout=self.config.timeout,
                phrase_time_limit=self.config.phrase_time_limit,
            )
        try:
            return self.recognizer.recognize_google(audio, language=self.config.language)
        except sr.UnknownValueError:
            return ""
        except sr.RequestError as exc:
            logger.exception("Speech recognition request failed")
            raise RuntimeError(f"Speech recognition service failed: {exc}") from exc

    def start_background(self, on_text: Callable[[str], None]) -> None:
        self._stop_event.clear()

        def worker() -> None:
            try:
                self.calibrate()
            except Exception:
                logger.exception("Microphone calibration failed")
            while not self._stop_event.is_set():
                try:
                    text = self.listen_once()
                except sr.WaitTimeoutError:
                    continue
                except Exception:
                    logger.exception("Listening loop failed")
                    continue
                if text:
                    on_text(text)

        threading.Thread(target=worker, name="speech-listener", daemon=True).start()

    def stop_background(self) -> None:
        self._stop_event.set()


class TextToSpeech:
    def __init__(self, rate: int = 175, volume: float = 1.0) -> None:
        global pyttsx3
        try:
            if pyttsx3 is None:
                import pyttsx3 as _pyttsx3

                pyttsx3 = _pyttsx3
        except Exception as exc:
            raise RuntimeError("pyttsx3 is required for TextToSpeech but is not installed") from exc

        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", rate)
        self.engine.setProperty("volume", max(0.0, min(1.0, volume)))
        self._queue: queue.Queue[Optional[str]] = queue.Queue()
        self._lock = threading.Lock()
        self._worker = threading.Thread(target=self._run, name="tts-worker", daemon=True)
        self._worker.start()

    def list_voices(self) -> list[dict[str, str]]:
        voices = self.engine.getProperty("voices") or []
        return [{"id": voice.id, "name": voice.name} for voice in voices]

    def set_voice(self, voice_id: str) -> None:
        with self._lock:
            self.engine.setProperty("voice", voice_id)

    def set_rate(self, rate: int) -> None:
        with self._lock:
            self.engine.setProperty("rate", rate)

    def say(self, text: str) -> None:
        self._queue.put(text)

    def interrupt(self) -> None:
        with self._lock:
            self.engine.stop()
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
            except queue.Empty:
                break

    def shutdown(self) -> None:
        self._queue.put(None)

    def _run(self) -> None:
        while True:
            text = self._queue.get()
            if text is None:
                return
            with self._lock:
                self.engine.say(text)
                self.engine.runAndWait()

