"""Run coverage collection and enforce the actual line threshold, not combined coverage."""

import subprocess
import sys
from pathlib import Path
import xml.etree.ElementTree as ET


def line_gate(report, minimum):
    root = ET.parse(report).getroot()
    total = int(root.attrib["lines-valid"])
    hits = int(root.attrib["lines-covered"])
    if total <= 0 or not 0 <= hits <= total:
        raise ValueError("Invalid line coverage counts")
    actual = 100 * hits / total
    print(f"Line coverage: {actual:.2f}% (required {minimum}%)")
    return int(actual < minimum)


def main(root=Path("."), runner=subprocess.run):
    import json

    settings = json.loads((root / "testing.json").read_text())
    folder = root / "reports"
    folder.mkdir(exist_ok=True)
    report = folder / "coverage.xml"
    report.unlink(missing_ok=True)
    (folder / "coverage-tests.xml").unlink(missing_ok=True)
    result = runner(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests/unit",
            "tests/test_selection.py",
            "-m",
            "not integration",
            "--cov=.mise/scripts",
            "--cov-branch",
            "--cov-report=term-missing",
            "--cov-report=xml:reports/coverage.xml",
            "--cov-fail-under=0",
            "--junitxml=reports/coverage-tests.xml",
        ],
        cwd=root,
        check=False,
    )
    if result.returncode:
        report.unlink(missing_ok=True)
        return result.returncode
    return line_gate(report, settings["coverage_minimum"])


if __name__ == "__main__":
    raise SystemExit(main())
