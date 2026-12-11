"""Scan each selected CI image separately; fail on any scanner failure."""

import json
import subprocess
from pathlib import Path


def main(root=Path("."), runner=subprocess.run):
    config = root / "project.json"
    if not config.exists():
        print("No application images in platform source checkout")
        return
    data = json.loads(config.read_text())
    reports = root / "reports/security"
    reports.mkdir(parents=True, exist_ok=True)
    for component in ("backend", "frontend"):
        if data[component] != "none":
            runner(
                [
                    "trivy",
                    "image",
                    "--format",
                    "json",
                    "--output",
                    str(reports / f"{component}-image.json"),
                    "--severity",
                    "HIGH,CRITICAL",
                    "--exit-code",
                    "1",
                    f"{data['name']}-{component}:ci",
                ],
                cwd=root,
                check=True,
            )


if __name__ == "__main__":
    main()
