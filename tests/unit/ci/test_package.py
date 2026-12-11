import hashlib
import json
import subprocess
import zipfile

import pytest

from .test_checks import load


def test_tracked_source_only(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=tmp_path, text=True).strip()

    git("init")
    git("config", "user.email", "test@example.invalid")
    git("config", "user.name", "Test")
    (tmp_path / "tracked.txt").write_text("source")
    for name in ("DEVELOPMENT-PROGRESS.md", "DEVELOPMENT-PLATFORM-GUIDE.md"):
        (tmp_path / name).write_text("documentation")
    git(
        "add",
        "tracked.txt",
        "DEVELOPMENT-PROGRESS.md",
        "DEVELOPMENT-PLATFORM-GUIDE.md",
    )
    git("commit", "-m", "initial")
    (tmp_path / "secret.txt").write_text("untracked")
    load("package").main(tmp_path)
    folder = tmp_path / "reports/release"
    metadata = json.loads((folder / "source.json").read_text())
    assert metadata["commit"] == git("rev-parse", "HEAD")
    assert (
        metadata["sha256"]
        == hashlib.sha256((folder / "source.zip").read_bytes()).hexdigest()
    )
    with zipfile.ZipFile(folder / "source.zip") as z:
        assert set(z.namelist()) == {
            "tracked.txt",
            "DEVELOPMENT-PROGRESS.md",
            "DEVELOPMENT-PLATFORM-GUIDE.md",
        }


def test_failed_package_invalidates_manifest(tmp_path):
    folder = tmp_path / "reports/release"
    folder.mkdir(parents=True)
    (folder / "source.json").write_text("{}")

    def fail(*a, **kw):
        raise subprocess.CalledProcessError(1, a)

    with pytest.raises(subprocess.CalledProcessError):
        load("package").main(tmp_path, fail)
    assert not (folder / "source.json").exists()


def test_package_lock(tmp_path):
    module = load("package")
    with module.operation_lock(tmp_path, "package.lock"):
        with pytest.raises(RuntimeError, match="holds the lock"):
            module.main(tmp_path)


def test_missing_docs_blocks_package(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=tmp_path, text=True).strip()

    git("init")
    git("config", "user.email", "test@example.invalid")
    git("config", "user.name", "Test")
    (tmp_path / "tracked.txt").write_text("source")
    git("add", "tracked.txt")
    git("commit", "-m", "initial")
    with pytest.raises(ValueError, match="documentation"):
        load("package").main(tmp_path)
    assert not (tmp_path / "reports/release/source.json").exists()
