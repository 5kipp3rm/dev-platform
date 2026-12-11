from service_checks import backend_health


def test_health():
    backend_health()
