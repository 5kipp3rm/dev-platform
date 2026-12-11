import tomllib
from project.tool_catalog import render, selected_tools


def test_catalog_base():
    assert tomllib.loads(render({}))["tools"]["trivy"] == "0.77.0"
    assert "helm" not in selected_tools({})


def test_catalog_selected():
    tools = tomllib.loads(render(dict(backend="go", frontend="react", runtime="k3d")))[
        "tools"
    ]
    assert {
        "go",
        "node",
        "helm",
        "kubectl",
        "go:golang.org/x/vuln/cmd/govulncheck",
    } <= tools.keys()
