from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Sequence


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(tzinfo=None).isoformat()


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


class MemoryStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS command_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    command TEXT NOT NULL,
                    response TEXT NOT NULL,
                    success INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    due_at TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );
                """
            )

    def add_message(self, role: str, content: str) -> None:
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO messages(role, content, created_at) VALUES (?, ?, ?)",
                (role, content, _now_iso()),
            )

    def recent_messages(self, limit: int = 12) -> list[ChatMessage]:
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [ChatMessage(row["role"], row["content"]) for row in reversed(rows)]

    def log_command(self, command: str, response: str, success: bool) -> None:
        with self.connect() as connection:
            connection.execute(
                "INSERT INTO command_logs(command, response, success, created_at) VALUES (?, ?, ?, ?)",
                (command, response, int(success), _now_iso()),
            )

    def recent_logs(self, limit: int = 50) -> Sequence[sqlite3.Row]:
        with self.connect() as connection:
            return connection.execute(
                "SELECT command, response, success, created_at FROM command_logs ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()

    def clear_messages(self) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM messages")

    def clear_logs(self) -> None:
        with self.connect() as connection:
            connection.execute("DELETE FROM command_logs")

    def counts(self) -> dict[str, int]:
        with self.connect() as connection:
            messages = connection.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            logs = connection.execute("SELECT COUNT(*) FROM command_logs").fetchone()[0]
        return {"messages": messages, "commands": logs}

