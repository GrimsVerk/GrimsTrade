"""Lane money-growth-1: fetch the input of gate W106 `money-growth`.

- Philadelphia Fed Real-Time Data Set for Macroeconomists, M2 money stock, quarterly vintages of
  monthly observations (`m2QvMd.xlsx`; high-frequency source the Federal Reserve Board's H.6
  release) -> `money-growth-1/phil/2026-12-08/`.

robots.txt read 2026-12-08: `www.philadelphiafed.org` disallows `/api/`, error pages and search
only. Terms read 2026-12-08 ("Online Terms of Use and Privacy Notice", /about-us/privacy-notice):
"The content provided on this website may be used for informational, educational, and research
purposes only"; no clause on caching or scripted access. Research use only; the raw file is never
committed. Generic User-Agent (no contact e-mail). No FRED or ALFRED host is contacted (fred-exit-1).

    uv run python -I research/lib/moneygrowth1_fetch.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-08"
PHIL_DIR = f"money-growth-1/phil/{SNAP}"
URL = (
    "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/"
    "data-files/xlsx/m2QvMd.xlsx"
)
AGENT = "research-script"


def main() -> None:  # pragma: no cover - network
    root = cache_root()
    rel = f"{PHIL_DIR}/m2QvMd.xlsx"
    if (root / rel).exists():
        return
    cmd = ["curl", "-sS", "-f", "-m", "180", "-A", AGENT, URL]
    data = subprocess.run(cmd, check=True, capture_output=True).stdout
    write_once(root, rel, data, URL)
    print(rel, (root / rel).stat().st_size, flush=True)


if __name__ == "__main__":
    main()
