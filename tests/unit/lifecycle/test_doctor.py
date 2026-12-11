from unittest.mock import patch

from lifecycle import doctor

C = dict(execution="wsl", container_runtime="docker-engine", runtime="compose")


def test_wrong_shell_reports_without_docker(tmp_path):
    with patch.object(doctor, "docker") as docker:
        checks = doctor.diagnose(C, tmp_path, "windows")
    docker.assert_not_called()
    assert any(
        c["status"] == "FAIL" and "mise run doctor" in c["detail"] for c in checks
    )
    assert any(c["name"] == "docker" and c["status"] == "SKIPPED" for c in checks)


def test_missing_tools_and_daemon_failure(tmp_path):
    with (
        patch.object(doctor.shutil, "which", return_value=None),
        patch.object(doctor, "docker", side_effect=RuntimeError("offline")),
    ):
        checks = doctor.diagnose(C, tmp_path, "wsl")
    assert any(c["name"] == "python" and c["status"] == "FAIL" for c in checks)
    assert checks[-1]["detail"] == "offline"
