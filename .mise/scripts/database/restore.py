"""Validate backup integrity before issuing a transactional restore."""

import sys
from pathlib import Path


def restore(path, db, expected=None):
    from database.backup import checksum

    sidecar = path.with_suffix(".sha256")
    if path.is_symlink() or (expected is None and sidecar.is_symlink()):
        raise SystemExit("Backup symlink refused")
    if expected is None and sidecar.is_file():
        expected = sidecar.read_text().strip()
    if not path.is_file() or expected is None or checksum(path) != expected:
        raise SystemExit("Backup checksum missing or invalid; restore refused")
    with path.open("rb") as f:
        db(
            "pg_restore",
            "-U",
            "dev",
            "-d",
            "dev",
            "--clean",
            "--if-exists",
            "--single-transaction",
            "--exit-on-error",
            stdin=f,
        )


def main():
    from common import L, db, services

    if "postgres" in services():
        from database.publication import resolve

        path, digest = resolve(L / "backups")
        restore(path, db, digest)


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    main()
