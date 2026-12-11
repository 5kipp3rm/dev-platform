"""Fail closed on missing Python coverage, including untracked source files."""

import os
import subprocess
import re
import pathlib
import xml.etree.ElementTree as ET
import sys


def changed_lines(diff):
    changed = {}
    name = None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            name = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@") and name:
            m = re.search(r"\+(\d+)(?:,(\d+))? @@", line)
            if m:
                start = int(m[1])
                changed.setdefault(name, set()).update(
                    range(start, start + int(m[2] or 1))
                )
    return changed


def evaluate(changed, reports):
    covered = {}
    reports = list(reports)
    if not reports:
        raise ValueError("Missing coverage reports")
    for report in reports:
        for cls in ET.parse(report).findall(".//class"):
            name = cls.attrib["filename"].replace("\\", "/")
            entries = [
                (int(l.attrib["number"]), int(l.attrib["hits"]))
                for l in cls.findall("./lines/line")
            ]
            if any(n <= 0 or h < 0 for n, h in entries) or len(dict(entries)) != len(
                entries
            ):
                raise ValueError("Invalid coverage line counts")
            covered.setdefault(name, []).append(dict(entries))
    if not covered:
        raise ValueError("Empty coverage reports")
    missing = []
    total = hits = 0
    for name, lines in changed.items():
        if name.startswith("tests/") or "/test_" in name:
            continue
        if not lines:
            continue
        if not name.endswith(".py"):
            if pathlib.PurePosixPath(name).suffix in (
                ".js",
                ".jsx",
                ".ts",
                ".tsx",
                ".go",
                ".swift",
                ".kt",
                ".dart",
                ".java",
                ".cs",
                ".rs",
                ".vue",
                ".cjs",
                ".mjs",
            ):
                missing.append(name)
            continue
        if not lines:
            continue
        matches = [
            v
            for k, vs in covered.items()
            if name == k or name.endswith("/" + k)
            for v in vs
        ]
        if len(matches) != 1:
            missing.append(name)
            continue
        for n, h in matches[0].items():
            if n in lines:
                total += 1
                hits += bool(h)
    return hits, total, missing


def main(base="HEAD"):
    root = pathlib.Path.cwd()
    if not base or base.startswith("-"):
        raise ValueError("Invalid Git baseline")
    base = subprocess.check_output(
        ["git", "rev-parse", "--verify", base + "^{commit}"], text=True
    ).strip()
    changed = changed_lines(
        subprocess.check_output(
            [
                "git",
                "-c",
                "core.quotePath=false",
                "diff",
                "--no-ext-diff",
                "--unified=0",
                base,
                "--",
            ],
            text=True,
        )
    )
    untracked = (
        subprocess.check_output(
            ["git", "ls-files", "--others", "--exclude-standard", "-z"]
        )
        .decode()
        .split("\0")
    )
    for name in filter(None, untracked):
        p = root / name
        if p.is_file() and not p.is_symlink():
            changed[name] = set(range(1, len(p.read_bytes().splitlines()) + 1))
    hits, total, missing = evaluate(changed, root.glob("reports/**/coverage.xml"))
    print(
        "Changed executable Python lines:",
        hits,
        "/",
        total,
        "missing or unsupported reports:",
        missing,
    )
    return int(bool(missing or (total and hits / total < 0.9)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CI_DIFF_BASE", "HEAD"))
    raise SystemExit(0)
