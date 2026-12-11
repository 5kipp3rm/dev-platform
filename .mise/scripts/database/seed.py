import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

if "postgres" in services():
    db(
        "psql",
        "-U",
        "dev",
        "-d",
        "dev",
        "-v",
        "ON_ERROR_STOP=1",
        "-c",
        "INSERT INTO local_smoke VALUES (1) ON CONFLICT DO NOTHING",
    )
