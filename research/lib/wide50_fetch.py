"""Lane wide-50: fetch the inputs of gate W81 `capacity-drop` into the cache (cloud run).

- Philadelphia Fed real-time data set, capacity utilisation in manufacturing, monthly vintages
  1979:M8 on, each with the history from 1948 -> `wide-50/phil/2026-12-07/cumMvMd.xlsx` (the
  dose, as known).
- P8 `G.17 CAPUTL.B00004.S` (manufacturing) and `G.17 CAPUTL.B50001.S` (total industry), today's series ->
  `wide-50/<P8>/2026-12-07/` (shown cells only).
- Ken French's factor files are read from `french/2026-12-07/` (fetched by wide-49's fetcher
  on the same day; fetched here only if missing).

robots.txt read 2026-12-07: `www.philadelphiafed.org` disallows `/api/`, the error pages and
search only; P8's host allows every agent (crawl delay 1 s). P8 answers curl with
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

from snaps import p8_id, p8path  # noqa: E402
from wide49_fetch import FRENCH_DIR, FRENCH_FILES, FRENCH_URL  # noqa: E402

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-07"
PHIL_DIR = f"wide-50/phil/{SNAP}"
P8_DIR = p8path(f"wide-50/<P8>/{SNAP}")
PHIL_URL = (
    "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/"
    "data-files/xlsx/{name}"
)
PHIL_FILES = ("cumMvMd.xlsx",)
P8_URL = "https://p8.invalid/graph.csv?id={sid}"
P8_IDS = ("G.17 CAPUTL.B00004.S", "G.17 CAPUTL.B50001.S")
AGENT = "research-script"  # generic; the Philadelphia Fed answers it, P8 does not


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
    for name in FRENCH_FILES:
        _once(root, f"{FRENCH_DIR}/{name}", FRENCH_URL.format(name=name), None, 1.0)
    for name in PHIL_FILES:
        _once(root, f"{PHIL_DIR}/{name}", PHIL_URL.format(name=name), AGENT, 2.0)
    for sid in P8_IDS:
        _once(root, p8path(f"{P8_DIR}/{sid}.csv"), P8_URL.format(sid=p8_id(sid)), None, 1.5)


if __name__ == "__main__":
    main()
