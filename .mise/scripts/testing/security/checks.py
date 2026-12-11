import json

from service_common import *


def security_check():
    _, _ = live()
    data = json.loads((ROOT / "infrastructure/compose/compose.json").read_text())
    assert all(
        port.startswith("127.0.0.1:")
        for svc in data["services"].values()
        for port in svc.get("ports", [])
    )
