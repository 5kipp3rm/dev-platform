from coverage_diff import changed_lines, evaluate


def test_diff():
    assert changed_lines("+++ b/a.py\n@@ -1 +2,2 @@\n+++ /dev/null\n@@ -1 +0,0 @@") == {
        "a.py": {2, 3}
    }


def test_coverage(tmp_path):
    p = tmp_path / "coverage.xml"
    p.write_text(
        '<coverage><class filename="a.py"><lines><line number="2" hits="1"/><line number="3" hits="0"/></lines></class></coverage>'
    )
    assert evaluate(
        {"a.py": {2, 3}, "b.py": {1}, "app.go": {1}, "tests/test_a.py": {1}},
        [p],
    ) == (1, 2, ["b.py", "app.go"])
    assert evaluate({"a.py": {2}}, [p, p]) == (0, 0, ["a.py"])


import pytest


def test_no_reports():
    with pytest.raises(ValueError):
        evaluate({}, [])


def test_empty_report(tmp_path):
    p = tmp_path / "coverage.xml"
    p.write_text("<coverage/>")
    with pytest.raises(ValueError):
        evaluate({}, [p])


def test_deleted_non_python(tmp_path):
    p = tmp_path / "coverage.xml"
    p.write_text('<coverage><class filename="a.py"/></coverage>')
    assert evaluate({"a.go": set()}, [p]) == (0, 0, [])


@pytest.mark.parametrize("number,hits", [(0, 1), (1, -1)])
def test_invalid_counts(tmp_path, number, hits):
    p = tmp_path / "coverage.xml"
    p.write_text(
        f'<coverage><class filename="a.py"><lines><line number="{number}" hits="{hits}"/></lines></class></coverage>'
    )
    with pytest.raises(ValueError, match="Invalid coverage line counts"):
        evaluate({"a.py": {1}}, [p])
