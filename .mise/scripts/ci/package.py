"""Package the committed source and publish a checksum manifest."""

import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lifecycle.operation import operation_lock


def main(root=Path("."), runner=subprocess.run):
    with operation_lock(root, "package.lock"):
        return _package(root, runner)


def _package(root, runner):
    output = root / "reports/release"
    output.mkdir(parents=True, exist_ok=True)
    manifest = output / "source.json"
    manifest.unlink(missing_ok=True)
    commit = runner(
        ["git", "rev-parse", "HEAD"],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    with tempfile.TemporaryDirectory(dir=output) as directory:
        archive = Path(directory) / "source.zip"
        runner(
            [
                "git",
                "archive",
                "--format=zip",
                f"--output={archive.resolve()}",
                commit,
            ],
            cwd=root,
            check=True,
        )
        with zipfile.ZipFile(archive) as z:
            if not z.namelist() or z.testzip() is not None:
                raise ValueError("Invalid source archive")
            required = {
                "DEVELOPMENT-PROGRESS.md",
                "DEVELOPMENT-PLATFORM-GUIDE.md",
            }
            if not required.issubset(z.namelist()) or any(
                not z.read(name).strip() for name in required
            ):
                raise ValueError("Required release documentation missing or empty")
        with archive.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        metadata = Path(directory) / "source.json"
        metadata.write_text(
            json.dumps(
                {"commit": commit, "sha256": digest, "file": "source.zip"},
                indent=2,
            )
        )
        archive.replace(output / "source.zip")
        metadata.replace(manifest)


if __name__ == "__main__":
    main()
