"""Unit tests for cross-platform container runtime discovery."""

from unittest.mock import patch
from system.runtime_discovery import discover_container_runtimes, select_primary_runtime


@patch("system.runtime_discovery.shutil.which")
def test_discover_container_runtimes_docker_only(mock_which):
    mock_which.side_effect = lambda cmd: "/usr/bin/docker" if cmd == "docker" else None
    runtimes = discover_container_runtimes()
    assert len(runtimes) == 1
    assert runtimes[0]["name"] == "docker"
    assert runtimes[0]["binary"] == "/usr/bin/docker"

    primary = select_primary_runtime()
    assert primary is not None
    assert primary["name"] == "docker"


@patch("system.runtime_discovery.shutil.which")
def test_discover_container_runtimes_none(mock_which):
    mock_which.return_value = None
    runtimes = discover_container_runtimes()
    assert len(runtimes) == 0

    primary = select_primary_runtime()
    assert primary is None
