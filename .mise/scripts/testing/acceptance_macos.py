import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from system.selection import detect

if __name__ == "__main__":
    if detect() != "macos":
        raise SystemExit("Requires real " + "macos" + " host")
    c = json.loads(Path("project.json").read_text())
    if c["execution"] != "macos":
        raise SystemExit("Project execution mismatch")
    if not c["name"].startswith("acceptance-"):
        raise SystemExit("Use a disposable acceptance-* project")
    for step in (
        "bootstrap",
        "create",
        "status",
        "verify",
        "test",
        "backup",
        "stop",
        "start",
        "restart",
        "recreate",
        "destroy",
    ):
        subprocess.run(["mise", "run", step], check=True, timeout=1800)
