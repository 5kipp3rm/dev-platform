"""Generate a representative project and exercise its mise installation tasks."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path


def main(execution, provider):
    root = Path(__file__).resolve().parents[3]
    config = dict(
        name="ci-smoke",
        backend="go",
        frontend="react",
        mobile="none",
        database="postgres",
        redis=True,
        mail=False,
        runtime="k3d",
        port=18080,
        execution=execution,
        container_runtime=provider,
    )
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        cfg = base / "config.json"
        cfg.write_text(json.dumps(config), encoding="utf-8")
        dest = base / "generated"
        subprocess.run(
            [
                sys.executable,
                str(root / "setup.py"),
                "--config",
                str(cfg),
                "--output",
                str(dest),
            ],
            check=True,
        )
        subprocess.run(["mise", "trust"], cwd=dest, check=True)
        subprocess.run(["mise", "install"], cwd=dest, check=True)
        subprocess.run(["mise", "run", "tools:install"], cwd=dest, check=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
