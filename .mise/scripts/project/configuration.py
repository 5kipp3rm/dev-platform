"""Validate project inputs before writing any files."""

import re

from system.selection import validate

OPTIONS = {
    "backend": ("none", "python", "node", "go"),
    "frontend": ("none", "react", "vue", "vanilla"),
    "mobile": ("none", "android", "ios", "both"),
    "database": ("none", "postgres"),
    "runtime": ("none", "compose", "k3d"),
    "directory_structure": ("standard", "monorepo", "domain-driven"),
}


def validate_project(c, actual=False):
    if not isinstance(c, dict):
        raise ValueError("Configuration must be an object")
    if not isinstance(c.get("name"), str) or not re.fullmatch(
        "[a-z][a-z0-9-]{0,30}", c["name"]
    ):
        raise ValueError("Use lowercase project name, max 31 characters")
    if "directory_structure" not in c:
        c["directory_structure"] = "standard"
    for key, allowed in OPTIONS.items():
        if c.get(key) not in allowed:
            raise ValueError("Invalid " + key)
    for key in ("redis", "mail"):
        if type(c.get(key)) is not bool:
            raise ValueError(key + " must be boolean")
    if type(c.get("port")) is not int or not 1024 <= c["port"] <= 65533:
        raise ValueError("Invalid port")
    apps = c["backend"] != "none" or c["frontend"] != "none"
    if apps != (c["runtime"] != "none"):
        raise ValueError("Runtime must match selected services")
    if c["backend"] == "none" and (c["database"] != "none" or c["redis"] or c["mail"]):
        raise ValueError("Integrations require a backend")
    if not apps and c["mobile"] == "none":
        raise ValueError("Select at least one application")
    if "wsl_distribution" in c and (
        c.get("execution") != "wsl"
        or not isinstance(c["wsl_distribution"], str)
        or not c["wsl_distribution"].strip()
    ):
        raise ValueError("Invalid WSL distribution")
    validate(c, actual=actual)
