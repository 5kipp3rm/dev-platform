import json
import shutil
from pathlib import Path
import pytest
from services.configure import edit, load
from services.registry import discover
from services.render import render

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture
def multidb_project(tmp_path):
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


def test_multidb_compose_generation(multidb_project):
    edit(
        multidb_project,
        "add",
        "db-primary",
        dict(type="database", adapter="postgres", host_port=15432),
    )
    edit(
        multidb_project,
        "add",
        "db-analytics",
        dict(
            type="database",
            adapter="postgres",
            host_port=15433,
            depends_on=["db-primary"],
        ),
    )
    edit(
        multidb_project,
        "add",
        "cache-redis",
        dict(type="cache", adapter="redis", host_port=16379, depends_on=["db-primary"]),
    )

    document = load(multidb_project)
    rendered = render(document, discover(multidb_project / "adapters"))

    services = rendered["compose"]["services"]
    volumes = rendered["compose"]["volumes"]

    assert "db-primary" in services
    assert "db-analytics" in services
    assert "cache-redis" in services

    assert services["db-primary"]["ports"] == ["127.0.0.1:15432:5432"]
    assert services["db-analytics"]["ports"] == ["127.0.0.1:15433:5432"]
    assert services["cache-redis"]["ports"] == ["127.0.0.1:16379:6379"]

    assert "db-primary-data" in volumes
    assert "db-analytics-data" in volumes

    assert services["db-analytics"]["depends_on"] == ["db-primary"]
    assert services["cache-redis"]["depends_on"] == ["db-primary"]
