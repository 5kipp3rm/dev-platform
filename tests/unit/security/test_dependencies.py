import importlib.util
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location(
    "dependency_audit",
    Path(__file__).resolve().parents[3] / ".mise/scripts/security/dependencies.py",
)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_platform_only(tmp_path):
    assert m.main(tmp_path, lambda *a, **k: SimpleNamespace(returncode=0)) == 0
    assert json.loads(
        (tmp_path / "reports/security/dependencies-summary.json").read_text()
    ) == {"platform": 0}


def test_missing_locks_fail(tmp_path):
    (tmp_path / "project.json").write_text(
        json.dumps(dict(backend="go", frontend="react", mobile="none"))
    )
    assert m.main(tmp_path, lambda *a, **k: SimpleNamespace(returncode=0)) == 1
    assert json.loads(
        (tmp_path / "reports/security/dependencies-summary.json").read_text()
    ) == {"platform": 0, "backend": 2, "frontend": 2}


def test_all_scanners_run_after_failure(tmp_path):
    (tmp_path / "project.json").write_text(
        json.dumps(dict(backend="python", frontend="react", mobile="android"))
    )
    for name, file in [
        ("backend", "requirements.txt"),
        ("frontend", "package-lock.json"),
        ("mobile", "package-lock.json"),
    ]:
        (tmp_path / name).mkdir()
        (tmp_path / name / file).touch()
    calls = []

    def run(args, **kw):
        calls.append(args[0])
        return SimpleNamespace(returncode=int(len(calls) == 1))

    assert m.main(tmp_path, run) == 1
    assert calls == ["pip-audit", "pip-audit", "npm", "npm"]


def test_missing_scanner(tmp_path):
    def run(*a, **k):
        raise FileNotFoundError()

    assert m.main(tmp_path, run) == 1


def test_timeout(tmp_path):
    def run(*a, **k):
        raise subprocess.TimeoutExpired("audit", 900)

    assert m.main(tmp_path, run) == 1
