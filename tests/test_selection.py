import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".mise/scripts/system"))
from selection import OPTIONS, detect, validate


class SelectionTests(unittest.TestCase):
    def test_supported(self):
        for e, providers in OPTIONS.items():
            for p in providers:
                validate(dict(execution=e, container_runtime=p, runtime="k3d"))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            validate(
                dict(
                    execution="macos",
                    container_runtime="docker-engine",
                    runtime="compose",
                )
            )

    def test_mobile_only(self):
        validate(dict(execution="windows", container_runtime="none", runtime="none"))

    def test_mismatch(self):
        e = next(x for x in OPTIONS if x != detect())
        with self.assertRaises(ValueError):
            validate(
                dict(
                    execution=e,
                    container_runtime=OPTIONS[e][0],
                    runtime="compose",
                ),
                actual=True,
            )


if __name__ == "__main__":
    unittest.main()
