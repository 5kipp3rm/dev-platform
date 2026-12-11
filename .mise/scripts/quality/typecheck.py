import subprocess
import shutil

if __name__ == "__main__":
    args = ["mypy", ".mise/scripts", "--explicit-package-bases"]
    if not shutil.which(args[0]):
        raise SystemExit("Required tool unavailable: " + args[0])
    subprocess.run(args, check=True, timeout=300)
