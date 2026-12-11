import pytest
from config import load, selected, endpoint


def test_load(tmp_path):
    (tmp_path / "testing.json").write_text("{}")
    assert load(tmp_path) == ({}, {})
    (tmp_path / "project.json").write_text('{"port":1024}')
    assert load(tmp_path) == ({"port": 1024}, {})


@pytest.mark.parametrize(
    "project,service,expected",
    [
        ({}, "backend", False),
        ({"backend": "go"}, "backend", True),
        ({"backend": "none"}, "backend", False),
        ({"database": "postgres"}, "postgres", True),
        ({"database": "sqlite"}, "postgres", False),
        ({"mobile": False}, "mobile", False),
    ],
)
def test_selected(project, service, expected):
    assert selected(project, service) is expected


@pytest.mark.parametrize("port", [1024, 65535])
def test_endpoint_valid(port):
    assert (
        endpoint(
            {"port": port},
            {"services": {"api": {"offset": 0, "path": "/health"}}},
            "api",
        )
        == f"http://127.0.0.1:{port}/health"
    )


@pytest.mark.parametrize("port", [1023, 65536])
def test_endpoint_invalid(port):
    with pytest.raises(ValueError):
        endpoint(
            {"port": port},
            {"services": {"api": {"offset": 0, "path": "/health"}}},
            "api",
        )
