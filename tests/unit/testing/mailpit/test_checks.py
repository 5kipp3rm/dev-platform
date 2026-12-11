from testing.mailpit import checks


def test_api(monkeypatch):
    monkeypatch.setattr(checks, "live", lambda: ({}, {}))
    calls = []
    monkeypatch.setattr(checks.probes, "mail", lambda *args: calls.append(args))
    checks.mailpit_api()
    assert calls == [({}, {})]
