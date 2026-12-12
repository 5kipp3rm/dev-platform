"""Stop a configured service."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import M, compose, kube, owned


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Service name to stop")
    args = parser.parse_args()
    print(f"Stopping service: {args.name}")
    owned()
    if M == "k3d":
        kube("delete", "deployment", args.name, "--ignore-not-found=true")
    else:
        compose("stop", args.name)
    print(f"Service {args.name} stopped.")


if __name__ == "__main__":
    main()
