import json
import subprocess

import pytest
from project.tool_catalog import render
from project.tool_validation import native, validate


@pytest.fixture
def project(tmp_path):
    config = dict(backend="go", runtime="k3d")
    (tmp_path / "project.json").write_text(json.dumps(config))
    (tmp_path / "mise.toml").write_text(render(config))
    return tmp_path


def test_validate(project):
    assert validate(project)["trivy"] == "0.77.0"


@pytest.mark.parametrize(
    "replacement", ["", 'trivy = "0.60.0"', 'trivy = "0.77.0"\nextra = "1"']
)
def test_drift(project, replacement):
    p = project / "mise.toml"
    p.write_text(p.read_text().replace('"trivy" = "0.77.0"', replacement))
    with pytest.raises(ValueError, match="catalog mismatch"):
        validate(project)


def test_native_sequence(project):
    calls = []
    native(project, lambda args, **kwargs: calls.append((args, kwargs)))
    assert [x[0][1:] for x in calls] == [["install"], ["tasks", "ls"]]
    assert all(x[1]["check"] and x[1]["cwd"] == project for x in calls)


def test_native_failure_stops(project):
    calls = []

    def fail(args, **kwargs):
        calls.append(args)
        raise subprocess.CalledProcessError(1, args)

    with pytest.raises(subprocess.CalledProcessError):
        native(project, fail)
    assert len(calls) == 1
