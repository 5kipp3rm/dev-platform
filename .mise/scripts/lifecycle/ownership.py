"""Bind the local ownership marker to a specific checkout and runtime.

This is a local guard, not proof of ownership of daemon resources.
"""

import json
import os
from pathlib import Path


def identity(root, config):
    return {
        "version": 1,
        "root": os.path.normcase(str(Path(root).resolve())),
        "name": config["name"],
        "runtime": config["runtime"],
        "container_runtime": config["container_runtime"],
    }


def verify(root, config):
    marker = Path(root) / ".local/owned"
    if marker.is_symlink() or marker.parent.is_symlink():
        raise RuntimeError("Unsafe ownership marker")
    try:
        actual = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RuntimeError(
            "Ownership marker missing, invalid or legacy; inspect resources before migration"
        ) from exc
    if actual != identity(root, config):
        raise RuntimeError("Ownership marker does not match checkout or runtime")


def record(root, config):
    marker = Path(root) / ".local/owned"
    if marker.is_symlink() or marker.parent.is_symlink():
        raise RuntimeError("Unsafe ownership marker")
    if marker.exists():
        verify(root, config)
        return
    marker.parent.mkdir(exist_ok=True)
    # Exclusive creation prevents replacing another claimant's marker.
    with marker.open("x", encoding="utf-8") as stream:
        json.dump(identity(root, config), stream)
        stream.flush()
        os.fsync(stream.fileno())
