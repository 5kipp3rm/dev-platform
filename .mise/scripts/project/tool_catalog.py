"""Single source of tool pins; no implicit upgrades."""

import json
from pathlib import Path

import tomllib

CATALOG = Path(__file__).resolve().parents[2] / "config/tools.toml"


def selected_tools(config):
    catalog = tomllib.loads(CATALOG.read_text(encoding="utf-8"))
    tools = dict(catalog["base"])
    if config.get("backend") == "go":
        tools.update(catalog["go"])
    if (
        config.get("backend") == "node"
        or config.get("frontend", "none") != "none"
        or config.get("mobile", "none") != "none"
    ):
        tools.update(catalog["node"])
    if config.get("runtime") == "k3d":
        tools.update(catalog["k3d"])
    return tools


def render(config):
    return (
        "[tools]\n"
        + "".join(
            f"{json.dumps(k)} = {json.dumps(v)}\n"
            for k, v in selected_tools(config).items()
        )
        + '\n[task_config]\nincludes = [".mise/tasks/**/*.toml"]\n'
    )
