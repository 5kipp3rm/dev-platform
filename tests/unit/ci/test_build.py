import json

from .test_checks import load


def test_selected_builds(tmp_path):
    c = {"name": "demo", "backend": "go", "frontend": "none", "mobile": "none"}
    (tmp_path / "project.json").write_text(json.dumps(c))
    calls = []
    load("build").main(tmp_path, lambda args, **kw: calls.append(args))
    assert calls == [["docker", "build", "-t", "demo-backend:ci", "backend"]]


def test_platform_build(tmp_path):
    calls = []
    load("build").main(tmp_path, lambda args, **kw: calls.append(args))
    assert "compileall" in calls[0]
