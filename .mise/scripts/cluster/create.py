import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

if M != "none":
    from lifecycle.ownership import record, verify

    docker()
    if (L / "owned").exists():
        verify(R, C)
    from lifecycle.daemon_ownership import verify_resources

    present = verify_resources(R, C, out)
    if M == "k3d" and exists() and not present:
        raise RuntimeError("Cluster has no verified owner containers")
    if present:
        owned()
    elif M == "k3d":
        run(
            "k3d",
            "cluster",
            "create",
            "--config",
            "infrastructure/k3d/cluster.json",
        )
    if M == "k3d" and not verify_resources(R, C, out):
        raise RuntimeError("Created cluster has no verified owner containers")
    record(R, C)
    if M == "k3d":
        K.write_text(out("k3d", "kubeconfig", "get", N))
        K.chmod(0o600)
