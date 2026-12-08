"""BLS time series from the Bureau's bulk flat files (fred-resource-1).

Replaces the FRED copies of BLS series (CPI, PPI, payrolls, the unemployment rate, productivity).
Files: https://download.bls.gov/pub/time.series/<db>/<db>.data.<n>.<name>, tab-separated:
series_id, year, period (M01..M12, M13 = annual average; Q01..Q05), value, footnote codes.

Access rule (BLS, https://www.bls.gov/bls/pss.htm, read 2026-12-08): scripts must identify
themselves with a contact in the User-Agent, or the Akamai front returns 403 "Access Denied". The
contact is the PROJECT address in `<private_dir>/contact.toml`, key `contact_email` (private_dir
from the repo's local.toml); it is read only inside the fetch path below and never printed,
logged, stored or committed. Terms: BLS data are public domain ("Most of the information on the
BLS Web site is in the public domain and may be reproduced without permission. ... please credit
the Bureau of Labor Statistics", https://www.bls.gov/opub/copyright-information.htm).

    uv run python research/lib/blsflat.py fetch cu/cu.data.1.AllItems ...   # write-once, today
"""

from __future__ import annotations

import sys
import time
import tomllib
from collections.abc import Iterable
from datetime import date
from pathlib import Path

BASE = "https://download.bls.gov/pub/time.series/"
DIR = "bls-flat"  # cache folder: bls-flat/<YYYY-MM-DD>/<db>/<file>
AGENT = "GrimsTrade-research"
REPO = Path(__file__).resolve().parents[2]
LOCAL_CONFIG = REPO / "local.toml"


class ContactError(RuntimeError):
    """The project contact is missing. The message never holds a value."""


def read_contact(config: Path = LOCAL_CONFIG) -> str:
    """The project contact address from `<private_dir>/contact.toml`. Never print or store it."""
    try:
        with config.open("rb") as f:
            pdir = tomllib.load(f).get("private_dir")
    except FileNotFoundError:
        raise ContactError("local.toml missing (private_dir needed)") from None
    if not pdir:
        raise ContactError("local.toml lacks private_dir")
    p = Path(str(pdir)).expanduser()
    path = (p if p.is_absolute() else config.parent / p) / "contact.toml"
    try:
        with path.open("rb") as f:
            value = tomllib.load(f).get("contact_email")
    except FileNotFoundError:
        raise ContactError("contact.toml missing in private_dir (key contact_email)") from None
    if not isinstance(value, str) or "@" not in value:
        raise ContactError("contact.toml in private_dir lacks key contact_email (an address)")
    return value


def period_date(year: int, period: str) -> date | None:
    """First day of the period: M01..M12 -> month, Q01..Q04 -> quarter; annual (M13, Q05) and
    semiannual rows -> None (dropped)."""
    if period.startswith("M") and period != "M13":
        return date(year, int(period[1:]), 1)
    if period.startswith("Q") and period != "Q05":
        return date(year, 3 * int(period[1:]) - 2, 1)
    return None


def parse(text: str, series: Iterable[str]) -> dict[str, dict[date, float]]:
    """{series id: {period start: value}} for the named series. Raises if one is missing."""
    want = set(series)
    out: dict[str, dict[date, float]] = {s: {} for s in want}
    lines = text.splitlines()
    if not lines or not lines[0].lower().startswith("series_id"):
        raise ValueError("bls: not a time.series data file")
    for line in lines[1:]:
        parts = line.split("\t")
        if len(parts) < 4:
            continue
        sid = parts[0].strip()
        if sid not in want:
            continue
        d = period_date(int(parts[1]), parts[2].strip())
        v = parts[3].strip()
        if d is None or v in ("", "-"):
            continue
        out[sid][d] = float(v)
    missing = [s for s, v in out.items() if not v]
    if missing:
        raise ValueError(f"bls: series {sorted(missing)} not in file")
    return out


def load(root: Path, snap: str, rel: str, series: Iterable[str]) -> dict[str, dict[date, float]]:
    return parse((root / DIR / snap / rel).read_text(), series)


def fetch(rels: Iterable[str], snap: str) -> None:  # pragma: no cover - network
    import urllib.request

    from grimstrade.cache import cache_root, write_once

    root = cache_root()
    hdr = {"User-Agent": f"{AGENT} {read_contact()}"}
    for rel in rels:
        dest = f"{DIR}/{snap}/{rel}"
        if (root / dest).exists():
            print("already there:", dest)
            continue
        url = BASE + rel
        with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=600) as r:
            body: bytes = r.read()
        if not body[:9].lower().startswith(b"series_id"):
            raise SystemExit(f"{rel}: not a BLS data file (status page?)")
        write_once(root, dest, body, url)
        print(dest, len(body))
        time.sleep(3)


def get_text(url: str) -> str:  # pragma: no cover - network; for robots.txt and listings
    import urllib.request

    hdr = {"User-Agent": f"{AGENT} {read_contact()}"}
    with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=60) as r:
        return r.read().decode("utf-8", "replace")


if __name__ == "__main__":  # pragma: no cover
    if sys.argv[1:2] == ["fetch"]:
        fetch(sys.argv[2:], date.today().isoformat())
    elif sys.argv[1:2] == ["get"]:
        print(get_text(sys.argv[2]))
