import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

(L / "endpoints.json").write_text(
    json.dumps(
        {
            "host": f"http://127.0.0.1:{C.get('port', 18080)}",
            "android": f"http://10.0.2.2:{C.get('port', 18080)}",
        },
        indent=2,
    )
)
