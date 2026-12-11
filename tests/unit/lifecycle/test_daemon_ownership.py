import json

import pytest
from lifecycle.daemon_ownership import LABEL, label_compose, token, verify_resources

CONFIG = {
    "name": "demo",
    "runtime": "compose",
    "container_runtime": "docker-engine",
}


def test_label_compose(tmp_path):
    data = {"services": {"app": {}}, "volumes": {"db": {}}}
    owner = token(tmp_path, CONFIG)
    label_compose(data, owner)
    for group in data.values():
        for resource in group.values():
            assert resource["labels"][LABEL] == owner
    assert token(tmp_path / "other", CONFIG) != owner


@pytest.mark.parametrize("kind", ["container", "network", "volume"])
@pytest.mark.parametrize("foreign", [False, True])
def test_resource_inspection(tmp_path, kind, foreign):
    def out(*args):
        if args[2] == "ls":
            assert args[-1] == "label=com.docker.compose.project=demo"
            return "id" if args[1] == kind else ""
        labels = {LABEL: "foreign" if foreign else token(tmp_path, CONFIG)}
        return json.dumps(
            [
                (
                    {"Config": {"Labels": labels}}
                    if kind == "container"
                    else {"Labels": labels}
                )
            ]
        )

    if foreign:
        with pytest.raises(RuntimeError, match="Foreign"):
            verify_resources(tmp_path, CONFIG, out)
    else:
        assert verify_resources(tmp_path, CONFIG, out)


def test_empty_and_k3d(tmp_path):
    assert not verify_resources(tmp_path, CONFIG, lambda *a: "")
    config = dict(CONFIG, runtime="k3d")

    def out(*args):
        assert args[1] == "container"
        if args[2] == "ls":
            assert args[-1] == "label=k3d.cluster=demo"
            return "id"
        return json.dumps([{"Config": {"Labels": {LABEL: token(tmp_path, config)}}}])

    assert verify_resources(tmp_path, config, out)


def test_invalid_inspect(tmp_path):
    with pytest.raises(RuntimeError, match="Unexpected"):
        verify_resources(tmp_path, CONFIG, lambda *a: "id" if a[2] == "ls" else "[]")


@pytest.mark.parametrize("response", ["[null]", "[1]", "[[]]"])
def test_malformed_resource(tmp_path, response):
    with pytest.raises(RuntimeError, match="Unexpected"):
        verify_resources(
            tmp_path, CONFIG, lambda *a: "id" if a[2] == "ls" else response
        )


def test_unknown_runtime(tmp_path):
    with pytest.raises(ValueError, match="Unsupported"):
        verify_resources(
            tmp_path,
            dict(CONFIG, runtime="unknown"),
            lambda *a: pytest.fail("executed"),
        )


@pytest.mark.parametrize("config", [None, [], 1, "bad"])
def test_malformed_container_config(tmp_path, config):
    with pytest.raises(RuntimeError, match="Unexpected Docker container config"):
        verify_resources(
            tmp_path,
            CONFIG,
            lambda *a: "id" if a[2] == "ls" else json.dumps([{"Config": config}]),
        )
