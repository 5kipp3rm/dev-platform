import sys
from pathlib import Path
from unittest.mock import patch

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / ".mise/scripts"
sys.path.insert(0, str(SCRIPTS))
from lifecycle import status
from system.execution import guidance, require_execution

C = dict(execution="wsl", container_runtime="docker-desktop-wsl", runtime="compose")


def test_windows_wsl_guidance():
    msg = guidance(
        dict(C, wsl_distribution="Ubuntu"),
        r"H:\Development\my project",
        "windows",
    )
    assert "wsl.exe -d Ubuntu --cd" in msg and "mise run status" in msg


def test_matching_execution():
    assert guidance(C, ".", "wsl") is None


def test_other_mismatch():
    assert "wsl terminal" in guidance(C, ".", "macos")


def test_mutation_guard():
    with (
        patch("system.execution.detect", return_value="windows"),
        pytest.raises(SystemExit, match="wsl.exe"),
    ):
        require_execution(C, ".")


@pytest.mark.parametrize("owned", [False, True])
def test_status_wrong_shell_never_calls_docker(tmp_path, owned):
    if owned:
        (tmp_path / "owned").touch()
    with (
        patch.object(status, "C", C),
        patch.object(status, "M", "compose"),
        patch.object(status, "L", tmp_path),
        patch("system.execution.detect", return_value="windows"),
        patch.object(status, "docker") as docker,
    ):
        assert status.main() == 2
        docker.assert_not_called()


def test_status_before_create(tmp_path):
    with (
        patch.object(status, "C", C),
        patch.object(status, "M", "compose"),
        patch.object(status, "L", tmp_path),
        patch("system.execution.detect", return_value="wsl"),
        patch.object(status, "docker") as docker,
    ):
        assert status.main() == 0
        docker.assert_not_called()


def test_status_owned(tmp_path):
    (tmp_path / "owned").touch()
    with (
        patch.object(status, "C", C),
        patch.object(status, "M", "compose"),
        patch.object(status, "L", tmp_path),
        patch("system.execution.detect", return_value="wsl"),
        patch.object(status, "owned") as docker,
        patch.object(status, "compose") as compose,
    ):
        assert status.main() == 0
        docker.assert_called_once()
        compose.assert_called_once_with("ps")


def test_wrong_distribution_blocks_create(monkeypatch):
    from system.selection import validate

    monkeypatch.setenv("WSL_DISTRO_NAME", "Other")
    with (
        patch("system.selection.detect", return_value="wsl"),
        pytest.raises(ValueError, match="Wrong WSL distribution"),
    ):
        validate(dict(C, wsl_distribution="Ubuntu"), actual=True)


def test_correct_distribution_allows_create(monkeypatch):
    from system.selection import validate

    monkeypatch.setenv("WSL_DISTRO_NAME", "Ubuntu")
    with patch("system.selection.detect", return_value="wsl"):
        validate(dict(C, wsl_distribution="Ubuntu"), actual=True)
