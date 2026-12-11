import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [
    str(root / ".mise/scripts"),
    str(root / ".mise/scripts/testing"),
    str(root / ".mise/scripts/system"),
]

import pytest
from config import load, selected


def pytest_collection_modifyitems(items):
    project, _ = load()
    groups = {
        "backend": "backend",
        "frontend": "frontend",
        "database": "postgres",
        "redis": "redis",
        "mailpit": "mail",
        "mobile": "mobile",
        "docker": None,
        "compose": None,
        "networking": None,
        "security": None,
    }
    for item in items:
        rel = item.path.relative_to(root / "tests")
        group = rel.parts[0]
        if group not in groups:
            continue
        item.add_marker(pytest.mark.integration)
        key = groups[group]
        if not project:
            item.add_marker(
                pytest.mark.skip(
                    reason="Source template: generate a project for service tests"
                )
            )
        elif key and not selected(project, key):
            item.add_marker(pytest.mark.skip(reason="Service not selected"))
        elif (
            group in ("docker", "compose", "networking", "security")
            and project["runtime"] == "none"
        ):
            item.add_marker(pytest.mark.skip(reason="No container runtime selected"))
        elif group == "compose" and project["runtime"] != "compose":
            item.add_marker(pytest.mark.skip(reason="Compose not selected"))
        elif (
            group == "mobile"
            and rel.stem in ("test_android", "test_ios")
            and project["mobile"] not in (rel.stem[5:], "both")
        ):
            item.add_marker(pytest.mark.skip(reason="Mobile target not selected"))
