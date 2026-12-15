"""Unit tests for shell and path normalization utilities."""

from system.shell_normalization import (
    normalize_path,
    get_preferred_shell,
    wrap_command_for_shell,
)


def test_normalize_path():
    path = normalize_path("foo/bar")
    assert isinstance(path, str)
    assert len(path) > 0


def test_get_preferred_shell():
    shell = get_preferred_shell()
    assert isinstance(shell, str)
    assert len(shell) > 0


def test_wrap_command_for_shell():
    cmd = ["echo", "hello"]
    wrapped = wrap_command_for_shell(cmd)
    assert wrapped == ["echo", "hello"]

    empty_wrapped = wrap_command_for_shell([])
    assert empty_wrapped == []
