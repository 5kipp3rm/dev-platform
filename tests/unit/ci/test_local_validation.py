import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".mise/scripts/ci"))
from local_validation import execute


def test_success(tmp_path):
    assert execute("unit", tmp_path, lambda *a, **k: SimpleNamespace(returncode=0)) == 0
    assert (
        len(
            json.loads(
                (tmp_path / "reports/local-validation/summary.json").read_text()
            )["steps"]
        )
        == 2
    )


def test_install_failure(tmp_path):
    assert (
        execute("quality", tmp_path, lambda *a, **k: SimpleNamespace(returncode=1)) == 1
    )
    assert (
        len(
            json.loads(
                (tmp_path / "reports/local-validation/summary.json").read_text()
            )["steps"]
        )
        == 1
    )


def test_missing_executable(tmp_path):
    def missing(*a, **k):
        raise FileNotFoundError()

    assert execute("unit", tmp_path, missing) == 1


def test_integration_profile(tmp_path):
    calls = []

    def runner(args, **kwargs):
        calls.append(args[-1])
        return SimpleNamespace(returncode=0)

    assert execute("integration", tmp_path, runner) == 0
    assert calls == [
        "ci:install",
        "ci:prepare",
        "ci:build",
        "ci:scan-images",
        "test:integration",
    ]
