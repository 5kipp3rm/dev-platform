import json
import shutil
from pathlib import Path
import pytest
from services.configure import edit, load
from services.registry import discover
from services.render import render

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def project(tmp_path):
    shutil.copytree(ROOT / "adapters", tmp_path / "adapters")
    (tmp_path / "project.json").write_text(
        json.dumps(
            dict(
                database="postgres",
                redis=False,
                mail=False,
                backend="none",
                frontend="none",
                mobile="none",
                port=18080,
            )
        )
    )
    return tmp_path


def test_multi_instance_databases(project):
    edit(
        project,
        "add",
        "primary-db",
        dict(type="database", adapter="postgres", host_port=15432),
    )
    edit(
        project,
        "add",
        "replica-db",
        dict(
            type="database",
            adapter="postgres",
            host_port=15433,
            depends_on=["primary-db"],
        ),
    )
    d = load(project)
    result = render(d, discover(project / "adapters"))

    services = result["compose"]["services"]
    assert "primary-db" in services
    assert "replica-db" in services
    assert services["primary-db"]["ports"] == ["127.0.0.1:15432:5432"]
    assert services["replica-db"]["ports"] == ["127.0.0.1:15433:5432"]
    assert services["replica-db"]["depends_on"] == ["primary-db"]
