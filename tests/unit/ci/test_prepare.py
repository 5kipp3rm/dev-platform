import json

import pytest

from .test_checks import load


def test_no_project(tmp_path):
    load("prepare").main(tmp_path, lambda *a, **k: pytest.fail("unexpected command"))


def test_requires_lock(tmp_path):
    (tmp_path / "project.json").write_text(
        json.dumps(dict(backend="go", frontend="react", mobile="none"))
    )
    with pytest.raises(RuntimeError, match="package-lock"):
        load("prepare").main(tmp_path)


def test_selected_install(tmp_path):
    (tmp_path / "project.json").write_text(
        json.dumps(dict(backend="node", frontend="react", mobile="none"))
    )
    for name in ("backend", "frontend"):
        (tmp_path / name).mkdir()
        (tmp_path / name / "package-lock.json").touch()
    calls = []
    load("prepare").main(
        tmp_path, lambda args, **kw: calls.append((args, kw["cwd"].name))
    )
    assert calls == [(["npm", "ci"], "backend"), (["npm", "ci"], "frontend")]
