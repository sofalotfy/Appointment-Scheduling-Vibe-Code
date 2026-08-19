import sqlite3

import pytest

from app import db as db_module


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "test.db"


@pytest.fixture
def db(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.executescript(db_module.SCHEMA)
    yield conn
    conn.close()


@pytest.fixture
def client(db_path, monkeypatch):
    from fastapi.testclient import TestClient

    from app.main import app, get_conn

    monkeypatch.setattr("app.db.init_db", lambda *args, **kwargs: None)

    def override_conn():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.executescript(db_module.SCHEMA)
        try:
            yield conn
        finally:
            conn.close()

    app.dependency_overrides[get_conn] = override_conn
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()