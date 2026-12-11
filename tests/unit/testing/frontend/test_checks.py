from testing.frontend import checks


def test_http(monkeypatch):
    monkeypatch.setattr(checks, "live", lambda: ({}, {}))
    calls = []
    monkeypatch.setattr(checks.probes, "frontend", lambda *args: calls.append(args))
    checks.frontend_integration()
    assert calls == [({}, {})]
