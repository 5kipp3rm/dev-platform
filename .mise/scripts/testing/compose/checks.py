from service_common import *


def compose_check():
    p, _ = live()
    command(
        "docker",
        "compose",
        "-p",
        p["name"],
        "-f",
        str(ROOT / "infrastructure/compose/compose.json"),
        "config",
        "--quiet",
    )
