"""Fail closed on foreign Docker resources sharing the configured project name."""

import hashlib
import json

from lifecycle.ownership import identity

LABEL = "io.dev-platform.owner"


def token(root, config):
    return hashlib.sha256(
        json.dumps(identity(root, config), sort_keys=True).encode()
    ).hexdigest()


def label_compose(compose, owner):
    for group in ("services", "networks", "volumes"):
        for resource in compose.get(group, {}).values():
            resource.setdefault("labels", {})[LABEL] = owner
    compose.setdefault("networks", {}).setdefault("default", {}).setdefault(
        "labels", {}
    )[LABEL] = owner


def verify_resources(root, config, out):
    """Return whether matching resources exist; reject any unlabeled or foreign resource."""
    owner = token(root, config)
    if config["runtime"] == "compose":
        selector = "label=com.docker.compose.project=" + config["name"]
        kinds = ("container", "network", "volume")
    elif config["runtime"] == "k3d":
        selector = "label=k3d.cluster=" + config["name"]
        kinds = ("container",)
    else:
        raise ValueError("Unsupported ownership runtime")
    present = False
    for kind in kinds:
        ids = out(
            "docker",
            kind,
            "ls",
            "-q",
            *(["-a"] if kind == "container" else []),
            "--filter",
            selector,
        ).splitlines()
        for resource_id in ids:
            data = json.loads(out("docker", kind, "inspect", resource_id))
            if not isinstance(data, list) or len(data) != 1:
                raise RuntimeError("Unexpected Docker inspect response")
            resource = data[0]
            if not isinstance(resource, dict):
                raise RuntimeError("Unexpected Docker inspect resource")
            if kind == "container":
                container_config = resource.get("Config")
                if not isinstance(container_config, dict):
                    raise RuntimeError("Unexpected Docker container config")
                labels = container_config.get("Labels")
            else:
                labels = resource.get("Labels")
            if not isinstance(labels, dict) or labels.get(LABEL) != owner:
                raise RuntimeError(
                    f"Foreign or unlabeled {kind}: {resource_id}; refusing operation"
                )
            present = True
    return present
