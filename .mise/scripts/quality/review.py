import ast
import json
import os
import pathlib
import re
import subprocess
import sys

root = pathlib.Path.cwd()
report = root / "reports/code-review"
report.mkdir(parents=True, exist_ok=True)
base = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("CI_DIFF_BASE", "HEAD")
files = (
    subprocess.check_output(
        ["git", "diff", "--name-only", "--diff-filter=ACMR", base], text=True
    ).splitlines()
    + subprocess.check_output(
        ["git", "ls-files", "--others", "--exclude-standard"], text=True
    ).splitlines()
)
findings = []
reviewed = []
for name in sorted(set(files)):
    p = root / name
    if not p.is_file() or p.is_symlink():
        continue
    try:
        source = p.read_text(encoding="utf-8")
    except UnicodeError:
        continue
    reviewed.append(name)
    if p.suffix == ".py":
        try:
            ast.parse(source)
        except SyntaxError as e:
            findings.append({"file": name, "line": e.lineno, "issue": e.msg})
    for i, line in enumerate(source.splitlines(), 1):
        if re.search(r"^<<<<<<< |^>>>>>>> |^=======$", line):
            findings.append(
                {
                    "file": name,
                    "line": i,
                    "issue": "Possible merge conflict marker",
                }
            )
(report / "review.json").write_text(
    json.dumps(
        {
            "reviewed": reviewed,
            "findings": findings,
            "scope": "syntax and conflict markers only",
        },
        indent=2,
    )
)
print(len(reviewed), "files reviewed;", len(findings), "findings")
sys.exit(bool(findings))
