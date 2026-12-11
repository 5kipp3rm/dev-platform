import pytest
from testing.mobile import checks


def test_android(monkeypatch):
    monkeypatch.setattr(
        checks,
        "command",
        lambda *args: "List of devices attached\nemulator-5554 device",
    )
    checks.mobile_android()


def test_ios(monkeypatch):
    monkeypatch.setattr(
        checks,
        "command",
        lambda *args: '{"devices":{"runtime":[{"state":"Booted"}]}}',
    )
    checks.mobile_ios()


def test_connectivity_fails_closed():
    with pytest.raises(AssertionError, match="adapter required"):
        checks.mobile_connectivity()
