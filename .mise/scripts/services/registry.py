"""Versioned service definitions; no infrastructure mutations or adapter execution."""

import re
from pathlib import Path

import tomllib

NAME = re.compile(r"[a-z][a-z0-9-]{0,62}\Z")
TYPES = {
    "backend",
    "frontend",
    "database",
    "cache",
    "messaging",
    "storage",
    "mobile",
    "integration",
    "observability",
}


def valid_name(value):
    return (
        isinstance(value, str)
        and bool(NAME.fullmatch(value))
        and not value.endswith("-")
    )


def discover(root):
    result = {}
    for path in sorted(Path(root).glob("*/*/adapter.toml")):
        if path.is_symlink() or any(
            p.is_symlink() for p in (path.parent, path.parent.parent)
        ):
            raise ValueError("Symlinked adapter is not allowed")
        with path.open("rb") as stream:
            data = tomllib.load(stream)
        adapter = data.get("adapter", {})
        kind, name = adapter.get("type"), adapter.get("name")
        if kind not in TYPES or not valid_name(name) or adapter.get("api_version") != 1:
            raise ValueError(f"Invalid adapter contract: {path}")
        if (kind, name) != (path.parent.parent.name, path.parent.name):
            raise ValueError(f"Adapter path mismatch: {path}")
        result[f"{kind}/{name}"] = dict(
            adapter,
            **({"container": data["container"]} if "container" in data else {}),
        )
    return result


def order(document, adapters):
    if (
        not isinstance(document, dict)
        or document.get("schema_version") != 1
        or type(document.get("schema_version")) is not int
    ):
        raise ValueError("Unsupported service schema")
    services = document.get("services")
    if not isinstance(services, dict):
        raise ValueError("services must be an object")
    ports = set()
    for name, service in services.items():
        if not valid_name(name) or not isinstance(service, dict):
            raise ValueError("Invalid service definition")
        kind, adapter = service.get("type"), service.get("adapter")
        if (
            not isinstance(kind, str)
            or not isinstance(adapter, str)
            or f"{kind}/{adapter}" not in adapters
        ):
            raise ValueError(f"Unknown adapter for {name}")
        deps = service.get("depends_on", [])
        if (
            not isinstance(deps, list)
            or any(not isinstance(d, str) or d not in services for d in deps)
            or len(set(deps)) != len(deps)
        ):
            raise ValueError(f"Invalid dependencies for {name}")
        port = service.get("host_port")
        if port is not None:
            if type(port) is not int or not 1024 <= port <= 65535 or port in ports:
                raise ValueError(f"Invalid or conflicting host port for {name}")
            ports.add(port)
        schema_mgmt = service.get("schemaManagement")
        if schema_mgmt is not None:
            if not isinstance(schema_mgmt, dict):
                raise ValueError(f"Invalid schemaManagement definition for {name}")
            strategy = schema_mgmt.get("strategy")
            if strategy not in (
                "declarative-yaml",
                "versioned-sql",
                "application-managed",
                "external",
                None,
            ):
                raise ValueError(f"Invalid schema management strategy for {name}")
    done, active, result = set(), set(), []

    def visit(name):
        if name in active:
            raise ValueError(f"Dependency cycle at {name}")
        if name in done:
            return
        active.add(name)
        for dep in sorted(services[name].get("depends_on", [])):
            visit(dep)
        active.remove(name)
        done.add(name)
        result.append(name)

    for name in sorted(services):
        visit(name)
    return result


def from_legacy(config):
    services = {}

    def add(name, kind, adapter, **kwargs):
        services[name] = dict(type=kind, adapter=adapter, **kwargs)

    if config["database"] == "postgres":
        add("postgres", "database", "postgres")
    if config["redis"]:
        add("redis", "cache", "redis")
    if config["mail"]:
        add("mail", "integration", "mailpit", host_port=config["port"] + 2)
    if config["backend"] != "none":
        add(
            "backend",
            "backend",
            config["backend"],
            host_port=config["port"],
            depends_on=["postgres"] if "postgres" in services else [],
        )
    if config["frontend"] != "none":
        add(
            "frontend",
            "frontend",
            config["frontend"],
            host_port=config["port"] + 1,
            depends_on=["backend"] if "backend" in services else [],
        )
    if config["mobile"] != "none":
        add("mobile", "mobile", "expo", target=config["mobile"])
    return {"schema_version": 1, "services": services}
