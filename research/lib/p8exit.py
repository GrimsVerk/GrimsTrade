"""Private dataset P8 is retired as a data source (p8-exit-1, DECISIONS 2026-12-08).

P8's terms of use cover its main service, its vintage archive, its graph CSVs and its keyed API
alike. Without its publisher's written consent they forbid to "Store, cache, or archive any
portion of the [P8] Services or [P8] Content ... or incorporate any [P8] Content in any database,
compilation, archive, cache, or other medium" (Prohibitions (p); API terms (l)). Every lane here
caches what it fetches, so no code may request a P8 host: take the series from its publisher
(Federal Reserve Board release files, BLS, BEA, Census, Treasury, BIS, OECD, ...; robots.txt and
terms read first). See `docs/data-sources.md`.

Every fetcher that used to ask P8 calls `refuse(url)` before any request. It raises for P8's
registrable host and every subdomain of it, and lets other hosts through. P8's host is not named
in this public repo: `HOST_SHA256` is the SHA-256 of it (the name is in the private registry,
`[P8] host`). The old fetchers keep `url(...)` stand-ins on the reserved host `RETIRED_HOST`, which
`refuse` treats as P8 too. Parsers of the cached P8 files stay importable, but the cached
P8-origin folders are kept, not used: quarantined on disk, never deleted (DECISIONS 2026-12-08).
Only a re-source checker such as `p8exit1_check.py` may read them. The read-side gate is a
follow-up (readers and quarantine inventory in `research/p8-exit-1.md` section 6).
"""

from __future__ import annotations

import hashlib
from urllib.parse import urlsplit

HOST_SHA256 = "6ca81fe7d7004a608b0072dd0fda98791e436c989ae2339dd488ad89341a746e"
RETIRED_HOST = "p8.invalid"  # stand-in host of the old fetchers' URLs (RFC 2606: never resolves)


class P8RetiredError(RuntimeError):
    """A request to a P8 host was attempted."""


def url(path: str) -> str:
    """Stand-in for one of P8's old request URLs (`path` keeps the old query fields)."""
    return f"https://{RETIRED_HOST}/{path}"


def is_p8(url: str) -> bool:
    """True for any URL on P8's registrable host or one of its subdomains, or on `RETIRED_HOST`."""
    host = (urlsplit(url if "//" in url else "//" + url).hostname or "").lower().rstrip(".")
    labels = host.split(".")
    for i in range(len(labels)):
        tail = ".".join(labels[i:])
        if tail == RETIRED_HOST or hashlib.sha256(tail.encode()).hexdigest() == HOST_SHA256:
            return True
    return False


def refuse(url: str) -> None:
    """Raise `P8RetiredError` if `url` is a P8 URL; return quietly otherwise."""
    if is_p8(url):
        raise P8RetiredError(
            "private dataset P8 is retired as a data source (p8-exit-1, DECISIONS 2026-12-08): "
            "not fetching it. Take the series from its publisher; see docs/data-sources.md, "
            "'Private dataset P8'."
        )
