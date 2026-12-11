import json

from .test_checks import load


def test_selected_images(tmp_path):
    (tmp_path / "project.json").write_text(
        json.dumps({"name": "demo", "backend": "go", "frontend": "react"})
    )
    calls = []
    load("scan_images").main(tmp_path, lambda args, **kw: calls.append(args))
    assert [a[-1] for a in calls] == ["demo-backend:ci", "demo-frontend:ci"]
    assert all("--exit-code" in a for a in calls)


def test_no_project(tmp_path):
    load("scan_images").main(
        tmp_path, lambda *a, **kw: (_ for _ in ()).throw(AssertionError())
    )
