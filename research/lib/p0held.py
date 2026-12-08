"""Private dataset P0: the old price host's daily bars, held, frozen, reproduction only.

CoS ruling 2026-12-08: the bars that research fetched from the old price host into the gitignored
`research/data/{bars,adj}/` are P0. They are used only to re-run and verify past gates; never
for a new test, gate, feature or re-score; and never re-fetched: no request to that host at all.
One dated copy of every version is held under `<cache root>/p0-held/` with a sha256 manifest
(p0-held-copy-1); `harness.bar_dirs()` reads it through `[p0] held_dir` in local.toml.

Every research fetcher that used to ask the host calls `refuse(url)` before any request. It
raises for the host's registrable domain and every subdomain of it and lets other hosts
through. Like `p8exit`, the host is matched by the SHA-256 of its registrable domain. The
live runner (`src/grimstrade`) still depends on the host and is not covered here: it keeps
its own code until it has switched to its new source.
"""

from __future__ import annotations

import hashlib
from urllib.parse import urlsplit

HOST_SHA256 = "b33960790a6de22ca95a61c6d1310b3487304529cb0af6f3e9b80d2e5ddf76b8"
BARRED = (
    "barred; use the held copy (P0, reproduction only): the old price host's bars are private "
    "dataset P0, held, frozen and never re-fetched (CoS 2026-12-08). Set [p0] held_dir in "
    "local.toml (see local.toml.example) and read them through research/lib/harness.py."
)


class P0HeldError(RuntimeError):
    """A request to the old price host (P0) was attempted."""


def is_p0_host(url: str) -> bool:
    """True for any URL on the old price host's registrable domain or a subdomain of it."""
    host = (urlsplit(url if "//" in url else "//" + url).hostname or "").lower().rstrip(".")
    labels = host.split(".")
    return any(
        hashlib.sha256(".".join(labels[i:]).encode()).hexdigest() == HOST_SHA256
        for i in range(len(labels))
    )


def refuse(url: str) -> None:
    """Raise `P0HeldError` if `url` is on the old price host; return quietly otherwise."""
    if is_p0_host(url):
        raise P0HeldError(BARRED)


def refuse_rebuild() -> None:
    """Always raises: the documented rebuild of research/data/ (`fetch.py`) is barred."""
    raise P0HeldError(BARRED)
