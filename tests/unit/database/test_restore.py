import sys
from pathlib import Path
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".mise/scripts"))
from database.backup import checksum
from database.restore import restore


@pytest.mark.parametrize("case", ["missing", "missing_checksum", "corrupt"])
def test_invalid_backup_never_calls_database(tmp_path, case):
    p = tmp_path / "latest.dump"
    if case != "missing":
        p.write_bytes(b"archive")
    if case == "corrupt":
        p.with_suffix(".sha256").write_text("bad")
    db = Mock()
    with pytest.raises(SystemExit, match="restore refused"):
        restore(p, db)
    db.assert_not_called()


def test_valid_restore(tmp_path):
    p = tmp_path / "latest.dump"
    p.write_bytes(b"archive")
    p.with_suffix(".sha256").write_text(checksum(p))

    def db(*args, **kw):
        assert "--single-transaction" in args and "--exit-on-error" in args
        assert kw["stdin"].read() == b"archive"

    restore(p, db)


@pytest.mark.parametrize("name", ["latest.dump", "latest.sha256"])
def test_restore_symlink_refused(tmp_path, name):
    p = tmp_path / "latest.dump"
    p.write_bytes(b"archive")
    p.with_suffix(".sha256").write_text(checksum(p))
    target = tmp_path / name
    actual = tmp_path / "actual"
    target.rename(actual)
    try:
        target.symlink_to(actual)
    except OSError:
        pytest.skip("Symlink unavailable")
    db = Mock()
    with pytest.raises(SystemExit, match="symlink"):
        restore(p, db)
    db.assert_not_called()
