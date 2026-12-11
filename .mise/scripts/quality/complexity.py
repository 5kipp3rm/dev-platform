import subprocess
import shutil

if __name__ == "__main__":
    args = ["radon", "cc", ".mise/scripts", "-s", "-n", "C"]
    if not shutil.which(args[0]):
        raise SystemExit("Required tool unavailable: " + args[0])
    subprocess.run(args, check=True, timeout=300)
