from app.database.db import Database


def test_history_is_saved_and_cleared(tmp_path):
    db = Database(str(tmp_path / "test.sqlite3"))
    db.add_message(123, "user", "Привет")
    db.add_message(123, "assistant", "Здравствуйте")

    assert db.get_history(123) == [
        {"role": "user", "content": "Привет"},
        {"role": "assistant", "content": "Здравствуйте"},
    ]

    db.clear_history(123)
    assert db.get_history(123) == []


def test_memory_is_separate_from_history(tmp_path):
    db = Database(str(tmp_path / "test.sqlite3"))
    db.set_memory(123, "Любит краткие ответы")
    db.add_message(123, "user", "Привет")
    db.clear_history(123)

    assert db.get_memory(123) == "Любит краткие ответы"
    assert db.get_history(123) == []


def test_memory_can_be_cleared(tmp_path):
    db = Database(str(tmp_path / "test.sqlite3"))
    db.set_memory(123, "Заметка")
    db.clear_memory(123)

    assert db.get_memory(123) == ""
