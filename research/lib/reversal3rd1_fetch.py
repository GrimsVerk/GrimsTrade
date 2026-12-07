"""reversal-3rd-1: fetch the BIS deflator and FX files for the third sample (card:
research/cards/reversal-3rd-1.md). Raw files only, into the git-ignored cache.

    uv run python -I research/lib/reversal3rd1_fetch.py          # everything not yet cached
    uv run python -I research/lib/reversal3rd1_fetch.py --list   # print the plan only

Equity: no download. The eight emerging-market price indices were cached by insure-2
(`insure-2/raw-2026-11-18/yahoo/`, daily closes to 2025-10-31). No new Yahoo request is made:
query1.finance.yahoo.com's robots.txt disallows all agents (read 2026-12-07).

BIS (stats.bis.org, SDMX REST csv, keyless; robots.txt redirects to the portal page, no rules):
- WS_LONG_CPI monthly consumer prices (index 2010 = 100) to 2025-09, for the eight areas;
- WS_XRU monthly US dollar exchange rates, end of period (`E`), to 2025-09 (USD shown cell);
- WS_CBPOL monthly policy rates to 2025-10 (excess-over-policy-rate shown cell).
Each file is written once through `grimstrade.cache.write_once` (manifest line with URL, time,
size, SHA-256) under `<cache_root>/reversal-3rd-1/bis/`. BIS data: non-commercial reuse with
attribution, so nothing is committed; the record publishes statistics only.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import long_x_fetch as lxf  # noqa: E402

from grimstrade import cache  # noqa: E402

DIR = "reversal-3rd-1"
AREAS = ["BR", "IN", "ID", "IL", "KR", "MY", "MX", "TW"]
_A = "+".join(AREAS)
BIS = "https://stats.bis.org/api/v1/data/{flow}/{key}/all?format=csv&endPeriod={end}"
FILES = {
    "bis/cpi-monthly.csv": BIS.format(flow="WS_LONG_CPI", key=f"M.{_A}.628", end="2025-09"),
    "bis/xru-monthly.csv": BIS.format(flow="WS_XRU", key=f"M.{_A}..E", end="2025-09"),
    "bis/policy-monthly.csv": BIS.format(flow="WS_CBPOL", key=f"M.{_A}", end="2025-10"),
}


def plan() -> list[tuple[str, str]]:
    return [(f"{DIR}/{rel}", url) for rel, url in FILES.items()]


def main() -> None:
    root = lxf.cache_root()
    failed = []
    for rel, url in plan():
        if "--list" in sys.argv:
            print(rel, url)
            continue
        if (root / rel).exists():
            continue
        try:
            data = lxf._get(url)
        except RuntimeError as e:
            failed.append(rel)
            print(e)
            continue
        if not data.startswith(b"FREQ,REF_AREA"):
            failed.append(rel)
            print(f"unexpected content: {rel} ({data[:60]!r})")
            continue
        cache.write_once(root, rel, data, url)
        print(f"ok {rel} {len(data)}", flush=True)
        time.sleep(1.0)
    print("failed:", failed)


if __name__ == "__main__":
    main()
