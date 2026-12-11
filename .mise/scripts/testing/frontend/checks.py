from service_common import *
import probes


def frontend_integration():
    probes.frontend(*live())


def frontend_unit():
    native("frontend")


def frontend_coverage():
    native("frontend", True)


def frontend_e2e():
    _, _ = live()
    command("npm", "run", "e2e", cwd=ROOT / "frontend")
