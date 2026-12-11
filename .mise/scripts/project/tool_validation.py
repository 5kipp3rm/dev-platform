"""Validate generated tool declarations and optionally exercise native mise."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import tomllib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from project.tool_catalog import selected_tools


def validate(root):
    config_path = root / "project.json"
    config = (
        json.loads(config_path.read_text(encoding="utf-8"))
        if config_path.exists()
        else {}
    )
    expected = selected_tools(config)
    actual = tomllib.loads((root / "mise.toml").read_text(encoding="utf-8"))["tools"]
    missing = sorted(set(expected) - set(actual))
    drift = sorted(
        k for k in expected.keys() & actual.keys() if expected[k] != actual[k]
    )
    extra = sorted(set(actual) - set(expected))
    if missing or drift or extra:
        raise ValueError(
            f"Tool catalog mismatch: missing={missing}, changed={drift}, extra={extra}"
        )
    return actual


def native(root, runner=subprocess.run):
    validate(root)
    for args in [("install",), ("tasks", "ls")]:
        runner(["mise", *args], cwd=root, check=True, timeout=900)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", action="store_true")
    args = parser.parse_args()
    root = Path.cwd()
    print(json.dumps(validate(root), indent=2))
    if args.native:
        native(root)


if __name__ == "__main__":
    main()
