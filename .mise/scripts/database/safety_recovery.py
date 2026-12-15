"""Database backup integrity verification and stale lock recovery module."""

import hashlib
import time
from pathlib import Path


def calculate_sha256(file_path: Path) -> str:
    """Calculate SHA-256 digest of a file."""
    sha256_hash = hashlib.sha256()
    with file_path.open("rb") as f:
        for byte_block in iter(lambda: f.read(65536), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def verify_backup_integrity(backup_path: Path, checksum_path: Path) -> bool:
    """Verify backup file against its stored SHA-256 checksum."""
    if not backup_path.exists() or not checksum_path.exists():
        return False
    expected_hash = checksum_path.read_text(encoding="utf-8").strip()
    actual_hash = calculate_sha256(backup_path)
    return expected_hash == actual_hash


def clean_stale_operation_locks(root: Path, max_age_seconds: int = 3600) -> int:
    """Remove stale operation locks older than max_age_seconds."""
    local_dir = root / ".local"
    if not local_dir.exists():
        return 0

    removed_count = 0
    current_time = time.time()
    for lock_file in local_dir.glob("*.lock"):
        if lock_file.is_file():
            file_age = current_time - lock_file.stat().st_mtime
            if file_age > max_age_seconds:
                try:
                    lock_file.unlink()
                    removed_count += 1
                except OSError:
                    pass
    return removed_count
