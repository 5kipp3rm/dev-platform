import os
import sys
import json
import subprocess
import pathlib
import time
import urllib.request

R = pathlib.Path(__file__).resolve().parents[2]
os.chdir(R)
C = (
    json.loads((R / "project.json").read_text())
    if (R / "project.json").exists()
    else {}
)
N = C.get("name")
M = C.get("runtime", "none")
L = R / ".local"
K = L / "kubeconfig"
L.mkdir(exist_ok=True)


def run(*a, **kw):
    a = list(map(str, a))
    print("+", *a, flush=True)
    return subprocess.run(a, check=True, **kw)


def out(*a):
    return subprocess.check_output(list(map(str, a)), text=True).strip()


def docker():
    if M == "none":
        return
    sys.path.insert(0, str(R / ".mise/scripts/system"))
    from system.execution import require_execution

    require_execution(C, R)
    if os.getenv("DOCKER_HOST") or os.getenv("DOCKER_CONTEXT"):
        raise RuntimeError("Docker overrides refused")
    ctx = out("docker", "context", "show")
    endpoint = json.loads(out("docker", "context", "inspect", ctx))[0]["Endpoints"][
        "docker"
    ]["Host"]
    if not endpoint.startswith(("unix://", "npipe://")):
        raise RuntimeError("Remote Docker refused")
    provider = C["container_runtime"]
    info = json.loads(out("docker", "info", "--format", "{{json .}}"))
    desktop = "docker desktop" in info.get("OperatingSystem", "").lower()
    if provider.startswith("docker-desktop") and not desktop:
        raise RuntimeError(
            "Selected Docker Desktop but active daemon is not Docker Desktop"
        )
    if provider == "docker-engine" and desktop:
        raise RuntimeError(
            "Selected native Docker Engine but active daemon is Docker Desktop"
        )
    if provider == "colima" and not (ctx.startswith("colima") and "colima" in endpoint):
        raise RuntimeError("Select the local Colima context explicitly")
    if out("docker", "info", "--format", "{{.OSType}}") != "linux":
        raise RuntimeError("Linux containers required")


def compose(*a, **kw):
    owned(allow_absent=True)
    return run(
        "docker",
        "compose",
        "-p",
        N,
        "-f",
        "infrastructure/compose/compose.json",
        *a,
        **kw,
    )


def kube(*a, **kw):
    owned_kube()
    return run("kubectl", "--kubeconfig", K, *a, **kw)


def exists():
    return any(
        x["name"] == N for x in json.loads(out("k3d", "cluster", "list", "-o", "json"))
    )


def owned(allow_absent=False):
    docker()
    from lifecycle.ownership import verify

    verify(R, C)
    from lifecycle.daemon_ownership import verify_resources

    present = verify_resources(R, C, out)
    if M == "k3d" and not present and (exists() or not allow_absent):
        raise RuntimeError("Cluster has no verified owner containers")


def owned_kube():
    if M != "k3d":
        raise RuntimeError("Kubernetes requires k3d runtime")
    owned()
    from lifecycle.kube_identity import verify_kubeconfig

    verify_kubeconfig(K, N, out)


def services():
    return (
        list(
            json.loads((R / "infrastructure/compose/compose.json").read_text())[
                "services"
            ]
        )
        if M != "none"
        else []
    )


def deploy(name):
    if name not in services():
        return
    owned()
    if M == "compose":
        compose("up", "-d", "--build", "--wait", name)
    else:
        owned_kube()
        run(
            "helm",
            "upgrade",
            "--install",
            name,
            "infrastructure/helm/local",
            "-f",
            "infrastructure/helm/values.json",
            "--set",
            "component=" + name,
            "--kubeconfig",
            K,
            "--wait",
            "--timeout",
            "5m",
        )


def db(*a, **kw):
    owned()
    if "postgres" not in services():
        raise RuntimeError("Postgres not selected")
    return (
        kube("exec", "-i", "statefulset/postgres", "--", *a, **kw)
        if M == "k3d"
        else compose("exec", "-T", "postgres", *a, **kw)
    )


def http(name):
    if name not in services():
        return
    offset = {"backend": 0, "frontend": 1, "mail": 2}[name]
    for _ in range(30):
        try:
            with urllib.request.urlopen(
                f"http://127.0.0.1:{C['port'] + offset}/"
                + ("health" if name == "backend" else ""),
                timeout=2,
            ) as res:
                print(name, res.status)
                return
        except OSError:
            time.sleep(1)
    raise RuntimeError("HTTP failed: " + name)
