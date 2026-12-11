import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

if "redis" in services():
    if M == "k3d":
        kube("exec", "deployment/redis", "--", "redis-cli", "ping")
    else:
        compose("exec", "-T", "redis", "redis-cli", "ping")
http("mail")
