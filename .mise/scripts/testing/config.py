import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def load(root=ROOT):
    settings = json.loads((root / "testing.json").read_text())
    project = root / "project.json"
    return (
        json.loads(project.read_text()) if project.exists() else {},
        settings,
    )


def selected(project, service):
    key = {"postgres": "database"}.get(service, service)
    value = project.get(key)
    return (
        value == "postgres"
        if service == "postgres"
        else value not in (None, False, "none")
    )


def endpoint(project, settings, service):
    spec = settings["services"][service]
    port = project["port"] + spec["offset"]
    if not 1024 <= port <= 65535:
        raise ValueError("Invalid service port")
    return f"http://127.0.0.1:{port}{spec['path']}"
