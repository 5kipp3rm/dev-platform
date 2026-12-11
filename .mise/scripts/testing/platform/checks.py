from service_common import *


def platform_check():
    command(sys.executable, "-m", "pytest", "tests/unit", "tests/test_selection.py")
