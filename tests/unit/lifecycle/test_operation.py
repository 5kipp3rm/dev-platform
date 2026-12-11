import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import pytest

spec = importlib.util.spec_from_file_location(
    "operation",
    Path(__file__).resolve().parents[3] / ".mise/scripts/lifecycle/operation.py",
)
op = importlib.util.module_from_spec(spec)
spec.loader.exec_module(op)


def test_lock_contention(tmp_path):
    with op.operation_lock(tmp_path):
        with pytest.raises(RuntimeError, match="holds the lock"):
            with op.operation_lock(tmp_path):
                pass
    with op.operation_lock(tmp_path):
        pass


def test_lock_released_on_failure(tmp_path):
    with pytest.raises(ValueError):
        with op.operation_lock(tmp_path):
            raise ValueError("failure")
    with op.operation_lock(tmp_path):
        pass


def config(root, steps):
    path = root / ".mise/tasks/lifecycle"
    path.mkdir(parents=True)
    (path / "create.toml").write_text(
        "[create.env]\nDEV_PLATFORM_STEPS = " + json.dumps(json.dumps(steps))
    )


def test_order_and_state(tmp_path):
    config(tmp_path, [["mise", "run", "one"], ["mise", "run", "two"]])
    calls = []
    op.execute(tmp_path, "create", runner=lambda cmd, **kw: calls.append(cmd))
    assert calls == [["mise", "run", "one"], ["mise", "run", "two"]]
    assert (
        json.loads((tmp_path / ".local/operation.json").read_text())["status"]
        == "completed"
    )


def test_failure_stops_steps(tmp_path):
    config(tmp_path, [["mise", "run", "one"], ["mise", "run", "two"]])
    calls = []

    def fail(cmd, **kw):
        calls.append(cmd)
        raise subprocess.CalledProcessError(1, cmd)

    with pytest.raises(subprocess.CalledProcessError):
        op.execute(tmp_path, "create", runner=fail)
    assert len(calls) == 1
    assert (
        json.loads((tmp_path / ".local/operation.json").read_text())["status"]
        == "failed"
    )


def test_python_arguments(tmp_path):
    config(tmp_path, [["python", "script.py"]])
    calls = []
    op.execute(
        tmp_path, "create", ["--yes"], runner=lambda cmd, **kw: calls.append(cmd)
    )
    assert calls == [[sys.executable, "script.py", "--yes"]]


def test_reject_unexpected_arguments(tmp_path):
    config(tmp_path, [["mise", "run", "one"]])
    with pytest.raises(ValueError):
        op.execute(tmp_path, "create", ["--yes"])


def test_interrupted_operation_blocks_mutation(tmp_path):
    config(tmp_path, [["mise", "run", "one"]])
    calls = []
    (tmp_path / ".local").mkdir()
    op.write_state(tmp_path, "destroy", "running")
    with pytest.raises(RuntimeError, match="Interrupted operation"):
        op.execute(tmp_path, "create", runner=lambda cmd, **kw: calls.append(cmd))
    assert not calls


def test_cross_process_contention(tmp_path):
    script = Path(op.__file__)
    code = 'import runpy,sys,pathlib; m=runpy.run_path(sys.argv[1]);\nwith m["operation_lock"](pathlib.Path(sys.argv[2])): pass'
    with op.operation_lock(tmp_path):
        result = subprocess.run(
            [sys.executable, "-c", code, str(script), str(tmp_path)],
            capture_output=True,
            text=True,
        )
    assert result.returncode != 0 and "holds the lock" in result.stderr


@pytest.mark.parametrize("state", [{}, [], {"status": "unknown"}])
def test_invalid_state_blocks_operation(tmp_path, state):
    config(tmp_path, [["mise", "run", "one"]])
    calls = []
    (tmp_path / ".local").mkdir()
    (tmp_path / ".local/operation.json").write_text(json.dumps(state))
    with pytest.raises(RuntimeError, match="Invalid operation state"):
        op.execute(tmp_path, "create", runner=lambda *a, **k: calls.append(a))
    assert not calls


