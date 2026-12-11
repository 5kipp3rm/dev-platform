"""Publish immutable backup generations using one atomic manifest replacement."""

import json
import os
import tempfile
from pathlib import Path


def publish(folder, history, digest):
    fd, name = tempfile.mkstemp(prefix="manifest-", suffix=".tmp", dir=folder)
    tmp = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"file": history.name, "sha256": digest}, stream)
            stream.flush()
            os.fsync(stream.fileno())
        tmp.replace(folder / "latest.json")
    finally:
        tmp.unlink(missing_ok=True)


def resolve(folder):
    manifest = folder / "latest.json"
    if folder.is_symlink() or manifest.is_symlink():
        raise ValueError("Backup directory or manifest symlink refused")
    if not manifest.exists():
        legacy = folder / "latest.dump"
        if legacy.is_symlink():
            raise ValueError("Backup symlink refused")
        return legacy, None  # legacy installations
    data = json.loads(manifest.read_text(encoding="utf-8"))
    name, digest = data["file"], data["sha256"]
    if (
        not isinstance(name, str)
        or not name.endswith(".dump")
        or not name[:-5].isdigit()
    ):
        raise ValueError("Invalid backup generation")
    if (
        not isinstance(digest, str)
        or len(digest) != 64
        or any(c not in "0123456789abcdef" for c in digest)
    ):
        raise ValueError("Invalid backup digest")
    path = folder / name
    if path.is_symlink():
        raise ValueError("Backup symlink refused")
    return path, digest
