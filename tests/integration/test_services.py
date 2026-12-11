import probes
import pytest
from config import ROOT, load, selected

pytestmark = pytest.mark.integration


@pytest.fixture
def configuration():
    p, s = load()
    if not p:
        pytest.skip("No generated project configuration")
    if p["runtime"] != "compose":
        pytest.skip("Compose only; full Helm/Kubernetes templates unavailable")
    return p, s


@pytest.mark.parametrize(
    "service", ["backend", "frontend", "mail", "postgres", "redis"]
)
def test_service(configuration, service):
    p, s = configuration
    if not selected(p, service):
        pytest.skip(f"{service} not selected")
    if service == "postgres":
        probes.compose_probe(
            ROOT,
            p,
            s,
            service,
            [
                "psql",
                "-U",
                "dev",
                "-d",
                "dev",
                "-At",
                "-v",
                "ON_ERROR_STOP=1",
                "-c",
                "SELECT 1",
            ],
            "1",
        )
    elif service == "redis":
        probes.compose_probe(ROOT, p, s, service, ["redis-cli", "ping"], "PONG")
    else:
        getattr(probes, service)(p, s)
