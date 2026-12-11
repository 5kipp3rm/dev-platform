import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".mise/scripts"))
from database.backup import backup, checksum
from database.publication import publish, resolve
from database.restore import restore


def test_legacy(tmp_path):
    assert resolve(tmp_path) == (tmp_path / "latest.dump", None)


def test_atomic_pointer_failure(tmp_path, monkeypatch):
    old = tmp_path / "123.dump"
    old.write_bytes(b"old")
    publish(tmp_path, old, checksum(old))
    original = Path.replace

    def fail(self, target):
        if target.name == "latest.json":
            raise OSError("simulated publication failure")
        return original(self, target)

    monkeypatch.setattr(Path, "replace", fail)

    def db(*args, **kw):
        if args[0] == "pg_dump":
            kw["stdout"].write(b"new")

    with pytest.raises(OSError):
        backup(tmp_path, db)
    assert resolve(tmp_path) == (old, checksum(old))
    assert not list(tmp_path.glob("*.tmp"))


@pytest.mark.parametrize(
    "name,digest",
    [
        ("../123.dump", "a" * 64),
        ("bad.dump", "a" * 64),
        ("123.dump", "bad"),
        ("123.dump", "z" * 64),
    ],
)
def test_invalid_manifest(tmp_path, name, digest):
    (tmp_path / "latest.json").write_text(json.dumps({"file": name, "sha256": digest}))
    with pytest.raises(ValueError):
        resolve(tmp_path)


def test_manifest_digest_controls_restore(tmp_path):
    p = tmp_path / "123.dump"
    p.write_bytes(b"old")
    publish(tmp_path, p, checksum(p))
    path, digest = resolve(tmp_path)
    p.write_bytes(b"corrupt")
    p.with_suffix(".sha256").write_text(checksum(p))
    with pytest.raises(SystemExit):
        restore(path, lambda *a, **kw: pytest.fail("must not restore"), digest)


@pytest.mark.parametrize("name", ["latest.json", "latest.dump"])
def test_dangling_symlink_refused(tmp_path, name):
    try:
        (tmp_path / name).symlink_to(tmp_path / "missing")
    except OSError:
        pytest.skip("Symlink unavailable")
    with pytest.raises(ValueError, match="symlink"):
        resolve(tmp_path)
