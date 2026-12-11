"""Edit desired service configuration atomically; never mutate live resources."""

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lifecycle.operation import operation_lock

from services.registry import discover, from_legacy, order


def load(root):
    path = root / "services.json"
    if path.is_symlink():
        raise ValueError("Unsafe service registry")
    return (
        json.loads(path.read_text(encoding="utf-8"))
        if path.exists()
        else from_legacy(
            json.loads((root / "project.json").read_text(encoding="utf-8"))
        )
    )


def save(root, document):
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=root, delete=False
        ) as stream:
            temp = Path(stream.name)
            json.dump(document, stream, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, root / "services.json")
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def edit(root, action, name, definition=None):
    with operation_lock(root):
        document = load(root)
        adapters = discover(root / "adapters")
        order(document, adapters)
        services = document["services"]
        if action == "add":
            if name in services:
                raise ValueError("Service already exists")
            services[name] = definition
        elif action == "remove":
            if name not in services:
                raise ValueError("Unknown service")
            del services[name]
        else:
            raise ValueError("Unknown action")
        order(document, adapters)
        save(root, document)
    return document


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    add = sub.add_parser("add")
    add.add_argument("--name", required=True)
    add.add_argument("--type", required=True)
    add.add_argument("--provider", required=True)
    add.add_argument("--port", type=int)
    add.add_argument("--depends-on", action="append", default=[])
    remove = sub.add_parser("remove")
    remove.add_argument("name")
    sub.add_parser("list")
    args = parser.parse_args()
    root = Path.cwd()
    try:
        if args.action == "list":
            document = load(root)
            order(document, discover(root / "adapters"))
        else:
            definition = (
                dict(
                    type=args.type,
                    adapter=args.provider,
                    depends_on=args.depends_on,
                    host_port=args.port,
                )
                if args.action == "add"
                else None
            )
            document = edit(root, args.action, args.name, definition)
        print(
            json.dumps(
                {
                    "mode": "desired-state-only",
                    "services": document["services"],
                },
                indent=2,
            )
        )
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
