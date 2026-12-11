import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
from system.selection import validate

if M != "none":
    validate(C, actual=True)
    p = C["container_runtime"]
    if p == "colima":
        if not shutil.which("colima") or not shutil.which("docker"):
            run("brew", "install", "colima", "docker", "docker-compose")
    elif p == "docker-desktop-wsl":
        if not shutil.which("docker"):
            raise RuntimeError(
                "Install Docker Desktop on Windows and enable Settings > Resources > WSL Integration for this distro."
            )
    elif p == "docker-desktop":
        if not shutil.which("docker"):
            if sys.platform == "win32":
                run("winget", "install", "-e", "--id", "Docker.DockerDesktop")
            else:
                run("brew", "install", "--cask", "docker")
    elif p == "docker-engine" and not shutil.which("docker"):
        raise RuntimeError(
            "Install Docker Engine and Compose plugin using official instructions for your Linux distribution; native engine installation is not automated."
        )
