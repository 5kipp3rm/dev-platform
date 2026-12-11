import pytest
from testing.database import checks


def test_connection(monkeypatch):
    monkeypatch.setattr(checks, "sql", lambda q: "1")
    checks.database_connection()


def test_bad_connection(monkeypatch):
    monkeypatch.setattr(checks, "sql", lambda q: "0")
    with pytest.raises(AssertionError):
        checks.database_connection()


def test_crud(monkeypatch):
    def sql(q):
        assert "CREATE TEMP TABLE" in q and "ROLLBACK" in q
        return "2"

    monkeypatch.setattr(checks, "sql", sql)
    checks.database_crud()
