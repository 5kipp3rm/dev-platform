"""Install selected JavaScript dependencies from committed locks only."""

import json
import subprocess
from pathlib import Path


def main(root=Path("."), runner=subprocess.run):
    config = root / "project.json"
    if not config.exists():
        return
    data = json.loads(config.read_text())
    for name in ("backend", "frontend", "mobile"):
        if data[name] in ("none", "go", "python"):
            continue
        folder = root / name
        if not (folder / "package-lock.json").is_file():
            raise RuntimeError(
                f"{name}: generate and commit package-lock.json before CI"
            )
        runner(["npm", "ci"], cwd=folder, check=True)


if __name__ == "__main__":
    main()
