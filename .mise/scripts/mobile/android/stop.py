import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

if C.get("mobile") in ("android", "both"):
    raise SystemExit(
        "Stop the selected simulator in its host UI; no broad device shutdown"
    )
