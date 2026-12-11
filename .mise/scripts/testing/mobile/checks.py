import json

from service_common import *


def mobile_unit():
    native("mobile")


def mobile_coverage():
    native("mobile", True)


def mobile_android():
    assert any(
        len(row.split()) >= 2 and row.split()[1] == "device"
        for row in command("adb", "devices").splitlines()[1:]
    ), "No connected Android device"


def mobile_ios():
    assert json.loads(command("xcrun", "simctl", "list", "devices", "booted", "-j"))[
        "devices"
    ] and any(
        d["state"] == "Booted"
        for ds in json.loads(
            command("xcrun", "simctl", "list", "devices", "booted", "-j")
        )["devices"].values()
        for d in ds
    )


def mobile_connectivity():
    raise AssertionError(
        "In-app device probe adapter required; host checks are not device connectivity"
    )
