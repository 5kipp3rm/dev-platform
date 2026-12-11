"""Render a standalone preview of declarative container adapters; no deployment."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from services.configure import load
from services.registry import discover, order


def render(document, adapters):
    compose = {"services": {}, "volumes": {}}
    objects = []
    for name in order(document, adapters):
        service = document["services"][name]
        adapter = adapters[f"{service['type']}/{service['adapter']}"]
        contract = adapter.get("container")
        if not isinstance(contract, dict):
            raise ValueError(f"{name}: adapter has no declarative container contract")
        image, port = contract.get("image"), contract.get("port")
        if (
            not isinstance(image, str)
            or not re.fullmatch(r"[a-zA-Z0-9./_-]+:[a-zA-Z0-9._-]+", image)
            or image.endswith(":latest")
            or type(port) is not int
            or not 1 <= port <= 65535
        ):
            raise ValueError(f"{name}: invalid image or port contract")
        env = contract.get("environment", {})
        if not isinstance(env, dict) or any(
            not isinstance(v, str) or not re.fullmatch(r"[A-Z_][A-Z0-9_]*", k)
            for k, v in env.items()
        ):
            raise ValueError("Invalid environment contract")
        c = {"image": image, "environment": env.copy()}
        deps = service.get("depends_on", [])
        if deps:
            c["depends_on"] = deps
        if service.get("host_port") is not None:
            c["ports"] = [f"127.0.0.1:{service['host_port']}:{port}"]
        labels = {"app.kubernetes.io/name": name}
        container = {
            "name": name,
            "image": image,
            "ports": [{"containerPort": port}],
            "env": [{"name": k, "value": v} for k, v in env.items()],
        }
        pod = {"containers": [container]}
        spec = {
            "replicas": 1,
            "selector": {"matchLabels": labels},
            "template": {"metadata": {"labels": labels}, "spec": pod},
        }
        workload = "Deployment"
        svc = {
            "selector": labels,
            "ports": [{"port": port, "targetPort": port}],
        }
        mount = contract.get("mount")
        if mount is not None:
            if (
                not isinstance(mount, str)
                or not re.fullmatch(r"/[a-zA-Z0-9/_-]+", mount)
                or ".." in mount
            ):
                raise ValueError("Invalid mount path")
            claim = name + "-data"
            if len(claim) > 63:
                raise ValueError("Persistent service name too long")
            compose["volumes"][claim] = {}
            c["volumes"] = [f"{claim}:{mount}"]
            objects.append(
                {
                    "apiVersion": "v1",
                    "kind": "PersistentVolumeClaim",
                    "metadata": {"name": claim},
                    "spec": {
                        "accessModes": ["ReadWriteOnce"],
                        "resources": {"requests": {"storage": "1Gi"}},
                    },
                }
            )
            pod["volumes"] = [
                {"name": "data", "persistentVolumeClaim": {"claimName": claim}}
            ]
            container["volumeMounts"] = [{"name": "data", "mountPath": mount}]
            workload = "StatefulSet"
            spec["serviceName"] = name
            svc["clusterIP"] = "None"
        compose["services"][name] = c
        objects.extend(
            [
                {
                    "apiVersion": "apps/v1",
                    "kind": workload,
                    "metadata": {"name": name},
                    "spec": spec,
                },
                {
                    "apiVersion": "v1",
                    "kind": "Service",
                    "metadata": {"name": name},
                    "spec": svc,
                },
            ]
        )
    return {
        "mode": "preview-only",
        "compose": compose,
        "kubernetes": {"apiVersion": "v1", "kind": "List", "items": objects},
        "limitations": [
            "No live deployment or ownership labels",
            "Kubernetes host exposure and dependency readiness not implemented",
            "Adapter images and environment are local development examples",
        ],
    }


def main():
    root = Path.cwd()
    print(json.dumps(render(load(root), discover(root / "adapters")), indent=2))


if __name__ == "__main__":
    main()
