"""Tier 1 hosts: their robots.txt names Claude agents with `Disallow: /` (CoS 2026-12-08 16:57 UTC).

Tier 1 means no agent access of any kind, the browser agent included: only a person may fetch
from such a host, by hand. Files already cached from one are kept, not used (quarantine; never
deleted). Every research fetcher that used to ask a Tier 1 host calls `refuse(url)` (or
`refuse_fetch(...)` for a fetch that asks nothing else) before any folder, request or stamp.

Hosts (exact host and its subdomains only; the same organisation's main sites have their own,
generic robots.txt and are not covered):
- the ECB data API host (CoS 11:42 UTC; eu-1's `fetch-fx`, eu-8's `fetch`);
- the Norway central bank's data API host (quarantined 2026-12-08, review of #481; no fetcher in
  the repo: zc-curve-1 fetched it by hand).
Like `p0held` and `p8exit`, a host is matched by the SHA-256 of its name, so a later rename or a
URL built from parts cannot slip past a string compare. The live runner (`src/grimstrade`) asks
neither host.
"""

from __future__ import annotations

import hashlib
from urllib.parse import urlsplit

HOSTS_SHA256 = {
    "57b5782216881c2baf6ae0806a7f69a8973cc2738c1b62bda26b75b729fffd60": "the ECB data API host",
    "09054ce276951b3b286da02c6017e9f74630e718d4427c6879333ac33aea876d": (
        "the Norway central bank's data API host"
    ),
}


class Tier1Error(RuntimeError):
    """A request to a Tier 1 host (robots.txt disallows Claude agents) was attempted."""


def tier1_host(url: str) -> str | None:
    """The plain-words label of the Tier 1 host `url` is on (or a subdomain of), else None."""
    host = (urlsplit(url if "//" in url else "//" + url).hostname or "").lower().rstrip(".")
    labels = host.split(".")
    for i in range(len(labels)):
        label = HOSTS_SHA256.get(hashlib.sha256(".".join(labels[i:]).encode()).hexdigest())
        if label:
            return label
    return None


def message(label: str, hand: str = "") -> str:
    return (
        f"refused: {label} names Claude agents in its robots.txt (Tier 1, CoS 2026-12-08): no "
        "agent access of any kind, browser agent included; files cached from it are kept, not "
        "used. Only the owner may download by hand" + (f": {hand}" if hand else ".")
    )


def refuse(url: str, hand: str = "") -> None:
    """Raise `Tier1Error` if `url` is on a Tier 1 host; return quietly otherwise.
    `hand` says what the owner would download by hand and where to put it."""
    label = tier1_host(url)
    if label:
        raise Tier1Error(message(label, hand))


def refuse_fetch(url: str, hand: str = "") -> None:
    """For a fetch whose requests all go to the Tier 1 host of `url`: always raises (a URL not on
    a Tier 1 host is a programming error and raises too)."""
    refuse(url, hand)
    raise AssertionError(f"refuse_fetch called for a host that is not Tier 1: {url!r}")
