"""Lane wide-61: fetch the inputs of gates W101 `invest-rate` and W102 `public-capital`.

- Philadelphia Fed real-time data set, quarterly vintages of real business fixed investment
  (`rinvbfQvQd.xlsx`) and real output (`routputQvQd.xlsx`) -> `wide-61/phil/2026-12-07/`
  (W101's dose, as known).
- P8 graph CSVs, today's series -> `wide-61/<P8>/2026-12-07/`: gross government investment
  (`BEA A782RC quarterly`, quarterly) and the government net capital stock (`BEA government net
  capital stock annual`, annual)
  (W102's dose); private nonresidential fixed investment (`BEA A008RC quarterly`), nominal GDP (`BEA
  A191RC quarterly`), the private
  nonresidential net stock (`BEA private nonresidential net capital stock annual`), real business
  fixed investment (`BEA A008RX quarterly`) and real
  GDP (`BEA A191RX quarterly`) (W101's shown cells).

robots.txt read 2026-12-07: P8's host allows every agent except graph images and
search pages (crawl delay 1 s); `www.philadelphiafed.org` disallows `/api/`, error pages and
search only. Generic User-Agent (no contact e-mail). Nothing raw goes into git.

    uv run python -I research/lib/wide61_fetch.py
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
PHIL_DIR = f"wide-61/phil/{SNAP}"
P8_DIR = p8path(f"wide-61/<P8>/{SNAP}")
PHIL_URL = (
    "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/"
    "data-files/xlsx/{name}"
)
PHIL_FILES = ("rinvbfQvQd.xlsx", "routputQvQd.xlsx")
P8_URL = "https://p8.invalid/graph.csv?id={sid}"
P8_IDS = (
    "BEA A782RC quarterly",
    "BEA government net capital stock annual",
    "BEA A008RC quarterly",
    "BEA A191RC quarterly",
    "BEA private nonresidential net capital stock annual",
    "BEA A008RX quarterly",
    "BEA A191RX quarterly",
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
