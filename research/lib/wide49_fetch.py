"""Lane wide-49: fetch the inputs of gate W80 `output-variability` into the cache (cloud run).

- Ken French's monthly and daily factor files -> `french/2026-12-07/` (the outcome).
- P8 `G.17 IP.B50001.S`, today's series -> `wide-49/<P8>/2026-12-07/G.17 IP.B50001.S.csv` (shown
cell 7).
- P8 vintage `G.17 IP.B50001.S`, one vintage per month-end 1927-01 .. 2024-10, twelve a request ->
  `wide-49/<P8V>/2026-12-07/` (the dose, as known).
- P8 vintage `G.19 DTCTLR.M`, wide-32's vintage dates -> `credit_dir()` (`wide-49/<P8V>-<P8's id
  of that series, lower case>/2026-12-07/`, resolved from the private registry; raises without
  it) (only to reproduce W51's published gate t from re-fetched data before the gate).

robots.txt of the three hosts read 2026-12-07 (crawl delays 1 s P8, 2 s P8 vintage kept). P8
and P8 vintage answer curl with its default User-Agent only (`parkedgates1._get`'s fallback).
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

from snaps import p8_id, p8path  # noqa: E402
from wide27 import mi  # noqa: E402
from wide32 import SID as CREDIT_KEY  # noqa: E402

from grimstrade import privdata  # noqa: E402
from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-07"
FRENCH_DIR = f"french/{SNAP}"
P8_DIR = p8path(f"wide-49/<P8>/{SNAP}")
P8V_DIR = p8path(f"wide-49/<P8V>/{SNAP}")
FRENCH_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/{name}"
FRENCH_FILES = (
    "F-F_Research_Data_Factors_CSV.zip",
    "F-F_Research_Data_Factors_daily_CSV.zip",
)
P8_URL = "https://p8.invalid/graph.csv?id=G.17 IP.B50001.S"
P8V_URL = "https://p8.invalid/vintages.csv?id={ids}&vintage_date={dates}"
BATCH = 12  # P8 vintage CSV returns at most 12 series per request (wide-32)
FIRST_E = mi(1927, 1)  # first month-end with an G.17 IP.B50001.S vintage
LAST_E = mi(2024, 10)  # vintage of the last gate row (m = 2024-09)


def credit_dir() -> str:
    """Cache folder of wide-32's dose series (revolving consumer credit): named after P8's own id
    of the series in lower case, resolved from the private registry (names-ids-5). Without the
    registry, or without an id for the series there, `p8_id` hands back the public key (with a
    space in it) and the folder would silently be a wrong path: raise a clear error instead."""
    pid = p8_id(CREDIT_KEY)
    if pid == CREDIT_KEY:
        raise privdata.PrivateDataError(
            "wide-49's credit folder needs the private registry ([P8.ids] entry for wide-32's "
            "series; set private_dir in local.toml)"
        )
    return p8path(f"wide-49/<P8V>-{pid.lower()}/{SNAP}")


def month_end(e: int) -> str:
    y, m = e // 12, e % 12 + 1
    return f"{y}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}"


def vintage_dates(first: int = FIRST_E, last: int = LAST_E) -> list[str]:
    """The last calendar day of every month first .. last."""
    return [month_end(e) for e in range(first, last + 1)]


def batches(dates: list[str], size: int = BATCH) -> list[list[str]]:
    return [dates[i : i + size] for i in range(0, len(dates), size)]


def _curl(url: str) -> bytes:  # pragma: no cover - network
    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

    refuse(url)
    out = subprocess.run(["curl", "-sS", "-f", "-m", "180", url], check=True, capture_output=True)
    return out.stdout


def _vintages(root: Path, folder: str, sid: str, dates: list[str]) -> None:  # pragma: no cover
    for chunk in batches(dates):
        rel = p8path(f"{folder}/{sid}_{chunk[0]}_{chunk[-1]}.csv")
        if (root / rel).exists():
            continue
        url = P8V_URL.format(ids=",".join([p8_id(sid)] * len(chunk)), dates=",".join(chunk))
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
    rel = f"{P8_DIR}/G.17 IP.B50001.S.csv"
    if not (root / rel).exists():
        write_once(root, rel, _curl(P8_URL), P8_URL)
        print(rel, (root / rel).stat().st_size, flush=True)
    _vintages(root, credit_dir(), wide32.SID, wide32.vintage_dates())
    _vintages(root, P8V_DIR, "G.17 IP.B50001.S", vintage_dates())


if __name__ == "__main__":
    main()
