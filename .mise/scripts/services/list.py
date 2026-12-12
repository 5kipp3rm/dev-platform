"""List configured services in dependency execution order."""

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
    ordered = order(document, adapters)
    print("Configured services (startup order):")
    for name in ordered:
        svc = document["services"][name]
        print(
            f"  - {name} ({svc['type']}/{svc['adapter']}) deps: {svc.get('depends_on', [])}"
        )


if __name__ == "__main__":
    main()
