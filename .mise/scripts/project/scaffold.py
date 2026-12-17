import json
import shutil
from pathlib import Path

from lifecycle.daemon_ownership import LABEL, label_compose, token

SOURCE = Path(__file__).resolve().parents[3]


def install(root):
    shutil.copytree(
        SOURCE / ".mise",
        root / ".mise",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    shutil.copytree(SOURCE / "infrastructure", root / "infrastructure")
    shutil.copytree(SOURCE / "adapters", root / "adapters")
    shutil.copytree(SOURCE / ".github", root / ".github")
    shutil.copytree(
        SOURCE / "tests",
        root / "tests",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    for name in (
        "testing.json",
        "requirements-test.txt",
        "pyproject.toml",
        "setup.py",
        "README.md",
        "requirements-quality.txt",
        "DEVELOPMENT-PROGRESS.md",
        "DEVELOPMENT-PLATFORM-GUIDE.md",
        "RUNNER-SETUP.md",
    ):
        src_file = SOURCE / name
        if src_file.exists():
            shutil.copy2(src_file, root / name)


def infrastructure(root, c, compose, manifests, tilt):
    owner = token(root, c)
    label_compose(compose, owner)
    raw = root / "infrastructure/kubernetes"
    raw.mkdir(exist_ok=True)
    (raw / "resources.json").write_text(
        json.dumps({"apiVersion": "v1", "kind": "List", "items": manifests}, indent=2)
    )
    groups = {}
    for obj in manifests:
        name = obj["metadata"]["name"].removesuffix("-data")
        groups.setdefault(name, []).append(obj)
    (root / "infrastructure/helm/values.json").write_text(
        json.dumps({"components": groups}, indent=2)
    )
    ports = []
    for obj in manifests:
        if obj["kind"] == "Service" and obj["spec"].get("type") == "NodePort":
            name = obj["metadata"]["name"]
            offset = {"backend": 0, "frontend": 1, "mail": 2}[name]
            ports.append(
                {
                    "port": f"127.0.0.1:{c['port'] + offset}:{obj['spec']['ports'][0]['nodePort']}",
                    "nodeFilters": ["server:0"],
                }
            )
    (root / "infrastructure/k3d/cluster.json").write_text(
        json.dumps(
            {
                "apiVersion": "k3d.io/v1alpha5",
                "kind": "Simple",
                "metadata": {"name": c["name"]},
                "servers": 1,
                "ports": ports,
                "options": {
                    "runtime": {
                        "labels": [
                            {
                                "label": LABEL + "=" + owner,
                                "nodeFilters": [
                                    "server:*",
                                    "agent:*",
                                    "loadbalancer",
                                ],
                            }
                        ]
                    },
                    "kubeconfig": {
                        "updateDefaultKubeconfig": False,
                        "switchCurrentContext": False,
                    },
                },
            },
            indent=2,
        )
    )
    # Compose paths are relative to its own directory.
    for svc in compose["services"].values():
        if "build" in svc:
            svc["build"] = "../../" + svc["build"].removeprefix("./")
            svc["develop"]["watch"][0]["path"] = svc["build"]
    (root / "infrastructure/compose/compose.json").write_text(
        json.dumps(compose, indent=2)
    )
    (root / "Tiltfile").write_text(
        f'allow_k8s_contexts("k3d-{c["name"]}")\n'
        + 'k8s_yaml(helm("infrastructure/helm/local", values=["infrastructure/helm/values.json"]))\n'
        + "\n".join(tilt)
        + "\n"
    )
