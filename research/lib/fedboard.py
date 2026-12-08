"""Federal Reserve Board statistical releases from the Board's own package files (fred-resource-1).

Replaces the FRED copies of Board series (H.4.1, H.6, H.8, H.10, G.17, G.19, Z.1; H.15 is in
`fedh15.py`). Each release's full package is one zip of SDMX XML, the same format as the H.15
release zip, served by the Board's Data Download Program:

    https://www.federalreserve.gov/datadownload/Output.aspx?rel=<REL>&filetype=zip

www.federalreserve.gov has no robots.txt (404, read 2026-12-08). Terms, the Board's site policy
(https://www.federalreserve.gov/disclaimer.htm): "Unless otherwise indicated, information on
Board's website is in the public domain and may be copied and distributed without permission.
Please cite to the Board as the source of the information." The DDP is being retired (its own
package header, 2026-11; packages announced to end 2027-03-31): a cached package stays valid as a
snapshot; a later refresh takes the release page's own data file instead.

    uv run python research/lib/fedboard.py fetch H8 H10 Z1 G17 G19 H6   # write-once, today

`load(root, rel, snap, names)` returns {series name: {day: value}}; `fredsub.py` maps the old FRED
ids to these names.
"""

from __future__ import annotations

import sys
import time
from collections.abc import Iterable
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fedh15  # noqa: E402

DIR = "fed-ddp"  # cache folder: fed-ddp/<rel lower>-<YYYY-MM-DD>/<REL>.zip (as the H41 package)
URL = "https://www.federalreserve.gov/datadownload/Output.aspx?rel={rel}&filetype=zip"
UA = "research-script"  # generic, no contact
RELEASES = ("H41", "H6", "H8", "H10", "G17", "G19", "Z1")


def path(root: Path, rel: str, snap: str) -> Path:
    return root / DIR / f"{rel.lower()}-{snap}" / f"{rel}.zip"


def parse(body: bytes, names: Iterable[str]) -> dict[str, dict[date, float]]:
    """{series name: {period date: value}}; status "A" only (the H.15 parser, same SDMX format).
    Monthly and quarterly periods are dated by the release's own TIME_PERIOD (period end for
    monthly/quarterly packages); callers re-date where FRED dated the first day of the period."""
    return fedh15.parse(body, names)


def load(root: Path, rel: str, snap: str, names: Iterable[str]) -> dict[str, dict[date, float]]:
    return parse(path(root, rel, snap).read_bytes(), names)


def fetch(rels: Iterable[str], snap: str) -> None:  # pragma: no cover - network
    import urllib.request

    from grimstrade.cache import cache_root, write_once

    root = cache_root()
    for rel in rels:
        if rel not in RELEASES:
            raise SystemExit(f"unknown release {rel}")
        p = path(root, rel, snap)
        if p.exists():
            print("already there:", p.relative_to(root))
            continue
        url = URL.format(rel=rel)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=600) as r:
            body: bytes = r.read()
        if body[:2] != b"PK":
            raise SystemExit(f"{rel}: not a zip ({body[:60]!r})")
        write_once(root, str(p.relative_to(root)), body, url)
        print(p.relative_to(root), len(body))
        time.sleep(3)


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:2] == ["fetch"]:
        fetch(sys.argv[2:], date.today().isoformat())
