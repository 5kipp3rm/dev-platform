"""Status is safe before provisioning and reports execution mismatch cleanly."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import C, L, M, R, compose, docker, kube, owned  # noqa: F401
from system.execution import guidance
from system.selection import detect, validate


def main():
    if not C:
        print("No project configured. Run setup first.")
        return 1
    try:
        validate(C)
        print(f"Execution: {detect()} | configured: {C['execution']} | runtime: {M}")
        message = guidance(C, R)
        if message:
            print(message)
            return 2
        if M == "none":
            print("No container runtime selected.")
            return 0
        if not (L / "owned").exists():
            print("Not provisioned (ownership marker absent). Run mise run create.")
            return 0
        owned()
        if M == "k3d":
            kube("get", "pods,svc")
        else:
            compose("ps")
        return 0
    except (
        ValueError,
        RuntimeError,
        OSError,
        __import__("subprocess").SubprocessError,
    ) as exc:
        print(f"Status unavailable: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
