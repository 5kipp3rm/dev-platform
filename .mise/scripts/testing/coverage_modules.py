from pathlib import Path


def missing(root):
    scripts = root / ".mise/scripts"
    tests = root / "tests/unit"
    return sorted(
        p.relative_to(scripts).as_posix()
        for p in scripts.rglob("*.py")
        if p.name != "__init__.py"
        and not (tests / p.relative_to(scripts).parent / ("test_" + p.name)).is_file()
    )


if __name__ == "__main__":
    absent = missing(Path.cwd())
    print("Missing mirrored unit tests:", *absent, sep="\n")
    raise SystemExit(0)
