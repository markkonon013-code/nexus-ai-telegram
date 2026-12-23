import sqlite3
from pathlib import Path
from typing import Any

import psycopg
from psycopg.rows import dict_row


class Database:
    def __init__(self, location: str) -> None:
        self.location = location
        self.is_postgres = location.startswith(("postgres://", "postgresql://"))
        if not self.is_postgres:
            Path(location).parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def _connect(self):
        if self.is_postgres:
            return psycopg.connect(self.location, row_factory=dict_row)
        connection = sqlite3.connect(self.location)
        connection.row_factory = sqlite3.Row
        return connection

    @property
    def _placeholder(self) -> str:
        return "%s" if self.is_postgres else "?"

    def initialize(self) -> None:
        if self.is_postgres:
            statements = [
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id BIGSERIAL PRIMARY KEY,
                    user_id BIGINT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """,
                """
                CREATE INDEX IF NOT EXISTS idx_messages_user_id_id
                    ON messages(user_id, id)
                """,
                """
                CREATE TABLE IF NOT EXISTS memories (
                    user_id BIGINT PRIMARY KEY,
                    content TEXT NOT NULL DEFAULT '',
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """,
            ]
            with self._connect() as connection:
                for statement in statements:
                    connection.execute(statement)
            return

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
                f"INSERT INTO messages(user_id, role, content) VALUES ({self._placeholder}, {self._placeholder}, {self._placeholder})",
                (user_id, role, content),
            )

    def get_history(self, user_id: int, limit: int = 16) -> list[dict[str, str]]:
        with self._connect() as connection:
            rows = connection.execute(
                f"""
                SELECT role, content FROM messages
                WHERE user_id = {self._placeholder} ORDER BY id DESC LIMIT {self._placeholder}
                """,
                (user_id, limit),
            ).fetchall()
        return [{"role": row["role"], "content": row["content"]} for row in reversed(rows)]

    def clear_history(self, user_id: int) -> None:
        with self._connect() as connection:
            connection.execute(
                f"DELETE FROM messages WHERE user_id = {self._placeholder}", (user_id,)
            )

    def set_memory(self, user_id: int, content: str) -> None:
        with self._connect() as connection:
            connection.execute(
                f"""
                INSERT INTO memories(user_id, content) VALUES ({self._placeholder}, {self._placeholder})
                ON CONFLICT(user_id) DO UPDATE SET
                    content = excluded.content,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (user_id, content),
            )

    def get_memory(self, user_id: int) -> str:
        with self._connect() as connection:
            row = connection.execute(
                f"SELECT content FROM memories WHERE user_id = {self._placeholder}",
                (user_id,),
            ).fetchone()
        return row["content"] if row else ""

    def clear_memory(self, user_id: int) -> None:
        with self._connect() as connection:
            connection.execute(
                f"DELETE FROM memories WHERE user_id = {self._placeholder}", (user_id,)
            )
