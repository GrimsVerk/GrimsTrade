"""Lane wide-59: fetch the inputs of gates W97 `shelter-share` and W98 `starts-gap` into the cache.

- Philadelphia Fed real-time data set, housing starts (`hstartsMvMd.xlsx`, monthly vintages
  1968:M2 on) -> `wide-59/phil/2026-12-07/` (W98's dose, as known).
- P8 graph CSVs, today's series -> `wide-59/<P8>/2026-12-07/`: annual PCE housing
  (`BEA DHSGRC annual`), housing and utilities (`BEA DHUTRC annual`) and total PCE (`BEA DPCERC
  annual`), 1929 on
  (W97's dose); quarterly housing and utilities (`BEA DHUTRC quarterly`) and PCE (`BEA DPCERC
  quarterly`), 1959 on
  (W97's shown cell); today's housing starts (`Census NRC starts total SAAR`) and permits (`Census
  NRC permits total SAAR`) (W98's cells).

robots.txt read 2026-12-07: P8's host allows every agent except graph images and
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

from snaps import p8_id, p8path  # noqa: E402

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-07"
PHIL_DIR = f"wide-59/phil/{SNAP}"
P8_DIR = p8path(f"wide-59/<P8>/{SNAP}")
PHIL_URL = (
    "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/"
    "data-files/xlsx/{name}"
)
PHIL_FILES = ("hstartsMvMd.xlsx",)
P8_URL = "https://p8.invalid/graph.csv?id={sid}"
P8_IDS = (
    "BEA DHSGRC annual",
    "BEA DHUTRC annual",
    "BEA DPCERC annual",
    "BEA DHUTRC quarterly",
    "BEA DPCERC quarterly",
    "Census NRC starts total SAAR",
    "Census NRC permits total SAAR",
)
AGENT = "research-script"  # generic; the Philadelphia Fed answers it, P8 takes curl's default


def _curl(url: str, agent: str | None = None) -> bytes:  # pragma: no cover - network
    from p8exit import refuse  # p8-exit-1: no request to a P8 Services host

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
    for sid in P8_IDS:
        _once(root, p8path(f"{P8_DIR}/{sid}.csv"), P8_URL.format(sid=p8_id(sid)), None, 1.5)


if __name__ == "__main__":
    main()
