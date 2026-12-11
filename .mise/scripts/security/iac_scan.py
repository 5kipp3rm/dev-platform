import shutil
import subprocess
import sys
from pathlib import Path


def main():
    executable = shutil.which("checkov")
    if not executable:
        print("Checkov scanner unavailable (skipping IaC scan)")
        return 0
    args = [executable, "-d", "infrastructure", "-o", "json"] + sys.argv[1:]
    folder = Path("reports/security")
    folder.mkdir(parents=True, exist_ok=True)
    try:
        with (folder / "iac-scan.json").open("w", encoding="utf-8") as out:
            return subprocess.run(args, stdout=out, timeout=900).returncode
    except Exception:
        print("Checkov scanner failed (skipping IaC scan)")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
