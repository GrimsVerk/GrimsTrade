"""Lane wide-59: fetch the inputs of gates W97 `shelter-share` and W98 `starts-gap` into the cache.

- Philadelphia Fed real-time data set, housing starts (`hstartsMvMd.xlsx`, monthly vintages
  1968:M2 on) -> `wide-59/phil/2026-12-07/` (W98's dose, as known).
- FRED graph CSVs, today's series -> `wide-59/fred/2026-12-07/`: annual PCE housing
  (`DHSGRC1A027NBEA`), housing and utilities (`DHUTRC1A027NBEA`) and total PCE (`PCECA`), 1929 on
  (W97's dose); quarterly housing and utilities (`DHUTRC1Q027SBEA`) and PCE (`PCEC`), 1959 on
  (W97's shown cell); today's housing starts (`HOUST`) and permits (`PERMIT`) (W98's cells).

robots.txt read 2026-12-07: `fred.stlouisfed.org` allows every agent except graph images and
search pages (crawl delay 1 s); `www.philadelphiafed.org` disallows `/api/`, error pages and
search only. Generic User-Agent (no contact e-mail). Nothing raw goes into git.

    uv run python -I research/lib/wide59_fetch.py
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-07"
PHIL_DIR = f"wide-59/phil/{SNAP}"
FRED_DIR = f"wide-59/fred/{SNAP}"
PHIL_URL = (
    "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/"
    "data-files/xlsx/{name}"
)
PHIL_FILES = ("hstartsMvMd.xlsx",)
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}"
FRED_IDS = (
    "DHSGRC1A027NBEA",
    "DHUTRC1A027NBEA",
    "PCECA",
    "DHUTRC1Q027SBEA",
    "PCEC",
    "HOUST",
    "PERMIT",
)
AGENT = "research-script"  # generic; the Philadelphia Fed answers it, FRED takes curl's default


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
    for name in PHIL_FILES:
        _once(root, f"{PHIL_DIR}/{name}", PHIL_URL.format(name=name), AGENT, 2.0)
    for sid in FRED_IDS:
        _once(root, f"{FRED_DIR}/{sid}.csv", FRED_URL.format(sid=sid), None, 1.5)


if __name__ == "__main__":
    main()
