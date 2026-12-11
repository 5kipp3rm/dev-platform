import sys
import shutil
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

if "--yes" not in sys.argv:
    raise SystemExit("Requires --yes")
if M != "none":
    owned(allow_absent=True)
    if M == "k3d" and exists():
        run("k3d", "cluster", "delete", N)
    elif M == "compose":
        compose("down", "--volumes")
shutil.rmtree(L / "backups", ignore_errors=True)
