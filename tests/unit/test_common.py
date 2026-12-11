from unittest.mock import patch

import common
import pytest


@pytest.mark.parametrize(
    "present,exists,allow,ok",
    [
        (True, True, False, True),
        (False, True, True, False),
        (False, False, False, False),
        (False, False, True, True),
    ],
)
def test_k3d_ownership(present, exists, allow, ok):
    with (
        patch.object(common, "M", "k3d"),
        patch.object(common, "docker"),
        patch.object(common, "exists", return_value=exists),
        patch("lifecycle.ownership.verify"),
        patch("lifecycle.daemon_ownership.verify_resources", return_value=present),
    ):
        if ok:
            common.owned(allow_absent=allow)
        else:
            with pytest.raises(RuntimeError, match="no verified"):
                common.owned(allow_absent=allow)


@pytest.mark.parametrize("method,guard", [("compose", "owned"), ("kube", "owned_kube")])
def test_command_guard(method, guard):
    with (
        patch.object(common, guard, side_effect=RuntimeError("foreign")),
        patch.object(common, "run") as run,
    ):
        with pytest.raises(RuntimeError, match="foreign"):
            getattr(common, method)("get")
        run.assert_not_called()


def test_kube_guard_order():
    with (
        patch.object(common, "M", "k3d"),
        patch.object(common, "owned") as owned,
        patch("lifecycle.kube_identity.verify_kubeconfig") as verify,
    ):
        common.owned_kube()
        owned.assert_called_once_with()
        verify.assert_called_once_with(common.K, common.N, common.out)


def test_kube_wrong_runtime():
    with (
        patch.object(common, "M", "compose"),
        pytest.raises(RuntimeError, match="requires k3d"),
    ):
        common.owned_kube()
