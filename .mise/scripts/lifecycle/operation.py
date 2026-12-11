"""Serialize public lifecycle operations using an OS-held advisory lock."""

import argparse
import contextlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import tomllib

OPERATIONS = (
    "create",
    "recreate",
    "destroy",
    "purge",
    "start",
    "stop",
    "restart",
    "backup",
    "restore",
    "snapshot",
    "upgrade",
    "rollback",
    "repair",
)


@contextlib.contextmanager
def operation_lock(root, filename="operation.lock"):
    if Path(filename).name != filename or filename in ("", ".", ".."):
        raise ValueError("Invalid lock filename")
    directory = root / ".local"
    if directory.is_symlink():
        raise RuntimeError("Unsafe lifecycle directory")
    directory.mkdir(exist_ok=True)
    lock = directory / filename
    if lock.is_symlink():
        raise RuntimeError("Unsafe lifecycle lock")
    with lock.open("a+b") as handle:
        handle.seek(0, 2)
        if handle.tell() == 0:
            handle.write(b"0")
            handle.flush()
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("Another lifecycle operation holds the lock") from exc
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


def write_state(root, operation, status):
    path = root / ".local" / "operation.json"
    if path.is_symlink():
        raise RuntimeError("Unsafe operation state")
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, delete=False
        ) as stream:
            temp = Path(stream.name)
            json.dump({"operation": operation, "status": status}, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def execute(root, name, args=(), runner=subprocess.run):
    if name not in OPERATIONS:
        raise ValueError("Unknown operation")
    with operation_lock(root):
        config = tomllib.loads(
            (root / ".mise/tasks/lifecycle" / (name + ".toml")).read_text()
        )
        steps = config[name]["env"]["DEV_PLATFORM_STEPS"]
        steps = json.loads(steps)
        if (
            not isinstance(steps, list)
            or not steps
            or any(
                not isinstance(step, list)
                or not step
                or any(not isinstance(arg, str) or not arg.strip() for arg in step)
                for step in steps
            )
        ):
            raise ValueError("Invalid operation plan")
        previous = root / ".local/operation.json"
        if previous.is_symlink():
            raise RuntimeError("Unsafe operation state")
        if previous.exists():
            state = json.loads(previous.read_text())
            if (
                not isinstance(state, dict)
                or state.get("operation") not in OPERATIONS
                or state.get("status") not in ("running", "failed", "completed")
            ):
                raise RuntimeError(
                    "Invalid operation state; inspect operation.json before manual recovery"
                )
            if state["status"] == "failed" and name != "repair":
                raise RuntimeError(
                    "Failed operation detected; inspect resources and run repair before further mutation"
                )
            if state["status"] == "running":
                raise RuntimeError(
                    "Interrupted operation detected; inspect resources and operation.json before manual recovery"
                )
        if args and (len(steps) != 1 or steps[0][0] != "python"):
            raise ValueError("Unexpected operation arguments")
        write_state(root, name, "running")
        try:
            for step in steps:
                command = [sys.executable, *step[1:]] if step[0] == "python" else step
                runner([*command, *args], cwd=root, check=True)
        except Exception:
            write_state(root, name, "failed")
            raise
        write_state(root, name, "completed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=OPERATIONS)
    options, args = parser.parse_known_args()
    try:
        execute(Path(__file__).resolve().parents[3], options.operation, args)
    except (
        RuntimeError,
        ValueError,
        OSError,
        subprocess.SubprocessError,
    ) as exc:
        print(f"Operation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
