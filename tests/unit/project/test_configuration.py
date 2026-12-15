import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / ".mise/scripts"))
from project.configuration import validate_project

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


def test_valid():
    validate_project(BASE)
    validate_project({**BASE, "directory_structure": "monorepo"})
    validate_project({**BASE, "directory_structure": "domain-driven"})


@pytest.mark.parametrize(
    "changes",
    [
        dict(name="../escape"),
        dict(name=12),
        dict(backend="invalid"),
        dict(port=True),
        dict(port="18080"),
        dict(port=65534),
        dict(port=1023),
        dict(redis="false"),
        dict(mail=None),
        dict(runtime="none"),
        dict(backend="none"),
        dict(execution="windows"),
        dict(wsl_distribution="Ubuntu"),
        dict(wsl_distribution=None),
        dict(directory_structure="invalid"),
    ],
)
def test_invalid(changes):
    with pytest.raises(ValueError):
        validate_project({**BASE, **changes})


def test_mobile_only():
    validate_project(
        {
            **BASE,
            "backend": "none",
            "frontend": "none",
            "database": "none",
            "redis": False,
            "runtime": "none",
            "container_runtime": "none",
            "mobile": "android",
        }
    )


def test_empty():
    with pytest.raises(ValueError, match="at least one"):
        validate_project(
            {
                **BASE,
                "backend": "none",
                "frontend": "none",
                "database": "none",
                "redis": False,
                "runtime": "none",
                "container_runtime": "none",
            }
        )


def test_not_object():
    with pytest.raises(ValueError):
        validate_project([])
