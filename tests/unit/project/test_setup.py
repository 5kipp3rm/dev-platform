"""Exercise the actual generator, not mocked file writes."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
import tomllib

ROOT = Path(__file__).resolve().parents[3]
BASE = dict(
    name="demo",
    backend="go",
    frontend="react",
    mobile="none",
    database="postgres",
    redis=True,
    mail=False,
    runtime="compose",
    port=18080,
    execution="linux",
    container_runtime="docker-engine",
)


@pytest.mark.parametrize(
    "runtime,backend,frontend",
    [
        ("compose", "go", "react"),
        ("k3d", "python", "vue"),
        ("compose", "node", "vanilla"),
    ],
)
def test_generated_project(tmp_path, runtime, backend, frontend):
    config = tmp_path / "config.json"
    config.write_text(
        json.dumps(
            {
                **BASE,
                "runtime": runtime,
                "backend": backend,
                "frontend": frontend,
            }
        )
    )
    dest = tmp_path / "generated"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "setup.py"),
            "--config",
            str(config),
            "--output",
            str(dest),
        ],
        check=True,
        cwd=ROOT,
        capture_output=True,
    )
    tools = tomllib.loads((dest / "mise.toml").read_text())["tools"]
    assert tools["python"] == "3.12"
    assert ("go:golang.org/x/vuln/cmd/govulncheck" in tools) == (backend == "go")
    if backend == "go":
        assert tools["go:golang.org/x/vuln/cmd/govulncheck"] == "1.1.4"
    tasks = {}
    for path in (dest / ".mise/tasks").rglob("*.toml"):
        for name, task in tomllib.loads(path.read_text()).items():
            assert name not in tasks
            tasks[name] = task
    assert "test:backend:unit" in tasks and "test:database:crud" in tasks
    assert "test:mailpit" not in tasks and "test:mobile" not in tasks
    assert ("test:helm" in tasks) == (runtime == "k3d")
    compose = json.loads((dest / "infrastructure/compose/compose.json").read_text())
    assert compose["services"]["backend"]["ports"] == ["127.0.0.1:18080:8080"]
    assert (dest / "backend/Dockerfile").is_file()
    assert (dest / "frontend/package.json").is_file()
    assert compose["services"]["postgres"]["healthcheck"]
    owner = compose["services"]["backend"]["labels"]["io.dev-platform.owner"]
    assert len(owner) == 64
    assert compose["networks"]["default"]["labels"]["io.dev-platform.owner"] == owner
    assert compose["volumes"]["pgdata"]["labels"]["io.dev-platform.owner"] == owner
    cluster = json.loads((dest / "infrastructure/k3d/cluster.json").read_text())
    assert (
        cluster["options"]["runtime"]["labels"][0]["label"]
        == "io.dev-platform.owner=" + owner
    )
    assert all(
        (dest / "infrastructure/compose" / s["build"]).is_dir()
        for s in compose["services"].values()
        if "build" in s
    )


def test_invalid_does_not_create_directory(tmp_path):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({**BASE, "port": True}))
    dest = tmp_path / "generated"
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "setup.py"),
            "--config",
            str(config),
            "--output",
            str(dest),
        ],
        cwd=ROOT,
        capture_output=True,
    )
    assert result.returncode != 0 and not dest.exists()
