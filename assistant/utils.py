from __future__ import annotations

import logging
import queue
import re
import threading
from pathlib import Path
from typing import Callable, Optional


def setup_logging(log_file: Path) -> None:
    log_file.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def normalize_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def strip_wake_word(text: str, wake_word: str) -> str:
    normalized = normalize_text(text)
    if normalized.startswith(wake_word):
        return normalized[len(wake_word) :].strip(" ,.")
    return normalized


class EventBus:
    """Tiny thread-safe event bus for GUI updates without coupling modules."""

    def __init__(self) -> None:
        self._queue: queue.Queue[tuple[str, object]] = queue.Queue()

    def publish(self, event_name: str, payload: object = None) -> None:
        self._queue.put((event_name, payload))

    def drain(self, handler: Callable[[str, object], None], limit: int = 100) -> None:
        for _ in range(limit):
            try:
                event_name, payload = self._queue.get_nowait()
            except queue.Empty:
                return
            handler(event_name, payload)


class StoppableThread:
    def __init__(self, target: Callable[[threading.Event], None], name: Optional[str] = None) -> None:
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=target, args=(self.stop_event,), name=name, daemon=True)

    def start(self) -> None:
        if not self.thread.is_alive():
            self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()

