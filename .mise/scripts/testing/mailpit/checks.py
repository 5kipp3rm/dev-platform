import uuid

import probes
from service_common import *


def mailpit_api():
    probes.mail(*live())


def mailpit_smtp():
    import time

    token = uuid.uuid4().hex
    p, s = live()
    msg = (
        f"From: probe@example.test\nTo: probe@example.test\nSubject: {token}\n\nprobe\n"
    )
    # use backend-independent ephemeral container on the owned Compose network
    subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "-i",
            "--network",
            p["name"] + "_default",
            "python:3.12-slim",
            "python",
            "-c",
            'import smtplib,sys; smtplib.SMTP("mail",1025).sendmail("probe@example.test",["probe@example.test"],sys.stdin.read())',
        ],
        input=msg,
        text=True,
        check=True,
        timeout=180,
    )
    for _ in range(10):
        if token.encode() in probes.http(p, s, "mail"):
            return
        time.sleep(1)
    raise AssertionError("SMTP message not found")
