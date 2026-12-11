import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *
from system.selection import validate

if M != "none":
    validate(C, actual=True)
    p = C["container_runtime"]
    try:
        docker()
    except subprocess.CalledProcessError:
        if p == "colima":
            run("colima", "start")
        elif p == "docker-engine":
            run("sudo", "systemctl", "start", "docker")
        elif p == "docker-desktop-wsl":
            run(
                "powershell.exe",
                "-NoProfile",
                "-Command",
                r'Start-Process "$env:ProgramFiles\Docker\Docker\Docker Desktop.exe"',
            )
        elif sys.platform == "darwin":
            run("open", "-a", "Docker")
        else:
            subprocess.Popen(
                [
                    str(
                        Path(os.environ["ProgramFiles"])
                        / "Docker/Docker/Docker Desktop.exe"
                    )
                ]
            )
        for i in range(60):
            try:
                docker()
                break
            except subprocess.CalledProcessError:
                time.sleep(2)
        else:
            raise RuntimeError("Docker startup timeout")
