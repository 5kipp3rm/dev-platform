import probes
from service_common import *


def backend_health():
    probes.backend(*live())


def backend_api():
    backend_health()


def backend_integration():
    backend_health()


def backend_unit():
    native("backend")


def backend_coverage():
    native("backend", True)
