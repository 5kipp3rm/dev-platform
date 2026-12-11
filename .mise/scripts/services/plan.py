"""Read-only service plan; legacy projects are projected without rewriting files."""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from services.registry import discover, from_legacy, order


def main(root=Path(".")):
    registry = root / "services.json"
    document = (
        json.loads(registry.read_text(encoding="utf-8"))
        if registry.exists()
        else from_legacy(
            json.loads((root / "project.json").read_text(encoding="utf-8"))
        )
    )
    adapters = discover(root / "adapters")
    print(
        json.dumps(
            {
                "mode": "preview-only",
                "order": order(document, adapters),
                "services": document["services"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    main()
