"""Lane wide-50: fetch the inputs of gate W81 `capacity-drop` into the cache (cloud run).

- Philadelphia Fed real-time data set, capacity utilisation in manufacturing, monthly vintages
  1979:M8 on, each with the history from 1948 -> `wide-50/phil/2026-12-07/cumMvMd.xlsx` (the
  dose, as known).
- FRED `CUMFNS` (manufacturing) and `TCU` (total industry), today's series ->
  `wide-50/fred/2026-12-07/` (shown cells only).
- Ken French's factor files are read from `french/2026-12-07/` (fetched by wide-49's fetcher
  on the same day; fetched here only if missing).

robots.txt read 2026-12-07: `www.philadelphiafed.org` disallows `/api/`, the error pages and
search only; `fred.stlouisfed.org` allows every agent (crawl delay 1 s). FRED answers curl with
its default User-Agent only. Nothing raw goes into git.

    uv run python -I research/lib/wide50_fetch.py
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from wide49_fetch import FRENCH_DIR, FRENCH_FILES, FRENCH_URL  # noqa: E402

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-07"
PHIL_DIR = f"wide-50/phil/{SNAP}"
FRED_DIR = f"wide-50/fred/{SNAP}"
PHIL_URL = (
    "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/"
    "data-files/xlsx/{name}"
)
PHIL_FILES = ("cumMvMd.xlsx",)
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
FRED_IDS = ("CUMFNS", "TCU")
AGENT = "research-script"  # generic; the Philadelphia Fed answers it, FRED does not


def _curl(url: str, agent: str | None = None) -> bytes:  # pragma: no cover - network
    from fredexit import refuse  # fred-exit-1: no request to a FRED Services host

    refuse(url)
    cmd = ["curl", "-sS", "-f", "-m", "180"]
    if agent:
        cmd += ["-A", agent]
    return subprocess.run([*cmd, url], check=True, capture_output=True).stdout


def _once(
    root: Path, rel: str, url: str, agent: str | None, pause: float
) -> None:  # pragma: no cover
    if (root / rel).exists():
        return
    write_once(root, rel, _curl(url, agent), url)
    print(rel, (root / rel).stat().st_size, flush=True)
    time.sleep(pause)


def main() -> None:  # pragma: no cover - network
    root = cache_root()
    for name in FRENCH_FILES:
        _once(root, f"{FRENCH_DIR}/{name}", FRENCH_URL.format(name=name), None, 1.0)
    for name in PHIL_FILES:
        _once(root, f"{PHIL_DIR}/{name}", PHIL_URL.format(name=name), AGENT, 2.0)
    for sid in FRED_IDS:
        _once(root, f"{FRED_DIR}/{sid}.csv", FRED_URL.format(sid=sid), None, 1.5)


if __name__ == "__main__":
    main()
