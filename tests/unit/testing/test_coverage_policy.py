import pytest

from .test_coverage import load


def test_branch_gate(tmp_path):
    p = tmp_path / "coverage.xml"
    p.write_text('<coverage branches-valid="10" branches-covered="8"/>')
    assert load("coverage_policy").evaluate(p, "branch", {"branch_minimum": 80}) == (
        80,
        80,
    )


def test_critical_missing_fails(tmp_path):
    p = tmp_path / "coverage.xml"
    p.write_text("<coverage/>")
    with pytest.raises(ValueError, match="Missing critical"):
        load("coverage_policy").evaluate(p, "critical", {"critical_minimum": 95})


def test_unknown_mode(tmp_path):
    p = tmp_path / "coverage.xml"
    p.write_text("<coverage/>")
    with pytest.raises(ValueError, match="Unknown"):
        load("coverage_policy").evaluate(p, "unknown", {})


CRITICAL = [
    "common.py",
    "system/selection.py",
    "system/execution.py",
    "cluster/destroy.py",
    "lifecycle/purge.py",
    "database/restore.py",
    "lifecycle/operation.py",
    "lifecycle/ownership.py",
    "lifecycle/daemon_ownership.py",
    "lifecycle/kube_identity.py",
    "database/backup.py",
    "database/publication.py",
    "lifecycle/snapshot.py",
]


@pytest.mark.parametrize(
    "bad",
    [
        "negative",
        "duplicate-line",
        "empty",
        "duplicate-class",
        "zero-line",
        None,
    ],
)
def test_critical_evidence_validation(tmp_path, bad):
    import xml.etree.ElementTree as ET

    root = ET.Element("coverage")
    for name in CRITICAL:
        cls = ET.SubElement(root, "class", filename=name)
        lines = ET.SubElement(cls, "lines")
        if name == "common.py" and bad == "empty":
            continue
        ET.SubElement(
            lines,
            "line",
            number="0" if name == "common.py" and bad == "zero-line" else "1",
            hits="-1" if name == "common.py" and bad == "negative" else "1",
        )
        if name == "common.py" and bad == "duplicate-line":
            ET.SubElement(lines, "line", number="1", hits="1")
        if name == "common.py" and bad == "duplicate-class":
            root.append(cls)
    p = tmp_path / "coverage.xml"
    ET.ElementTree(root).write(p)
    if bad:
        with pytest.raises(ValueError, match="critical coverage"):
            load("coverage_policy").evaluate(p, "critical", {"critical_minimum": 95})
    else:
        assert load("coverage_policy").evaluate(
            p, "critical", {"critical_minimum": 95}
        ) == (100, 95)
