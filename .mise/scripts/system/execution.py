"""Read-only execution diagnostics; never switch Docker contexts implicitly."""

import os
import subprocess
from pathlib import PureWindowsPath

from system.selection import detect, validate


def guidance(config, root, actual=None, task="status"):
    actual = actual or detect()
    expected = config["execution"]
    if actual == expected:
        if (
            expected == "wsl"
            and config.get("wsl_distribution")
            and os.getenv("WSL_DISTRO_NAME") != config["wsl_distribution"]
        ):
            return (
                "Open the configured WSL distribution: "
                + config["wsl_distribution"]
                + f"; run mise run {task}"
            )
        return None
    if actual == "windows" and expected == "wsl":
        args = ["wsl.exe"]
        if config.get("wsl_distribution"):
            args += ["-d", config["wsl_distribution"]]
        path = PureWindowsPath(str(root))
        # wsl.exe --cd accepts an absolute Windows path; avoid Git Bash conversion.
        args += ["--cd", str(path), "--", "mise", "run", task]
        return (
            "Run from PowerShell inside the configured WSL distribution: "
            + subprocess.list2cmdline(args)
        )
    return (
        f"Open a {expected} terminal in the project directory and run mise run {task}."
    )


def require_execution(config, root):
    validate(config)
    message = guidance(config, root)
    if message:
        raise SystemExit(message)
