"""Generate a project with Python; provisioning requires mise."""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    raise SystemExit(
        subprocess.call(
            [
                sys.executable,
                str(root / ".mise/scripts/project/setup.py"),
                *sys.argv[1:],
            ],
            cwd=root,
        )
    )
