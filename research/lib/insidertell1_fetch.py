"""Lane insider-tell-1: fetch the SEC insider transactions data sets (Forms 3/4/5, quarterly zips)
into the cache for gate W107 `insider-tell` (card research/cards/insider-tell-1.md).

- Source: `https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/
  {YEAR}q{N}_form345.zip`, 2006q1 .. 2025q3 (79 files, about 1 GB).
- SEC's access policy (read 2026-12-08, quoted on the card): at most 10 requests per second, a
  declared User-Agent with a contact, efficient scripting. Here: one request every 2 seconds at
  most, files already cached are skipped, User-Agent "GrimsTrade research <contact>".
- The contact is the project address in `<private_dir>/contact.toml`, key `contact_email`
  (`private_dir` from the gitignored `local.toml`; docs/DECISIONS.md 2026-12-07). It is read only
  here, kept in memory for the request header, and never printed, logged or stored (the cache
  manifest gets path, URL, size and SHA-256 only). A missing file or key stops the fetch with an
  error that names the file and key, never a value.

    uv run python -I research/lib/insidertell1_fetch.py
"""

from __future__ import annotations

import os
import sys
import time
import tomllib
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from grimstrade.cache import LOCAL_CONFIG, cache_root, write_once  # noqa: E402

SNAP = "2026-12-08"
DIR = f"sec/insider-tell-1/{SNAP}"
URL = "https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{q}_form345.zip"
FIRST, LAST = (2006, 1), (2025, 3)
PAUSE = 2.0  # seconds between requests (0.5 per second; SEC allows 10)
AGENT = "GrimsTrade research"


class ContactError(SystemExit):
    """The project contact is missing (file or key). The message never holds a value."""


def quarters(first: tuple[int, int] = FIRST, last: tuple[int, int] = LAST) -> list[str]:
    out = []
    y, q = first
    while (y, q) <= last:
        out.append(f"{y}q{q}")
        y, q = (y, q + 1) if q < 4 else (y + 1, 1)
    return out


def contact_file(config: Path = LOCAL_CONFIG) -> Path:
    """`<private_dir>/contact.toml`, private_dir from local.toml (relative to that file)."""
    if not config.exists():
        raise ContactError(f"{config.name} missing: copy local.toml.example and set private_dir")
    with config.open("rb") as f:
        pdir = tomllib.load(f).get("private_dir")
    if not pdir:
        raise ContactError(f"{config.name} has no private_dir: set it (see local.toml.example)")
    p = Path(os.path.expanduser(str(pdir)))
    return (p if p.is_absolute() else config.parent / p) / "contact.toml"


def read_contact(config: Path = LOCAL_CONFIG) -> str:
    """The project contact address. Never print, log or store the returned value."""
    path = contact_file(config)
    if not path.exists():
        raise ContactError("contact.toml missing in private_dir (key contact_email needed)")
    try:
        with path.open("rb") as f:
            value = tomllib.load(f).get("contact_email")
    except tomllib.TOMLDecodeError:
        raise ContactError("contact.toml in private_dir is not valid TOML") from None
    if not isinstance(value, str) or "@" not in value:
        raise ContactError("contact.toml in private_dir lacks key contact_email (an address)")
    return value


def headers(contact: str) -> dict[str, str]:
    return {"User-Agent": f"{AGENT} {contact}", "Accept-Encoding": "identity"}


def _get(url: str, hdr: dict[str, str]) -> bytes:  # pragma: no cover - network
    req = urllib.request.Request(url, headers=hdr)
    with urllib.request.urlopen(req, timeout=300) as r:
        data: bytes = r.read()
    return data


def fetch_all(
    root: Path,
    contact: str,
    qs: Sequence[str],
    get: Callable[[str, dict[str, str]], bytes] = _get,
    sleep: Callable[[float], None] = time.sleep,
    say: Callable[[str], None] = print,
) -> int:
    """Download each quarter once (skip cached); returns bytes downloaded. Prints path and size
    only."""
    hdr = headers(contact)
    total = 0
    for q in qs:
        rel = f"{DIR}/{q}_form345.zip"
        if (root / rel).exists():
            continue
        url = URL.format(q=q)
        try:
            data = get(url, hdr)
        except Exception as e:  # never echo request headers
            raise SystemExit(f"{q}: download failed ({type(e).__name__})") from None
        write_once(root, rel, data, url)
        total += len(data)
        say(f"{rel} {len(data)}")
        sleep(PAUSE)
    return total


def main() -> None:  # pragma: no cover - network
    root = cache_root()
    n = fetch_all(root, read_contact(), quarters())
    print(f"downloaded {n} bytes")


if __name__ == "__main__":  # pragma: no cover
    main()
