import pytest
from config import endpoint, load, selected
from selection import validate


@pytest.mark.parametrize(
    "service,value,expected",
    [
        ("backend", "go", True),
        ("backend", "none", False),
        ("redis", True, True),
        ("redis", False, False),
        ("postgres", "postgres", True),
        ("postgres", "none", False),
    ],
)
def test_selected(service, value, expected):
    assert (
        selected(
            {("database" if service == "postgres" else service): value},
            service,
        )
        == expected
    )


def test_endpoint():
    _, s = load()
    assert endpoint({"port": 18080}, s, "backend") == "http://127.0.0.1:18080/health"
    with pytest.raises(ValueError):
        endpoint({"port": 65535}, s, "frontend")


@pytest.mark.parametrize(
    "execution,provider",
    [
        ("windows", "docker-desktop"),
        ("wsl", "docker-engine"),
        ("wsl", "docker-desktop-wsl"),
        ("macos", "colima"),
        ("linux", "docker-engine"),
    ],
)
def test_compatible(execution, provider):
    validate(
        {
            "execution": execution,
            "container_runtime": provider,
            "runtime": "compose",
        }
    )


def test_incompatible():
    with pytest.raises(ValueError):
        validate(
            {
                "execution": "windows",
                "container_runtime": "colima",
                "runtime": "compose",
            }
        )
