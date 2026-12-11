"""Platform compatibility and explicit runtime selection."""

import os
import platform

OPTIONS = {
    "windows": ["docker-desktop"],
    "wsl": ["docker-desktop-wsl", "docker-engine"],
    "macos": ["docker-desktop", "colima"],
    "linux": ["docker-engine"],
}


def detect():
    s = platform.system()
    return (
        "windows"
        if s == "Windows"
        else (
            "macos"
            if s == "Darwin"
            else (
                "wsl"
                if "microsoft" in platform.release().lower()
                or os.getenv("WSL_DISTRO_NAME")
                else "linux"
            )
        )
    )


def select(choose, containerized=True):
    host = detect()
    choices = ["windows", "wsl"] if host in ("windows", "wsl") else [host]
    execution = choose(
        "Execution environment (detected: " + host + ")",
        choices,
        choices.index(host),
    )
    provider = (
        choose("Container runtime", OPTIONS[execution]) if containerized else "none"
    )
    return {"execution": execution, "container_runtime": provider}


def validate(c, actual=False):
    e = c.get("execution")
    p = c.get("container_runtime")
    m = c.get("runtime")
    if e not in OPTIONS or (p not in OPTIONS[e] if m != "none" else p != "none"):
        raise ValueError("Incompatible execution environment/container runtime")
    if (
        actual
        and e == "wsl"
        and detect() == "wsl"
        and c.get("wsl_distribution")
        and os.getenv("WSL_DISTRO_NAME") != c["wsl_distribution"]
    ):
        raise ValueError("Wrong WSL distribution; open " + c["wsl_distribution"])
    if actual and e != detect():
        raise ValueError(
            f"Configured for {e}; running in {detect()}. Run tasks in the selected environment (WSL: wsl.exe)."
        )
