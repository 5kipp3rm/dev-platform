"""Unit tests for database safety and recovery module."""

import os
import time
from database.safety_recovery import (
    calculate_sha256,
    verify_backup_integrity,
    clean_stale_operation_locks,
)


def test_verify_backup_integrity(tmp_path):
    backup_file = tmp_path / "test.dump"
    backup_file.write_text("dummy backup content", encoding="utf-8")

    digest = calculate_sha256(backup_file)
    checksum_file = tmp_path / "test.dump.sha256"
    checksum_file.write_text(digest, encoding="utf-8")

    assert verify_backup_integrity(backup_file, checksum_file) is True

    # Test mismatch
    checksum_file.write_text("invalidhash", encoding="utf-8")
    assert verify_backup_integrity(backup_file, checksum_file) is False


def test_clean_stale_operation_locks(tmp_path):
    local_dir = tmp_path / ".local"
    local_dir.mkdir()

    lock_file = local_dir / "test.lock"
    lock_file.write_text("123", encoding="utf-8")

    # Not stale yet
    removed = clean_stale_operation_locks(tmp_path, max_age_seconds=3600)
    assert removed == 0
    assert lock_file.exists()

    # Force old mtime
    old_time = time.time() - 7200
    os.utime(lock_file, (old_time, old_time))

    removed = clean_stale_operation_locks(tmp_path, max_age_seconds=3600)
    assert removed == 1
    assert not lock_file.exists()
