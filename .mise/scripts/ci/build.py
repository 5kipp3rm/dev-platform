"""Build selected applications without requiring a provisioned dev environment."""

import json
import subprocess
from pathlib import Path


def commands(config):
    name = config["name"]
    result = []
    for component in ("backend", "frontend"):
        if config[component] != "none":
            result.append(
                ["docker", "build", "-t", f"{name}-{component}:ci", component]
            )
    if config["mobile"] != "none":
        result.extend(
            [
                ["npm", "--prefix", "mobile", "ci"],
                [
                    "npm",
                    "--prefix",
                    "mobile",
                    "exec",
                    "--",
                    "expo",
                    "export",
                    "--output-dir",
                    "dist",
                ],
            ]
        )
    return result


def main(root=Path("."), runner=subprocess.run):
    config = root / "project.json"
    if not config.exists():
        print("Platform source: compiling Python implementation")
        runner(
            ["python", "-m", "compileall", "-q", ".mise/scripts", "setup.py"],
            cwd=root,
            check=True,
        )
        return
    for command in commands(json.loads(config.read_text())):
        runner(command, cwd=root, check=True)


if __name__ == "__main__":
    main()
