"""Show logs for a configured service."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import M, compose, kube, owned


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Service name to show logs")
    args = parser.parse_args()
    owned()
    if M == "k3d":
        kube("logs", f"deployment/{args.name}", "--tail=100")
    else:
        compose("logs", "--tail=100", args.name)


if __name__ == "__main__":
    main()
