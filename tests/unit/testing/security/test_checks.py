import pytest
from testing.security import checks


def test_public_port_rejected(monkeypatch, tmp_path):
    monkeypatch.setattr(checks, "live", lambda: ({}, {}))
    monkeypatch.setattr(checks, "ROOT", tmp_path)
    p = tmp_path / "infrastructure/compose/compose.json"
    p.parent.mkdir(parents=True)
    p.write_text('{"services":{"app":{"ports":["0.0.0.0:80:80"]}}}')
    with pytest.raises(AssertionError):
        checks.security_check()
    p.write_text('{"services":{"app":{"ports":["127.0.0.1:80:80"]}}}')
    checks.security_check()
