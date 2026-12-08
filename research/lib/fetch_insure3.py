"""insure-3: fetch the S&P 500 total return (keyless); private dataset P10's index files are held.

    uv run python -I research/lib/fetch_insure3.py

Writes into the data cache (`macro.local.json` -> cache_root), never into git:
- `insure-3/raw-<day>/<P10 lane_folder>/<name>.csv`: private dataset P10's daily option-strategy
  benchmark index histories (folder name in the private registry, `snaps.p10_folder`). They were
  fetched once as whole files with rows after LAST dropped before anything was written (no
  held-out bar stored). P10's terms allow one copy for personal non-commercial use and forbid
  redistribution: raw levels stay in the cache, git gets only derived statistics. P10 gets no new
  downloads (private registry ruling 2026-12-08): this script now skips it and keeps the held
  files.
- `insure-3/raw-<day>/yahoo/SP500TR.json`: Yahoo chart API, daily, period2 = 2025-11-01.
A refused source (any HTTP error) is reported and skipped, never retried another way.
Downloads are untrusted data: this script only saves bytes (and drops late CSV lines by their
date field); readers parse them with `python -I`.
"""

from __future__ import annotations

import sys
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from macro import cache_root  # noqa: E402
from snaps import BUY_WRITE, COLLAR, PROTECTIVE_PUT, PUT_WRITE, TAIL_HEDGE  # noqa: E402

DAY = "2026-11-24"
LAST = date(2025, 10, 31)
USER_AGENT = "Mozilla/5.0 (daily-bar research script)"
P10_INDICES = [
    PROTECTIVE_PUT,
    PUT_WRITE,
    BUY_WRITE,
    COLLAR,
    TAIL_HEDGE,
    "SPXTR",
]  # held; no new downloads
SP500TR = (
    "https://query1.finance.yahoo.com/v8/finance/chart/%5ESP500TR"
    "?period1=-2208988800&period2=1761955200&interval=1d"
)


def get(url: str) -> bytes:
    from p0held import refuse as refuse_p0  # p0-held-copy-1: no request to the old price host

    refuse_p0(url)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:  # follows the 307 to the file host's CDN
        body: bytes = resp.read()
        return body


def truncate_csv(text: str, last: date = LAST) -> str:
    """Header plus the rows dated on or before `last` (P10 dates are MM/DD/YYYY)."""
    lines = text.splitlines()
    keep = [lines[0]]
    for line in lines[1:]:
        cell = line.split(",", 1)[0].strip()
        try:
            d = datetime.strptime(cell, "%m/%d/%Y").date()
        except ValueError:
            continue
        if d <= last:
            keep.append(line)
    return "\n".join(keep) + "\n"


def main() -> None:
    root = cache_root() / "insure-3" / f"raw-{DAY}"
    (root / "yahoo").mkdir(parents=True, exist_ok=True)
    print(
        f"P10 ({len(P10_INDICES)} index files): private dataset, no new downloads; held files kept"
    )
    out = root / "yahoo" / "SP500TR.json"
    if not out.exists():
        out.write_bytes(get(SP500TR))
        print(f"SP500TR: {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
