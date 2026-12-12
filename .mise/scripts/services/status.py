"""Check status of a configured service."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import M, compose, kube, owned


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Service name to check status")
    args = parser.parse_args()
    owned()
    if M == "k3d":
        kube("get", "pod", "-l", f"app.kubernetes.io/name={args.name}")
    else:
        compose("ps", args.name)


if __name__ == "__main__":
    main()
