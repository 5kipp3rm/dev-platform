"""Collect independent diagnostics; never contact Docker in the wrong shell."""

import sys
import os
import shutil
import subprocess
import json
import platform
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import C, R, docker
from system.execution import guidance
from system.selection import detect, validate
from project.tool_catalog import selected_tools


def diagnose(config, root, actual=None):
    actual = actual or detect()
    checks = []

    def add(name, status, detail):
        checks.append(dict(name=name, status=status, detail=detail))

    add("host", "PASS", f"{actual} / {platform.machine()}")
    add("writable", "PASS" if os.access(root, os.W_OK) else "FAIL", str(root))
    try:
        validate(config)
    except ValueError as exc:
        add("configuration", "FAIL", str(exc))
        return checks
    add("configuration", "PASS", config["execution"])
    mismatch = guidance(config, root, actual, task="doctor")
    add("execution", "FAIL" if mismatch else "PASS", mismatch or actual)
    if mismatch:
        add("tools", "SKIPPED", "Wrong execution environment")
        add("docker", "SKIPPED", "Wrong execution environment")
        return checks
    names = list(selected_tools(config))
    names = ["govulncheck" if n.startswith("go:") else n for n in names]
    if config["runtime"] != "none":
        names.append("docker")
    for name in names:
        path = shutil.which(name)
        add(
            name,
            "PASS" if path else "FAIL",
            path or "Not installed in this environment",
        )
    if config["runtime"] == "none":
        add("docker daemon", "SKIPPED", "No container runtime selected")
    else:
        try:
            docker()
            add("docker daemon", "PASS", "Local provider validated")
        except (
            RuntimeError,
            OSError,
            ValueError,
            KeyError,
            IndexError,
            subprocess.SubprocessError,
            SystemExit,
        ) as exc:
            add("docker daemon", "FAIL", str(exc))
    return checks


def main():
    checks = diagnose(C, R)
    print(json.dumps(checks, indent=2))
    return int(any(c["status"] == "FAIL" for c in checks))


if __name__ == "__main__":
    sys.exit(main())
