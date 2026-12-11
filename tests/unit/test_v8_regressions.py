import json
import subprocess
import sys
from pathlib import Path

import pytest
import tomllib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".mise/scripts"))
from system.execution import guidance
from testing.coverage_modules import missing
from testing.coverage_policy import evaluate


def test_wrong_wsl_distribution(monkeypatch):
    monkeypatch.setenv("WSL_DISTRO_NAME", "Debian")
    assert "Ubuntu" in guidance(
        {"execution": "wsl", "wsl_distribution": "Ubuntu"}, ".", "wsl"
    )


def test_branch_threshold(tmp_path):
    p = tmp_path / "c.xml"
    p.write_text('<coverage branches-valid="10" branches-covered="8"/>')
    assert evaluate(p, "branch", {"branch_minimum": 80}) == (80, 80)


def test_empty_branch_report(tmp_path):
    p = tmp_path / "c.xml"
    p.write_text('<coverage branches-valid="0" branches-covered="0"/>')
    with pytest.raises(ValueError):
        evaluate(p, "branch", {"branch_minimum": 80})


def test_critical_missing(tmp_path):
    p = tmp_path / "c.xml"
    p.write_text("<coverage/>")
    with pytest.raises(ValueError, match="Missing critical"):
        evaluate(p, "critical", {})


def test_missing_module(tmp_path):
    p = tmp_path / ".mise/scripts/example.py"
    p.parent.mkdir(parents=True)
    p.touch()
    assert missing(tmp_path) == ["example.py"]
    q = tmp_path / "tests/unit/test_example.py"
    q.parent.mkdir(parents=True)
    q.touch()
    assert missing(tmp_path) == []


@pytest.mark.parametrize(
    "backend,frontend,mobile,runtime",
    [
        ("python", "react", "none", "compose"),
        ("go", "none", "none", "k3d"),
        ("none", "none", "android", "none"),
        ("node", "vue", "both", "compose"),
    ],
)
def test_generated_project(tmp_path, backend, frontend, mobile, runtime):
    c = dict(
        name="acceptance-probe",
        backend=backend,
        frontend=frontend,
        mobile=mobile,
        runtime=runtime,
        execution="linux",
        container_runtime="none" if runtime == "none" else "docker-engine",
        database="postgres" if backend != "none" else "none",
        redis=backend != "none",
        mail=False,
        port=18080,
    )
    f = tmp_path / "config.json"
    f.write_text(json.dumps(c))
    dest = tmp_path / "generated"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "setup.py"),
            "--config",
            str(f),
            "--output",
            str(dest),
        ],
        check=True,
        cwd=ROOT,
    )
    tasks = {}
    for p in (dest / ".mise/tasks").rglob("*.toml"):
        tasks.update(tomllib.loads(p.read_text()))
    assert "test:mailpit" not in tasks
    assert ("test:backend" in tasks) == (backend != "none")
    assert ("test:mobile:ios" in tasks) == (mobile in ("ios", "both"))
    assert ("test:helm" in tasks) == (runtime == "k3d")
    assert ("test:compose" in tasks) == (runtime == "compose")
    if runtime != "none":
        data = json.loads(
            (dest / "infrastructure/kubernetes/resources.json").read_text()
        )
        assert any(o["kind"] == "StatefulSet" for o in data["items"])
        assert all(o["metadata"]["name"] for o in data["items"])
