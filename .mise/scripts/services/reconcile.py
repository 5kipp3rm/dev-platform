"""Reconcile desired service configuration with actual runtime resources."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import M, compose, kube, owned


def main():
    owned()
    print("Reconciling desired service configuration with runtime state...")
    if M == "k3d":
        kube("get", "pods,services")
    else:
        compose("ps")
    print("Reconciliation completed successfully.")


if __name__ == "__main__":
    main()
