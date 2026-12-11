import json
import xml.etree.ElementTree as ET
from pathlib import Path


def evaluate(report, mode, settings):
    root = ET.parse(report).getroot()
    if mode == "branch":
        total = int(root.attrib["branches-valid"])
        hits = int(root.attrib["branches-covered"])
        threshold = settings["branch_minimum"]
    elif mode == "critical":
        critical = {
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
        }
        classes = [
            c
            for c in root.findall(".//class")
            if c.attrib["filename"].removeprefix(".mise/scripts/") in critical
        ]
        found = {c.attrib["filename"].removeprefix(".mise/scripts/") for c in classes}
        if found != critical:
            raise ValueError("Missing critical coverage: " + str(critical - found))
        lines = []
        for cls in classes:
            entries = [
                (int(l.attrib["number"]), int(l.attrib["hits"]))
                for l in cls.findall("./lines/line")
            ]
            if (
                not entries
                or any(n <= 0 or h < 0 for n, h in entries)
                or len(dict(entries)) != len(entries)
            ):
                raise ValueError("Invalid critical coverage lines")
            lines.extend(entries)
        if len(classes) != len(critical):
            raise ValueError("Duplicate critical coverage classes")
        total = len(lines)
        hits = sum(h > 0 for _, h in lines)
        threshold = settings["critical_minimum"]
    else:
        raise ValueError("Unknown coverage mode")
    if total <= 0 or not 0 <= hits <= total:
        raise ValueError("Invalid coverage counts")
    return hits / total * 100, threshold


def main(mode):
    settings = json.loads(Path("testing.json").read_text())
    actual, threshold = evaluate("reports/coverage.xml", mode, settings)
    print(f"{mode}: {actual:.2f}% (required {threshold}%)")
    return int(actual < threshold)
