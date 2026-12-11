from service_common import *


def networking_check():
    p, s = live()
    for k in ("backend", "frontend", "mail"):
        if p.get(k) not in (None, False, "none"):
            probes.http(p, s, k)
