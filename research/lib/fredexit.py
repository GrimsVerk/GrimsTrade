"""FRED and ALFRED are retired as a data source (fred-exit-1, DECISIONS 2026-12-08).

The FRED Services Terms of Use (https://fred.stlouisfed.org/legal/) cover FRED, ALFRED, the graph
CSVs and the keyed API alike. Without the St. Louis Fed's written consent they forbid to "Store,
cache, or archive any portion of the FRED Services or FRED Content ... or incorporate any FRED
Content in any database, compilation, archive, cache, or other medium" (Prohibitions (p); API
terms (l)). Every lane here caches what it fetches, so no code may request a FRED Services host:
take the series from its publisher (Federal Reserve Board release files, BLS, BEA, Census,
Treasury, BIS, publisher A, ...; robots.txt and terms read first). See `docs/data-sources.md`.

Every fetcher that used to ask FRED calls `refuse(url)` before any request. It raises for every
`*.stlouisfed.org` host, the St. Louis Fed's research pages included, and lets other hosts through.
Parsers of the cached FRED files stay importable, but the cached FRED-origin folders are kept,
not used: quarantined on disk from merge, never deleted (DECISIONS 2026-12-08). Only a re-source
checker such as `fredexit1_check.py` may read them. The read-side gate is a follow-up (readers
and quarantine inventory in `research/fred-exit-1.md` section 6).
"""

from __future__ import annotations

from urllib.parse import urlsplit

HOST_SUFFIX = "stlouisfed.org"


class FredRetiredError(RuntimeError):
    """A request to a FRED Services host was attempted."""


def is_fred(url: str) -> bool:
    """True for any URL on `stlouisfed.org` or one of its subdomains (fred, alfred, api, ...)."""
    host = (urlsplit(url if "//" in url else "//" + url).hostname or "").lower().rstrip(".")
    return host == HOST_SUFFIX or host.endswith("." + HOST_SUFFIX)


def refuse(url: str) -> None:
    """Raise `FredRetiredError` if `url` is a FRED Services URL; return quietly otherwise."""
    if is_fred(url):
        raise FredRetiredError(
            f"FRED/ALFRED is retired as a data source (fred-exit-1, DECISIONS 2026-12-08): "
            f"not fetching {urlsplit(url).hostname}. Take the series from its publisher; "
            "see docs/data-sources.md, 'FRED and ALFRED'."
        )
