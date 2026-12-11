import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

if C.get("mobile") in ("ios", "both"):
    run("xcrun", "simctl", "list", "devices", "available")
