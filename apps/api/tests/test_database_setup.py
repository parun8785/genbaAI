from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apps.api import database


class FakeCursor:
    def __init__(self):
        self.commands = []

    def execute(self, statement):
        self.commands.append(statement)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


class FakeConn:
    def __init__(self):
        self.cursor_obj = FakeCursor()

    def cursor(self):
        return self.cursor_obj

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def test_get_database_config_prefers_explicit_url(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgresql://app:secret@db:5432/appdb")
    config = database.get_database_config()
    assert config["conninfo"] == "postgresql://app:secret@db:5432/appdb"


def test_run_migrations_executes_all_sql_files(monkeypatch, tmp_path):
    migration_file = tmp_path / "001_init.sql"
    migration_file.write_text("CREATE TABLE demo(id INT);", encoding="utf-8")

    monkeypatch.setattr(database.psycopg, "connect", lambda **kwargs: FakeConn())
    executed = database.run_migrations(str(migration_file))

    assert executed == [migration_file]


def test_seed_initial_data_creates_demo_records(monkeypatch):
    created = []

    monkeypatch.setattr(database, "create_user", lambda **kwargs: {"id": 1, **kwargs})
    monkeypatch.setattr(database, "create_site", lambda **kwargs: {"id": 10, **kwargs})
    monkeypatch.setattr(database, "create_daily_report", lambda **kwargs: {"id": 20, **kwargs})

    result = database.seed_initial_data()

    assert result["users"] == 1
    assert result["sites"] == 1
    assert result["daily_reports"] == 1


def test_get_database_config_builds_from_parts(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("DB_HOST", "db.internal")
    monkeypatch.setenv("DB_PORT", "5433")
    monkeypatch.setenv("DB_NAME", "fieldai")
    monkeypatch.setenv("DB_USER", "fielduser")
    monkeypatch.setenv("DB_PASSWORD", "secret")

    config = database.get_database_config()

    assert config["conninfo"] == "postgresql://fielduser:secret@db.internal:5433/fieldai"
