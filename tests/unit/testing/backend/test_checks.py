from testing.backend import checks


def test_health(monkeypatch):
    monkeypatch.setattr(checks, "live", lambda: ({"name": "x"}, {}))
    calls = []
    monkeypatch.setattr(checks.probes, "backend", lambda *args: calls.append(args))
    checks.backend_health()
    checks.backend_api()
    checks.backend_integration()
    assert len(calls) == 3
