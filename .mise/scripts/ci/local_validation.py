"""Run trusted validation tasks and record independent outcomes."""

import argparse
import json
import os
import platform
import subprocess
import time
from pathlib import Path

PROFILES = {
    "unit": ("test:install", "test:unit"),
    "quality": ("ci:install", "ci:checks"),
    "integration": (
        "ci:install",
        "ci:prepare",
        "ci:build",
        "ci:scan-images",
        "test:integration",
    ),
    "full": (
        "ci:install",
        "ci:checks",
        "ci:prepare",
        "ci:build",
        "ci:scan-images",
        "test:integration",
    ),
}


def execute(profile, root=Path("."), runner=subprocess.run):
    out = root / "reports" / "local-validation"
    out.mkdir(parents=True, exist_ok=True)
    summary = {
        "profile": profile,
        "os": platform.system(),
        "release": platform.release(),
        "commit": os.environ.get("GITHUB_SHA"),
        "steps": [],
    }
    for task in PROFILES[profile]:
        start = time.monotonic()
        try:
            result = runner(["mise", "run", task], cwd=root, timeout=1800, check=False)
            code = result.returncode
        except (OSError, subprocess.TimeoutExpired):
            code = 125
        summary["steps"].append(
            {
                "task": task,
                "exit_code": code,
                "seconds": round(time.monotonic() - start, 2),
            }
        )
        (out / "summary.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8"
        )
        if task in ("test:install", "ci:install") and code:
            break
    return int(
        len(summary["steps"]) != len(PROFILES[profile])
        or any(s["exit_code"] for s in summary["steps"])
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("profile", choices=PROFILES)
    raise SystemExit(execute(parser.parse_args().profile))
