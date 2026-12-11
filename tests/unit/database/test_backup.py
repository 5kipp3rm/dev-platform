import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".mise/scripts"))
from database.backup import backup, checksum


def test_backup_history(tmp_path):
    def db(*args, **kwargs):
        if args[0] == "pg_dump":
            kwargs["stdout"].write(b"archive")
        else:
            assert kwargs["stdin"].read() == b"archive"

    history = backup(tmp_path, db)
    assert history.read_bytes() == b"archive"
    from database.publication import resolve

    assert resolve(tmp_path) == (history, checksum(history))
    assert history.with_suffix(".sha256").read_text() == checksum(history)
    assert not list(tmp_path.glob("*.tmp"))


@pytest.mark.parametrize("failure", ["dump", "empty", "validate"])
def test_failure_preserves_previous(tmp_path, failure):
    old = tmp_path / "latest.dump"
    old.write_bytes(b"old")

    def db(*args, **kw):
        if args[0] == "pg_dump":
            if failure == "dump":
                raise RuntimeError("dump failed")
            if failure != "empty":
                kw["stdout"].write(b"new")
        elif failure == "validate":
            raise RuntimeError("invalid archive")

    with pytest.raises(RuntimeError):
        backup(tmp_path, db)
    assert old.read_bytes() == b"old"
    assert not list(tmp_path.glob("*.tmp"))
