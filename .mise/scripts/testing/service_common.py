import subprocess
import sys

from config import ROOT, load


def command(*args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True, timeout=180).strip()


def cfg():
    p, s = load()
    assert p, "Generate a project first"
    return p, s


def live():
    p, s = cfg()
    assert p["runtime"] in (
        "compose",
        "k3d",
    ), "Live tests require a container runtime"
    sys.path.insert(0, str(ROOT / ".mise/scripts"))
    from common import owned, owned_kube

    owned_kube() if p["runtime"] == "k3d" else owned()
    return p, s


def exec_service(service, *args):
    p, _ = live()
    if p["runtime"] == "k3d":
        kind = "statefulset" if service == "postgres" else "deployment"
        return command(
            "kubectl",
            "--kubeconfig",
            str(ROOT / ".local/kubeconfig"),
            "exec",
            "-i",
            kind + "/" + service,
            "--",
            *args,
        )
    return command(
        "docker",
        "compose",
        "-p",
        p["name"],
        "-f",
        str(ROOT / "infrastructure/compose/compose.json"),
        "exec",
        "-T",
        service,
        *args,
    )


def sql(q):
    return exec_service(
        "postgres",
        "psql",
        "-U",
        "dev",
        "-d",
        "dev",
        "-At",
        "-v",
        "ON_ERROR_STOP=1",
        "-c",
        q,
    )


def native(service, coverage=False):
    p, _ = cfg()
    d = ROOT / service
    report = ROOT / "reports" / service
    report.mkdir(parents=True, exist_ok=True)
    if service == "backend" and p["backend"] == "go":
        args = ["go", "test", "./..."]
        args += ["-coverprofile=" + str(report / "coverage.out")] if coverage else []
        command(*args, cwd=d)
        if coverage:
            result = command(
                "go",
                "tool",
                "cover",
                "-func=" + str(report / "coverage.out"),
                cwd=d,
            )
            assert float(result.splitlines()[-1].split()[-1].rstrip("%")) >= 80
    elif service == "backend" and p["backend"] == "python":
        args = [sys.executable, "-m", "pytest", "test_server.py"]
        args += (
            [
                "--cov=server",
                "--cov-fail-under=80",
                "--cov-report=xml:" + str(report / "coverage.xml"),
            ]
            if coverage
            else []
        )
        command(*args, cwd=d)
    else:
        command("npm", "run", "coverage" if coverage else "test", cwd=d)
