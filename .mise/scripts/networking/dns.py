import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

if M == "k3d" and "postgres" in services():
    kube("exec", "statefulset/postgres", "--", "getent", "hosts", "postgres")
