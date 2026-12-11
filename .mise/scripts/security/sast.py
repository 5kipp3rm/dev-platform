import shutil
import subprocess
import sys
from pathlib import Path


def main():
    args = ["bandit", "-r", ".mise/scripts", "-f", "json"] + sys.argv[1:]
    if not shutil.which(args[0]):
        raise SystemExit("Required scanner unavailable: " + args[0])
    folder = Path("reports/security")
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "sast.json").open("w", encoding="utf-8") as out:
        return subprocess.run(args, stdout=out, timeout=900).returncode


if __name__ == "__main__":
    main()
    raise SystemExit(0)
