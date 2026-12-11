import shutil
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

for x in (
    (["docker"] if M != "none" else [])
    + (["k3d", "kubectl", "helm", "tilt"] if M == "k3d" else [])
    + (["npm", "npx"] if C.get("mobile", "none") != "none" else [])
):
    if not shutil.which(x):
        raise RuntimeError("Missing " + x)
