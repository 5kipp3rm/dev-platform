import json
import subprocess
import urllib.request

from config import endpoint


def http(project, settings, service):
    with urllib.request.urlopen(
        endpoint(project, settings, service),
        timeout=settings["timeout_seconds"],
    ) as response:
        if response.status != 200:
            raise AssertionError(f"{service}: HTTP {response.status}")
        return response.read()


def backend(project, settings):
    assert json.loads(http(project, settings, "backend"))["status"] == "ok"


def frontend(project, settings):
    assert b"<html" in http(project, settings, "frontend").lower()


def mail(project, settings):
    assert isinstance(json.loads(http(project, settings, "mail"))["messages"], list)


def compose_probe(root, project, settings, service, args, expected):
    command = [
        "docker",
        "compose",
        "-p",
        project["name"],
        "-f",
        str(root / "infrastructure/compose/compose.json"),
        "exec",
        "-T",
        service,
        *args,
    ]
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
        timeout=settings["timeout_seconds"],
    )
    assert result.stdout.strip() == expected, result.stdout
