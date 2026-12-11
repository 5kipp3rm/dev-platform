import subprocess
import sys
from pathlib import Path

Path("reports").mkdir(exist_ok=True)
raise SystemExit(
    subprocess.call(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests/integration",
            *["-m", "integration", "-rs"],
            "--junitxml=reports/integration.xml",
        ]
    )
)
