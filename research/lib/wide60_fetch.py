"""Lane wide-60: fetch the inputs of gates W99 `bank-safe-share` and W100 `noncore-funding`.

- P8 graph CSVs, today's series -> `wide-60/<P8>/2026-12-07/`: H.8 all commercial banks,
  monthly: `H.8 B1002NCBAM`, `H.8 B1003NCBAM`, `H.8 B1020NCBAM` (1947 on; W99), `H.8 B1072NCBAM`,
  `H.8 B1058NCBAM`,
  `H.8 B3094NCBAM` (1973 on; W100).
- P8 vintages of the same six series, dated the last day of each month 2000-01 .. 2025-09
  (12 vintages a request; from 2012-08 for large time deposits and deposits, 2019-08 for
  borrowings, their first vintages) -> `wide-60/<P8V>/2026-12-07/` (shown cell 2, as known).

robots.txt read 2026-12-07: P8's host and P8's host allow every agent
except graph images, graph landing pages and search (crawl delays 1 s and 2 s, kept). curl's
default User-Agent (no contact e-mail). Nothing raw goes into git.

    uv run python -I research/lib/wide60_fetch.py
"""

from __future__ import annotations

import calendar
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from snaps import p8_id, p8path  # noqa: E402

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-07"
P8_DIR = p8path(f"wide-60/<P8>/{SNAP}")
P8V_DIR = p8path(f"wide-60/<P8V>/{SNAP}")
P8_URL = "https://p8.invalid/graph.csv?id={sid}"
P8V_URL = "https://p8.invalid/vintages.csv?id={ids}&vintage_date={dates}"
SAFE_IDS = ("H.8 B1002NCBAM", "H.8 B1003NCBAM", "H.8 B1020NCBAM")
NONCORE_IDS = ("H.8 B1072NCBAM", "H.8 B1058NCBAM", "H.8 B3094NCBAM")
IDS = SAFE_IDS + NONCORE_IDS
FIRST_V = (2000, 1)
# P8's vintage first month-end vintage per series (bisected 2026-12-07 on HTTP status, no values):
# the H.8 series W100 reads were renamed later, so their vintages start later.
FIRST_BY_ID = {
    "H.8 B1072NCBAM": (2012, 8),
    "H.8 B1058NCBAM": (2012, 8),
    "H.8 B3094NCBAM": (2019, 8),
}
LAST_V = (2025, 9)
BATCH = 12  # P8 vintage CSV takes at most 12 series per request (wide-32)


def vintage_dates(first: tuple[int, int] = FIRST_V, last: tuple[int, int] = LAST_V) -> list[str]:
    """The last calendar day of every month first .. last, ISO."""
    out = []
    y, m = first
    while (y, m) <= last:
        out.append(f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def batches(dates: list[str], size: int = BATCH) -> list[list[str]]:
    return [dates[i : i + size] for i in range(0, len(dates), size)]


def _curl(url: str) -> bytes:  # pragma: no cover - network
    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

    refuse(url)
    out = subprocess.run(["curl", "-sS", "-f", "-m", "180", url], check=True, capture_output=True)
    return out.stdout


def main() -> None:  # pragma: no cover - network
    root = cache_root()
    for sid in IDS:
        rel = p8path(f"{P8_DIR}/{sid}.csv")
        if not (root / rel).exists():
            url = P8_URL.format(sid=p8_id(sid))
            write_once(root, rel, _curl(url), url)
            print(rel, (root / rel).stat().st_size, flush=True)
            time.sleep(1.5)
    for sid in IDS:
        for chunk in batches(vintage_dates(FIRST_BY_ID.get(sid, FIRST_V))):
            rel = p8path(f"{P8V_DIR}/{sid}_{chunk[0]}_{chunk[-1]}.csv")
            if (root / rel).exists():
                continue
            url = P8V_URL.format(ids=",".join([p8_id(sid)] * len(chunk)), dates=",".join(chunk))
            data = _curl(url)
            if not data.startswith(b"observation_date"):
                raise SystemExit(f"{rel}: unexpected answer {data[:80]!r}")
            write_once(root, rel, data, url)
            print(rel, len(data), flush=True)
            time.sleep(2.5)


if __name__ == "__main__":
    main()
