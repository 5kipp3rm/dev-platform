"""Start a configured service."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import deploy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="Service name to start")
    args = parser.parse_args()
    print(f"Starting service: {args.name}")
    deploy(args.name)
    print(f"Service {args.name} started successfully.")


if __name__ == "__main__":
    main()
