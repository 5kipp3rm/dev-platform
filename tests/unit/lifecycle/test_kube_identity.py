from unittest.mock import Mock

import pytest
from lifecycle.kube_identity import verify_kubeconfig


@pytest.mark.parametrize(
    "local,remote,ok",
    [
        ("config\n", "config", True),
        ("foreign", "config", False),
        ("", "", False),
        (None, "config", False),
    ],
)
def test_identity(tmp_path, local, remote, ok):
    path = tmp_path / "config"
    if local is not None:
        path.write_text(local)
    out = Mock(return_value=remote)
    if ok:
        verify_kubeconfig(path, "project", out)
        out.assert_called_once_with("k3d", "kubeconfig", "get", "project")
    else:
        with pytest.raises(RuntimeError):
            verify_kubeconfig(path, "project", out)


def test_symlink(tmp_path):
    target = tmp_path / "target"
    target.write_text("config")
    path = tmp_path / "config"
    path.symlink_to(target)
    with pytest.raises(RuntimeError):
        verify_kubeconfig(path, "project", Mock())
