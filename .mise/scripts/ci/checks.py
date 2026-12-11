"""Run independent checks, preserving failures and bounded execution time."""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lifecycle.operation import operation_lock


def run_checks(tasks, root=Path("."), runner=subprocess.run, timeout=1800):
    if not tasks or len(set(tasks)) != len(tasks):
        raise ValueError("Expected nonempty unique task names")
    folder = root / "reports/ci"
    folder.mkdir(parents=True, exist_ok=True)
    report = folder / ("pipeline.json" if "ci:checks" in tasks else "checks.json")
    with operation_lock(root, report.stem + ".lock"):
        return _run(tasks, root, runner, timeout, report)


def _run(tasks, root, runner, timeout, report):
    results = {}
    report.unlink(missing_ok=True)
    for task in tasks:
        try:
            results[task] = runner(
                ["mise", "run", task], cwd=root, check=False, timeout=timeout
            ).returncode
        except subprocess.TimeoutExpired:
            results[task] = 124
        except OSError:
            results[task] = 127
        temporary = report.with_suffix(".tmp")
        temporary.write_text(json.dumps(results, indent=2))
        temporary.replace(report)
    return int(any(results.values()))


if __name__ == "__main__":
    import sys

    raise SystemExit(run_checks(sys.argv[1:]))
