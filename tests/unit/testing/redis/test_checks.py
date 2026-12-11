import pytest
from testing.redis import checks


def test_ping(monkeypatch):
    monkeypatch.setattr(checks, "exec_service", lambda *args: "PONG")
    checks.redis_connection()


def test_wrong_ping(monkeypatch):
    monkeypatch.setattr(checks, "exec_service", lambda *args: "bad")
    with pytest.raises(AssertionError):
        checks.redis_connection()


def test_cleanup_on_failure(monkeypatch):
    calls = []

    def execute(*args):
        calls.append(args)
        return "OK" if args[2] == "SET" else "bad"

    monkeypatch.setattr(checks, "exec_service", execute)
    with pytest.raises(AssertionError):
        checks.redis_operations()
    assert calls[-1][2] == "DEL"
