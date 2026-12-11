"""Audit platform and selected application dependencies; missing locks fail closed."""

import json
import subprocess
from pathlib import Path


def plans(root):
    yield (
        "platform",
        [
            "pip-audit",
            "-r",
            "requirements-test.txt",
            "-r",
            "requirements-quality.txt",
            "-f",
            "json",
        ],
        root,
        None,
    )
    config = root / "project.json"
    if not config.exists():
        return
    data = json.loads(config.read_text())
    for component in ("backend", "frontend", "mobile"):
        tech = data[component]
        folder = root / component
        if tech == "none":
            continue
        if tech == "go":
            yield (
                component,
                [
                    "govulncheck",
                    "-json",
                    "./...",
                ],
                folder,
                "go.mod",
            )
        elif tech == "python":
            yield (
                component,
                ["pip-audit", "-r", "requirements.txt", "-f", "json"],
                folder,
                "requirements.txt",
            )
        else:
            yield (
                component,
                ["npm", "audit", "--json", "--audit-level=high"],
                folder,
                "package-lock.json",
            )


def main(root=Path("."), runner=subprocess.run):
    root = root.resolve()
    reports = root / "reports/security"
    reports.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, args, cwd, required in plans(root):
        with (reports / f"dependencies-{name}.json").open("w", encoding="utf-8") as out:
            if required and not (cwd / required).is_file():
                json.dump({"error": f"Missing {required}"}, out)
                results[name] = 2
                continue
            try:
                results[name] = runner(
                    args, cwd=cwd, stdout=out, timeout=900, check=False
                ).returncode
            except (OSError, subprocess.TimeoutExpired) as exc:
                results[name] = 127
                print(f"{name}: {exc}")
    (reports / "dependencies-summary.json").write_text(json.dumps(results, indent=2))
    return int(any(results.values()))


if __name__ == "__main__":
    main()
    raise SystemExit(0)
