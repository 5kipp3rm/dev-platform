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
            "tests/unit",
            "tests/test_selection.py",
            *["-m", "not integration"],
            "--junitxml=reports/unit.xml",
        ]
    )
)
