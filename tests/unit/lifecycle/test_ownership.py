import pytest
from lifecycle.ownership import record, verify

CONFIG = {
    "name": "sample",
    "runtime": "compose",
    "container_runtime": "docker-engine",
}


def test_record_and_verify(tmp_path):
    record(tmp_path, CONFIG)
    verify(tmp_path, CONFIG)
    record(tmp_path, CONFIG)


@pytest.mark.parametrize(
    "key,value",
    [("name", "other"), ("runtime", "k3d"), ("container_runtime", "colima")],
)
def test_mismatch(tmp_path, key, value):
    record(tmp_path, CONFIG)
    with pytest.raises(RuntimeError, match="does not match"):
        verify(tmp_path, dict(CONFIG, **{key: value}))
    with pytest.raises(RuntimeError):
        record(tmp_path, dict(CONFIG, **{key: value}))


def test_legacy_and_missing(tmp_path):
    with pytest.raises(RuntimeError):
        verify(tmp_path, CONFIG)
    (tmp_path / ".local").mkdir()
    (tmp_path / ".local/owned").touch()
    with pytest.raises(RuntimeError):
        record(tmp_path, CONFIG)


def test_copied_marker(tmp_path):
    import shutil

    a = tmp_path / "a"
    b = tmp_path / "b"
    a.mkdir()
    b.mkdir()
    record(a, CONFIG)
    shutil.copytree(a / ".local", b / ".local")
    with pytest.raises(RuntimeError):
        verify(b, CONFIG)


def test_symlink_marker(tmp_path):
    record(tmp_path, CONFIG)
    marker = tmp_path / ".local/owned"
    outside = tmp_path / "outside"
    marker.rename(outside)
    try:
        marker.symlink_to(outside)
    except OSError:
        pytest.skip("symlinks unavailable")
    with pytest.raises(RuntimeError, match="Unsafe"):
        verify(tmp_path, CONFIG)
    with pytest.raises(RuntimeError, match="Unsafe"):
        record(tmp_path, CONFIG)
