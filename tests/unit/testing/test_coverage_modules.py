from coverage_modules import missing


def test_inventory(tmp_path):
    scripts = tmp_path / ".mise/scripts/a"
    scripts.mkdir(parents=True)
    tests = tmp_path / "tests/unit/a"
    tests.mkdir(parents=True)
    for name in ("__init__.py", "one.py", "two.py"):
        (scripts / name).touch()
    (tests / "test_one.py").touch()
    assert missing(tmp_path) == ["a/two.py"]
