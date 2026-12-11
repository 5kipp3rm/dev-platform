from unittest.mock import Mock

import pytest
from database.backup import checksum
from database.publication import publish
from lifecycle.snapshot import snapshot


@pytest.fixture
def project(tmp_path):
    (tmp_path / "project.json").write_text("{}")
    (tmp_path / "infrastructure").mkdir()
    (tmp_path / "infrastructure/config").write_text("config")
    local = tmp_path / ".local"
    local.mkdir()
    return tmp_path, local


@pytest.mark.parametrize("mode", ["none", "valid", "corrupt", "missing"])
def test_snapshot(project, mode):
    root, local = project
    run = Mock()
    if mode != "none":
        backups = local / "backups"
        backups.mkdir()
        path = backups / "123.dump"
        path.write_bytes(b"backup")
        publish(backups, path, checksum(path))
        if mode == "corrupt":
            path.write_bytes(b"bad")
        if mode == "missing":
            path.unlink()
    if mode in ("corrupt", "missing"):
        with pytest.raises(RuntimeError):
            snapshot(root, local, run)
        assert not list((local / "snapshots").iterdir())
    else:
        result = snapshot(root, local, run)
        assert (result / "infrastructure/config").read_text() == "config"
        assert (result / "latest.dump").exists() == (mode == "valid")
        if mode == "valid":
            assert (result / "latest.dump").read_bytes() == b"backup"
    run.assert_called_once_with("mise", "run", "database:backup")


def test_backup_failure(project):
    root, local = project
    with pytest.raises(RuntimeError):
        snapshot(root, local, Mock(side_effect=RuntimeError("failed")))
    assert not (local / "snapshots").exists()
