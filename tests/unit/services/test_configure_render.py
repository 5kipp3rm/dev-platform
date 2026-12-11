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


def test_add_remove_and_render(project):
    edit(
        project,
        "add",
        "analytics",
        dict(type="database", adapter="postgres", host_port=15432),
    )
    edit(
        project,
        "add",
        "cache",
        dict(type="cache", adapter="redis", depends_on=["analytics"]),
    )
    d = load(project)
    result = render(d, discover(project / "adapters"))
    assert set(result["compose"]["volumes"]) == {
        "postgres-data",
        "analytics-data",
    }
    assert result["compose"]["services"]["analytics"]["ports"] == [
        "127.0.0.1:15432:5432"
    ]
    assert result["compose"]["services"]["cache"]["depends_on"] == ["analytics"]
    assert (
        len([x for x in result["kubernetes"]["items"] if x["kind"] == "StatefulSet"])
        == 2
    )
    before = (project / "services.json").read_bytes()
    with pytest.raises(ValueError):
        edit(project, "remove", "analytics")
    assert (project / "services.json").read_bytes() == before
    edit(project, "remove", "cache")
    edit(project, "remove", "analytics")
    assert set(load(project)["services"]) == {"postgres"}


@pytest.mark.parametrize(
    "action,name,definition",
    [
        ("add", "postgres", {}),
        ("add", "bad", {"type": "database", "adapter": "unknown"}),
        ("remove", "missing", None),
        ("other", "x", None),
    ],
)
def test_invalid_edits(project, action, name, definition):
    with pytest.raises(ValueError):
        edit(project, action, name, definition)
    assert not (project / "services.json").exists()


def test_unsupported_render(project):
    d = edit(project, "add", "api", dict(type="backend", adapter="go"))
    with pytest.raises(ValueError, match="no declarative"):
        render(d, discover(project / "adapters"))


@pytest.mark.parametrize(
    "contract",
    [
        {},
        {"image": "redis:latest", "port": 6379},
        {"image": "redis:7", "port": True},
        {"image": "redis:7", "port": 6379, "mount": "../../etc"},
        {"image": "redis:7", "port": 6379, "environment": {"bad": "x"}},
    ],
)
def test_invalid_contract(contract):
    with pytest.raises(ValueError):
        render(
            {
                "schema_version": 1,
                "services": {"cache": {"type": "cache", "adapter": "redis"}},
            },
            {"cache/redis": {"container": contract}},
        )
