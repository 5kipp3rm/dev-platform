import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace


def load(name):
    path = Path(__file__).resolve().parents[3] / ".mise/scripts/ci" / (name + ".py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_checks_continue_after_failure(tmp_path):
    calls = []

    def run(args, **kwargs):
        calls.append(args[-1])
        return SimpleNamespace(returncode=int(args[-1] == "bad"))

    assert load("checks").run_checks(["bad", "good"], tmp_path, run) == 1
    assert calls == ["bad", "good"]
    assert json.loads((tmp_path / "reports/ci/checks.json").read_text()) == {
        "bad": 1,
        "good": 0,
    }


def test_checks_missing_executable(tmp_path):
    def run(*args, **kwargs):
        raise FileNotFoundError()

    assert load("checks").run_checks(["test"], tmp_path, run) == 1


def test_checks_success(tmp_path):
    assert (
        load("checks").run_checks(
            ["test"], tmp_path, lambda *a, **k: SimpleNamespace(returncode=0)
        )
        == 0
    )


def test_timeout_continues(tmp_path):
    import subprocess

    def run(args, **kwargs):
        if args[-1] == "slow":
            raise subprocess.TimeoutExpired(args, kwargs["timeout"])
        return SimpleNamespace(returncode=0)

    assert load("checks").run_checks(["slow", "good"], tmp_path, run) == 1
    assert json.loads((tmp_path / "reports/ci/checks.json").read_text()) == {
        "slow": 124,
        "good": 0,
    }


def test_duplicate_and_empty_rejected(tmp_path):
    import pytest

    for tasks in ([], ["same", "same"]):
        with pytest.raises(ValueError):
            load("checks").run_checks(tasks, tmp_path)


def test_concurrent_report_writer_rejected(tmp_path):
    import pytest

    module = load("checks")
    with module.operation_lock(tmp_path, "checks.lock"):
        with pytest.raises(RuntimeError, match="holds the lock"):
            module.run_checks(
                ["test"],
                tmp_path,
                lambda *a, **k: pytest.fail("ran despite lock"),
            )
