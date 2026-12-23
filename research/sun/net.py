"""One light, shared way to read parts of public files (requests spends more time on headers than on data here)."""

import os

import urllib3
from urllib3.util.retry import Retry

A = dict(
    maxsize=48,
    ca_certs=os.environ.get("REQUESTS_CA_BUNDLE") or None,
    retries=Retry(total=6, backoff_factor=0.3, status_forcelist=[429, 500, 502, 503, 504]),
    timeout=90,
)
P = os.environ.get("HTTPS_PROXY")
pool = urllib3.ProxyManager(P, **A) if P else urllib3.PoolManager(**A)


def get(u, a=None, b=None):  # bytes a..b of a file, or all of it; None if the file does not exist
    r = pool.request(
        "GET", u, headers={"Range": f"bytes={a}-{'' if b is None else b}"} if a is not None else {}
    )
    if r.status == 404:
        return None
    if r.status >= 300:
        raise OSError(f"{r.status} {u}")
    n = r.headers.get("Content-Length")
    if n and int(n) != len(r.data):
        raise OSError(f"cut off {u}")
    return r.data
