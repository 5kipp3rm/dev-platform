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

if C.get("mobile") in ("android", "both"):
    if not shutil.which("adb"):
        raise RuntimeError("Install host SDK first")
    run("npm", "install", cwd=R / "mobile")
