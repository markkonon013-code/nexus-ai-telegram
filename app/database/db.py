import sqlite3
from pathlib import Path
from typing import Any


class Database:
    def __init__(self, path: str) -> None:
        self.path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                PRAGMA journal_mode=WAL;
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                CREATE INDEX IF NOT EXISTS idx_messages_user_id_id
                    ON messages(user_id, id);
                CREATE TABLE IF NOT EXISTS memories (
                    user_id INTEGER PRIMARY KEY,
                    content TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )

    def add_message(self, user_id: int, role: str, content: str) -> None:
        with self._connect() as connection:
            connection.execute(
                "INSERT INTO messages(user_id, role, content) VALUES (?, ?, ?)",
                (user_id, role, content),
            )

    def get_history(self, user_id: int, limit: int = 16) -> list[dict[str, str]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT role, content FROM messages
                WHERE user_id = ? ORDER BY id DESC LIMIT ?
                """,
                (user_id, limit),
            ).fetchall()
        return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]

    def clear_history(self, user_id: int) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM messages WHERE user_id = ?", (user_id,))

    def set_memory(self, user_id: int, content: str) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO memories(user_id, content) VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    content = excluded.content,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (user_id, content),
            )

    def get_memory(self, user_id: int) -> str:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT content FROM memories WHERE user_id = ?", (user_id,)
            ).fetchone()
        return row["content"] if row else ""

    def clear_memory(self, user_id: int) -> None:
        with self._connect() as connection:
            connection.execute("DELETE FROM memories WHERE user_id = ?", (user_id,))
