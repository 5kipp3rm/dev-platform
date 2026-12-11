import json


def configure(root, c):
    base = root / ".mise/tasks/testing"
    active = ["platform"]
    for group, key in [
        ("backend", "backend"),
        ("frontend", "frontend"),
        ("database", "database"),
        ("redis", "redis"),
        ("mailpit", "mail"),
        ("mobile", "mobile"),
    ]:
        if c[key] not in ("none", False, None):
            active.append(group)
        else:
            import shutil

            shutil.rmtree(base / group, ignore_errors=True)
    if c["runtime"] == "compose":
        active += ["docker", "compose", "networking", "security"]
        for name in ("helm", "kubernetes"):
            (base / (name + ".toml")).unlink(missing_ok=True)
    elif c["runtime"] == "k3d":
        active += ["docker", "helm", "kubernetes"]
        (base / "compose.toml").unlink(missing_ok=True)
        for name in ("networking", "security"):
            (base / (name + ".toml")).unlink(missing_ok=True)
    else:
        for name in (
            "docker",
            "compose",
            "networking",
            "security",
            "helm",
            "kubernetes",
        ):
            (base / (name + ".toml")).unlink(missing_ok=True)
    if c["mobile"] in ("android", "ios"):
        other = "ios" if c["mobile"] == "android" else "android"
        (base / "mobile" / (other + ".toml")).unlink(missing_ok=True)
        p = base / "mobile/test.toml"
        d = [
            "mise run test:mobile:" + x
            for x in (c["mobile"], "unit", "coverage", "connectivity")
        ]
        p.write_text('["test:mobile"]\nrun = ' + json.dumps(d) + "\n")
    (root / ".mise/tasks/lifecycle/test.toml").write_text(
        '["test"]\nrun = ' + json.dumps(["mise run test:" + x for x in active]) + "\n"
    )

    ci = root / ".mise/tasks/ci/checks.toml"
    if ci.exists():
        import tomllib

        command = tomllib.loads(ci.read_text())["ci:checks"]["run"]
        for component in ("backend", "frontend", "mobile"):
            if c[component] != "none":
                command += f" test:{component}:unit test:{component}:coverage"
        ci.write_text('["ci:checks"]\nrun = ' + json.dumps(command) + "\n")
