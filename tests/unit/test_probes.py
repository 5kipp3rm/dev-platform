from unittest.mock import patch

import probes
import pytest
from config import ROOT, load

P = {"port": 18080, "name": "demo"}
_, S = load()


@pytest.mark.parametrize(
    "fn,body",
    [
        (probes.backend, b'{"status":"ok"}'),
        (probes.frontend, b"<html></html>"),
        (probes.mail, b'{"messages":[]}'),
    ],
)
def test_http_probes(fn, body):
    with patch("probes.urllib.request.urlopen") as url:
        response = url.return_value.__enter__.return_value
        response.status = 200
        response.read.return_value = body
        fn(P, S)


def test_bad_status():
    with patch("probes.urllib.request.urlopen") as url:
        url.return_value.__enter__.return_value.status = 503
        with pytest.raises(AssertionError):
            probes.backend(P, S)


def test_compose():
    with patch("probes.subprocess.run") as run:
        run.return_value.stdout = "PONG\n"
        probes.compose_probe(ROOT, P, S, "redis", ["redis-cli", "ping"], "PONG")
        run.return_value.stdout = "NO"
        with pytest.raises(AssertionError):
            probes.compose_probe(ROOT, P, S, "redis", ["redis-cli", "ping"], "PONG")
