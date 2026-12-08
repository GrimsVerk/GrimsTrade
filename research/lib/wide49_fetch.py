"""Lane wide-49: fetch the inputs of gate W80 `output-variability` into the cache (cloud run).

- Ken French's monthly and daily factor files -> `french/2026-12-07/` (the outcome).
- FRED `INDPRO`, today's series -> `wide-49/fred/2026-12-07/INDPRO.csv` (shown cell 7).
- ALFRED `INDPRO`, one vintage per month-end 1927-01 .. 2024-10, twelve a request ->
  `wide-49/alfred/2026-12-07/` (the dose, as known).
- ALFRED `REVOLSL`, wide-32's vintage dates -> `wide-49/alfred-revolsl/2026-12-07/` (only to
  reproduce W51's published gate t from re-fetched data before the gate).

robots.txt of the three hosts read 2026-12-07 (crawl delays 1 s FRED, 2 s ALFRED kept). FRED
and ALFRED answer curl with its default User-Agent only (`parkedgates1._get`'s fallback).
Nothing raw goes into git.

    uv run python -I research/lib/wide49_fetch.py
"""

from __future__ import annotations

import calendar
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from wide27 import mi  # noqa: E402

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-07"
FRENCH_DIR = f"french/{SNAP}"
FRED_DIR = f"wide-49/fred/{SNAP}"
ALFRED_DIR = f"wide-49/alfred/{SNAP}"
REVOLSL_DIR = f"wide-49/alfred-revolsl/{SNAP}"
FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{name}"
FRENCH_FILES = (
    "F-F_Research_Data_Factors_CSV.zip",
    "F-F_Research_Data_Factors_daily_CSV.zip",
)
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=INDPRO"
ALFRED_URL = "https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={ids}&vintage_date={dates}"
BATCH = 12  # alfredgraph.csv returns at most 12 series per request (wide-32)
FIRST_E = mi(1927, 1)  # first month-end with an INDPRO vintage
LAST_E = mi(2024, 10)  # vintage of the last gate row (m = 2024-09)


def month_end(e: int) -> str:
    y, m = e // 12, e % 12 + 1
    return f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}"


def vintage_dates(first: int = FIRST_E, last: int = LAST_E) -> list[str]:
    """The last calendar day of every month first .. last."""
    return [month_end(e) for e in range(first, last + 1)]


def batches(dates: list[str], size: int = BATCH) -> list[list[str]]:
    return [dates[i : i + size] for i in range(0, len(dates), size)]


def _curl(url: str) -> bytes:  # pragma: no cover - network
    from fredexit import refuse  # fred-exit-1: no request to a FRED Services host

    refuse(url)
    out = subprocess.run(["curl", "-sS", "-f", "-m", "180", url], check=True, capture_output=True)
    return out.stdout


def _vintages(root: Path, folder: str, sid: str, dates: list[str]) -> None:  # pragma: no cover
    for chunk in batches(dates):
        rel = f"{folder}/{sid}_{chunk[0]}_{chunk[-1]}.csv"
        if (root / rel).exists():
            continue
        url = ALFRED_URL.format(ids=",".join([sid] * len(chunk)), dates=",".join(chunk))
        data = _curl(url)
        if not data.startswith(b"observation_date"):
            raise SystemExit(f"{rel}: unexpected answer {data[:80]!r}")
        write_once(root, rel, data, url)
        print(rel, len(data), flush=True)
        time.sleep(2.5)


def main() -> None:  # pragma: no cover - network
    import wide32

    root = cache_root()
    for name in FRENCH_FILES:
        rel = f"{FRENCH_DIR}/{name}"
        if not (root / rel).exists():
            url = FRENCH_URL.format(name=name)
            write_once(root, rel, _curl(url), url)
            print(rel, (root / rel).stat().st_size, flush=True)
            time.sleep(1)
    rel = f"{FRED_DIR}/INDPRO.csv"
    if not (root / rel).exists():
        write_once(root, rel, _curl(FRED_URL), FRED_URL)
        print(rel, (root / rel).stat().st_size, flush=True)
    _vintages(root, REVOLSL_DIR, wide32.SID, wide32.vintage_dates())
    _vintages(root, ALFRED_DIR, "INDPRO", vintage_dates())


if __name__ == "__main__":
    main()
