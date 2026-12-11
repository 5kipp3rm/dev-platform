import subprocess
import sys

from config import ROOT, load, selected


def run(service, case):
    p, _ = load()
    key = {"database": "postgres", "mailpit": "mail"}.get(service, service)
    if service in (
        "backend",
        "frontend",
        "database",
        "redis",
        "mailpit",
        "mobile",
    ) and not selected(p, key):
        print("NOT SELECTED:", service)
        return
    if (
        service == "mobile"
        and case in ("android", "ios")
        and p["mobile"] not in (case, "both")
    ):
        print("NOT SELECTED:", case)
        return
    report = ROOT / "reports" / service
    report.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            str(ROOT / "tests" / service / f"test_{case}.py"),
            "-q",
            "--junitxml=" + str(report / (case + ".xml")),
        ],
        cwd=ROOT,
        check=True,
    )