@pytest.mark.parametrize("steps", [[], {}, [[]], [[""]], [["mise", 1]], ["mise"]])
def test_invalid_plan(tmp_path, steps):
    config(tmp_path, steps)
    with pytest.raises(ValueError, match="Invalid operation plan"):
        op.execute(tmp_path, "create", runner=lambda *a, **k: pytest.fail("executed"))
    assert not (tmp_path / ".local/operation.json").exists()


def test_missing_operation_identity(tmp_path):
    config(tmp_path, [["mise"]])
    (tmp_path / ".local").mkdir()
    (tmp_path / ".local/operation.json").write_text('{"status":"completed"}')
    with pytest.raises(RuntimeError, match="Invalid operation state"):
        op.execute(tmp_path, "create")


@pytest.mark.parametrize("filename", ["../escape", "..", ""])
def test_invalid_lock_filename(tmp_path, filename):
    with pytest.raises(ValueError):
        with op.operation_lock(tmp_path, filename):
            pass


def test_unknown_operation(tmp_path):
    with pytest.raises(ValueError, match="Unknown operation"):
        op.execute(tmp_path, "../create")


def test_state_publication_failure(tmp_path, monkeypatch):
    (tmp_path / ".local").mkdir()
    op.write_state(tmp_path, "create", "running")

    def fail(*args):
        raise OSError("publication failed")

    monkeypatch.setattr(op.os, "replace", fail)
    with pytest.raises(OSError):
        op.write_state(tmp_path, "create", "completed")
    assert (
        json.loads((tmp_path / ".local/operation.json").read_text())["status"]
        == "running"
    )
    assert len(list((tmp_path / ".local").iterdir())) == 1


@pytest.mark.parametrize("target", ["operation.lock", "operation.json"])
def test_symlink_rejected(tmp_path, target):
    config(tmp_path, [["mise", "run", "one"]])
    (tmp_path / ".local").mkdir()
    outside = tmp_path / "outside"
    outside.write_text("untouched")
    try:
        (tmp_path / ".local" / target).symlink_to(outside)
    except OSError:
        pytest.skip("symlinks unavailable")
    with pytest.raises(RuntimeError, match="Unsafe"):
        op.execute(tmp_path, "create", runner=lambda *a, **k: pytest.fail("executed"))
    assert outside.read_text() == "untouched"


@pytest.mark.parametrize("error", [KeyboardInterrupt, SystemExit])
def test_interruption_preserves_running_state(tmp_path, error):
    config(tmp_path, [["mise", "run", "one"]])

    def interrupt(*a, **k):
        raise error()

    with pytest.raises(error):
        op.execute(tmp_path, "create", runner=interrupt)
    assert (
        json.loads((tmp_path / ".local/operation.json").read_text())["status"]
        == "running"
    )


@pytest.mark.parametrize("name", ["create", "destroy", "purge"])
def test_failed_state_blocks_normal_mutation(tmp_path, name):
    config(tmp_path, [["mise", "run", "one"]])
    tasks = tmp_path / ".mise/tasks/lifecycle"
    if name != "create":
        (tasks / (name + ".toml")).write_text(
            (tasks / "create.toml").read_text().replace("[create.env]", f"[{name}.env]")
        )
    (tmp_path / ".local").mkdir()
    op.write_state(tmp_path, "create", "failed")
    with pytest.raises(RuntimeError, match="Failed operation"):
        op.execute(tmp_path, name, runner=lambda *a, **k: pytest.fail("executed"))


def test_failed_state_allows_explicit_repair(tmp_path):
    config(tmp_path, [["mise", "run", "one"]])
    tasks = tmp_path / ".mise/tasks/lifecycle"
    (tasks / "repair.toml").write_text(
        (tasks / "create.toml").read_text().replace("[create.env]", "[repair.env]")
    )
    (tmp_path / ".local").mkdir()
    op.write_state(tmp_path, "create", "failed")
    calls = []
    op.execute(tmp_path, "repair", runner=lambda *a, **k: calls.append(a))
    assert len(calls) == 1
    assert (
        json.loads((tmp_path / ".local/operation.json").read_text())["status"]
        == "completed"
    )


def test_unknown_previous_operation(tmp_path):
    config(tmp_path, [["mise"]])
    (tmp_path / ".local").mkdir()
    op.write_state(tmp_path, "foreign", "completed")
    with pytest.raises(RuntimeError, match="Invalid operation state"):
        op.execute(tmp_path, "create")
