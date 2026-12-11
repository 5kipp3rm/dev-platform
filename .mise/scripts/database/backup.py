"""Create a validated, checksummed PostgreSQL backup without replacing a good backup on failure."""

import hashlib
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def backup(folder, db):
    folder.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix="backup-", suffix=".tmp", dir=folder)
    os.close(fd)
    tmp = Path(name)
    try:
        with tmp.open("wb") as f:
            db("pg_dump", "-U", "dev", "-d", "dev", "-Fc", stdout=f)
        if not tmp.stat().st_size:
            raise RuntimeError("Empty backup refused")
        with tmp.open("rb") as f:
            db("pg_restore", "-l", stdin=f, stdout=subprocess.DEVNULL)
        digest = checksum(tmp)
        history = folder / (str(time.time_ns()) + ".dump")
        from database.publication import publish

        with tmp.open("r+b") as stream:
            os.fsync(stream.fileno())
        tmp.replace(history)
        history.with_suffix(".sha256").write_text(digest)
        publish(folder, history, digest)
        return history
    finally:
        tmp.unlink(missing_ok=True)


def main():
    from common import L, db, services

    if "postgres" in services():
        backup(L / "backups", db)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    main()
