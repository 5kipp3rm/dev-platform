import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

print("Project writable:", os.access(R, os.W_OK))
assert os.access(R, os.W_OK)
