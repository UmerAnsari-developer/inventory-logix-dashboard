"""Bootstrap must apply the auth SQL (login 2-round-trip schema).

Gap being proven: ``init_schema()`` never executes ``auth_pending_table.sql``
or ``auth_login.sql``, and ``bootstrap_database()`` returns early on an
existing database — so ``auth_pending`` / ``sp_auth_start`` are missing on
every already-provisioned install and login fails with a DB error.
"""
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

AUTH_PENDING_SQL = PROJECT_ROOT / "app" / "database" / "auth_pending_table.sql"
SCHEMA_SQL = PROJECT_ROOT / "app" / "database" / "schema.sql"

TABLE_MARKER = "CREATE TABLE IF NOT EXISTS auth_pending"
FUNCTION_MARKER = "CREATE OR REPLACE FUNCTION sp_auth_start"


class _RecordingCursor:
    """Minimal cursor stand-in that records every executed statement."""

    def __init__(self, statements: list[str]):
        self._statements = statements

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return False

    def execute(self, sql, *args):
        self._statements.append(sql)


class _RecordingConnection:
    """Minimal connection stand-in; no network, no database."""

    def __init__(self):
        self.statements: list[str] = []

    def cursor(self):
        return _RecordingCursor(self.statements)

    def commit(self):
        pass

    def close(self):
        pass


def _first_index(statements: list[str], needle: str) -> int:
    """Index of the first statement containing ``needle``, or -1 if absent."""
    return next((i for i, sql in enumerate(statements) if needle in sql), -1)


def test_init_schema_applies_auth_sql(app, monkeypatch):
    from app.database import connection

    fake = _RecordingConnection()
    monkeypatch.setattr(connection, "_make_conn", lambda params: fake)

    with app.app_context():
        connection.init_schema()

    table_at = _first_index(fake.statements, TABLE_MARKER)
    function_at = _first_index(fake.statements, FUNCTION_MARKER)

    assert table_at != -1, "init_schema() did not execute the auth_pending table SQL"
    assert function_at != -1, "init_schema() did not execute sp_auth_start SQL"
    assert table_at < function_at, (
        "auth_pending table must be created before sp_auth_start references it"
    )


def test_bootstrap_existing_db_repairs_auth_sql(app, monkeypatch):
    from app.database import connection

    fake = _RecordingConnection()
    monkeypatch.setattr(connection, "_make_conn", lambda params: fake)
    monkeypatch.setattr(connection, "_schema_exists", lambda: True)
    monkeypatch.setattr(connection, "_BOOTSTRAPPED", False)

    def _must_not_run(*args, **kwargs):
        raise AssertionError("existing schema: bootstrap must not seed or ETL")

    monkeypatch.setattr(connection, "seed_database", _must_not_run)
    monkeypatch.setattr(connection, "etl_database", _must_not_run)

    with app.app_context():
        connection.bootstrap_database()

    recorded = "\n".join(fake.statements)
    assert TABLE_MARKER in recorded, (
        "bootstrap_database() skipped auth SQL on an existing database"
    )
    assert FUNCTION_MARKER in recorded, (
        "bootstrap_database() skipped sp_auth_start on an existing database"
    )


def test_auth_sql_creates_pgcrypto_extension():
    sql = AUTH_PENDING_SQL.read_text(encoding="utf-8")

    assert "CREATE EXTENSION IF NOT EXISTS pgcrypto" in sql, (
        "auth_pending_table.sql relies on gen_random_uuid() but never ensures "
        "the pgcrypto extension"
    )


def test_schema_creates_job_queue_before_procedures():
    """procedures.sql references job_queue; fresh init_schema must create it first."""
    schema = SCHEMA_SQL.read_text(encoding="utf-8")

    assert "CREATE TABLE IF NOT EXISTS job_queue" in schema, (
        "procedures.sql defines job_queue_* functions, but schema.sql does not "
        "create job_queue; fresh bootstrap rolls back and login stays broken"
    )
