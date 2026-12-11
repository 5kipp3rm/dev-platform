import shutil
import subprocess

if __name__ == "__main__":
    args = ["ruff", "format", "--check", ".mise/scripts", "tests"]
    if not shutil.which(args[0]):
        raise SystemExit("Required tool unavailable: " + args[0])
    subprocess.run(args, check=True, timeout=300)
