from pathlib import Path

import pytest
from services.registry import discover, from_legacy, order

ROOT = Path(__file__).resolve().parents[3]
ADAPTERS = discover(ROOT / "adapters")


def service(kind="backend", adapter="go", **kw):
    return dict(type=kind, adapter=adapter, **kw)


def doc(**services):
    return dict(schema_version=1, services=services)


def test_multiple_instances():
    d = doc(
        api=service(depends_on=["db2", "db1"]),
        db1=service("database", "postgres"),
        db2=service("database", "postgres"),
        ui=service("frontend", "react", depends_on=["api"]),
        ui2=service("frontend", "vue"),
    )
    assert order(d, ADAPTERS) == ["db1", "db2", "api", "ui", "ui2"]


@pytest.mark.parametrize(
    "d",
    [
        doc(api=service(depends_on=["api"])),
        doc(api=service(depends_on=["missing"])),
        doc(api=service(adapter="missing")),
        doc(api=service(host_port=8000), other=service(host_port=8000)),
        doc(api=service(host_port=True)),
        doc(api=service(depends_on="api")),
        doc(**{"../bad": service()}),
        {"schema_version": True, "services": {}},
        doc(
            api=service(depends_on=["other"]),
            other=service(depends_on=["api"]),
        ),
    ],
)
def test_invalid(d):
    with pytest.raises(ValueError):
        order(d, ADAPTERS)


def test_legacy():
    d = from_legacy(
        dict(
            database="postgres",
            redis=True,
            mail=True,
            backend="go",
            frontend="react",
            mobile="both",
            port=18080,
        )
    )
    assert order(d, ADAPTERS) == [
        "postgres",
        "backend",
        "frontend",
        "mail",
        "mobile",
        "redis",
    ]
    assert d["services"]["mobile"]["target"] == "both"


def test_path_mismatch(tmp_path):
    p = tmp_path / "database" / "bad" / "adapter.toml"
    p.parent.mkdir(parents=True)
    p.write_text('[adapter]\nname="postgres"\ntype="database"\napi_version=1\n')
    with pytest.raises(ValueError):
        discover(tmp_path)
