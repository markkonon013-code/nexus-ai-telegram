from app.database import db as database_module
from app.database.db import Database


class FakeCursor:
    def __init__(self, rows=None, row=None):
        self._rows = rows or []
        self._row = row

    def fetchall(self):
        return self._rows

    def fetchone(self):
        return self._row


class FakeConnection:
    def __init__(self):
        self.executed = []

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def execute(self, statement, params=None):
        self.executed.append((statement, params))
        if "SELECT role, content FROM messages" in statement:
            return FakeCursor(
                rows=[
                    {"role": "assistant", "content": "Ответ"},
                    {"role": "user", "content": "Вопрос"},
                ]
            )
        if "SELECT content FROM memories" in statement:
            return FakeCursor(row={"content": "Пользовательская заметка"})
        return FakeCursor()


def make_database(monkeypatch, dsn="postgresql://user:pass@localhost/nexus"):
    connection = FakeConnection()
    connect_calls = []

    def fake_connect(location, row_factory=None):
        connect_calls.append((location, row_factory))
        return connection

    monkeypatch.setattr(database_module.psycopg, "connect", fake_connect)
    db = Database(dsn)
    return db, connection, connect_calls


def test_postgres_initializes_schema(monkeypatch):
    db, connection, connect_calls = make_database(monkeypatch)

    assert db.is_postgres is True
    assert db._placeholder == "%s"
    assert len(connect_calls) == 1
    sql = "\n".join(statement for statement, _ in connection.executed)
    assert "BIGSERIAL PRIMARY KEY" in sql
    assert "CREATE INDEX IF NOT EXISTS" in sql
    assert "CREATE TABLE IF NOT EXISTS memories" in sql


def test_postgres_history_queries_use_psycopg_placeholders(monkeypatch):
    db, connection, _ = make_database(monkeypatch)

    db.add_message(42, "user", "Вопрос")
    history = db.get_history(42, limit=8)
    db.clear_history(42)

    assert history == [
        {"role": "user", "content": "Вопрос"},
        {"role": "assistant", "content": "Ответ"},
    ]
    insert_sql, insert_params = connection.executed[-3]
    select_sql, select_params = connection.executed[-2]
    delete_sql, delete_params = connection.executed[-1]
    assert "%s" in insert_sql and insert_params == (42, "user", "Вопрос")
    assert "%s" in select_sql and select_params == (42, 8)
    assert "%s" in delete_sql and delete_params == (42,)


def test_postgres_memory_queries_and_upsert(monkeypatch):
    db, connection, _ = make_database(monkeypatch)

    db.set_memory(42, "Пользовательская заметка")
    assert db.get_memory(42) == "Пользовательская заметка"
    db.clear_memory(42)

    upsert_sql, upsert_params = connection.executed[-3]
    select_sql, select_params = connection.executed[-2]
    delete_sql, delete_params = connection.executed[-1]
    assert "ON CONFLICT(user_id) DO UPDATE" in upsert_sql
    assert "%s" in upsert_sql and upsert_params == (42, "Пользовательская заметка")
    assert "%s" in select_sql and select_params == (42,)
    assert "%s" in delete_sql and delete_params == (42,)


def test_postgres_scheme_alias_is_recognized(monkeypatch):
    db, _, _ = make_database(monkeypatch, "postgres://user:pass@localhost/nexus")
    assert db.is_postgres is True
