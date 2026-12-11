import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest


def load(name):
    spec = importlib.util.spec_from_file_location(
        "platform_" + name,
        Path(__file__).resolve().parents[3] / ".mise/scripts/testing" / f"{name}.py",
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(
    "hits,total,expected", [(85, 100, 0), (84, 100, 1), (90, 100, 0)]
)
def test_line_gate(tmp_path, hits, total, expected):
    report = tmp_path / "coverage.xml"
    report.write_text(
        f'<coverage lines-valid="{total}" lines-covered="{hits}" branches-valid="100" branches-covered="0"/>'
    )
    assert load("coverage").line_gate(report, 85) == expected


def test_invalid_counts(tmp_path):
    report = tmp_path / "coverage.xml"
    report.write_text('<coverage lines-valid="0" lines-covered="0"/>')
    with pytest.raises(ValueError):
        load("coverage").line_gate(report, 85)


def test_failed_collection_removes_stale_report(tmp_path):
    (tmp_path / "testing.json").write_text('{"coverage_minimum":85}')
    folder = tmp_path / "reports"
    folder.mkdir()
    report = folder / "coverage.xml"
    report.write_text("stale")
    assert (
        load("coverage").main(tmp_path, lambda *a, **kw: SimpleNamespace(returncode=2))
        == 2
    )
    assert not report.exists()


def test_failed_collection_removes_partial_report(tmp_path):
    (tmp_path / "testing.json").write_text('{"coverage_minimum":85}')
    folder = tmp_path / "reports"
    folder.mkdir()
    junit = folder / "coverage-tests.xml"
    junit.write_text("old")

    def run(*args, **kwargs):
        assert not junit.exists()
        (folder / "coverage.xml").write_text("partial")
        return SimpleNamespace(returncode=1)

    assert load("coverage").main(tmp_path, run) == 1
    assert not (folder / "coverage.xml").exists()
