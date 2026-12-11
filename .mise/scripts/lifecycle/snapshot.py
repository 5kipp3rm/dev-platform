"""Publish a snapshot only after its contents have been copied and verified."""

import shutil
import tempfile
import time
from pathlib import Path


def snapshot(root, local, run):
    from database.publication import resolve
    from database.backup import checksum

    run("mise", "run", "database:backup")
    parent = local / "snapshots"
    parent.mkdir(parents=True, exist_ok=True)
    if parent.is_symlink():
        raise RuntimeError("Unsafe snapshot directory")
    with tempfile.TemporaryDirectory(prefix=".pending-", dir=parent) as temporary:
        folder = Path(temporary) / "snapshot"
        folder.mkdir()
        shutil.copy2(root / "project.json", folder)
        shutil.copytree(root / "infrastructure", folder / "infrastructure")
        path, digest = resolve(local / "backups")
        if path.exists() or digest is not None:
            if digest is None:
                digest = path.with_suffix(".sha256").read_text().strip()
            if path.is_symlink() or not path.is_file():
                raise RuntimeError("Invalid snapshot backup")
            shutil.copy2(path, folder / "latest.dump")
            if checksum(folder / "latest.dump") != digest:
                raise RuntimeError("Snapshot backup checksum mismatch")
            (folder / "latest.sha256").write_text(digest)
        destination = parent / str(time.time_ns())
        if destination.exists():
            raise RuntimeError("Snapshot destination already exists")
        folder.rename(destination)
        return destination


if __name__ == "__main__":
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from common import R, L, run

    snapshot(R, L, run)
