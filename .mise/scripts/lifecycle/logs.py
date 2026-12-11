import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

if M != "none":
    owned()
    if M == "k3d":
        for n in services():
            kube("logs", "deployment/" + n, "--tail=100")
    else:
        compose("logs", "--tail=100")
