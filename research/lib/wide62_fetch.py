"""Lane wide-62: fetch the inputs of gates W103 `profit-disagreement` and W104 `anxious-index`
into the cache.

- Philadelphia Fed Survey of Professional Forecasters (keyless), mean level forecasts
  (`meanLevel.xlsx`, sheet RECESS = mean probability of a fall in real output; RECESS2 is the
  "Anxious Index"; not used: no RECESS sheet), the mean probability file `prob.xlsx` (sheet
  RECESS, by survey date: W104's dose), the Anxious Index chart file (dated by the quarter of the
  decline, a cross-check) and the deadline / release-date list
  -> `wide-62/spf/2026-12-07/`.
- The dispersion file `Dispersion_2.xlsx` (sheet CPROF, W103's dose) is read from wide-12's
  cache copy `philly-spf/2026-11-19/` (no new download).

robots.txt read 2026-12-07: `www.philadelphiafed.org` disallows `/api/`, error pages and search
only. Generic User-Agent (no contact e-mail). Nothing raw goes into git.

    uv run python -I research/lib/wide62_fetch.py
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
SPF_DIR = f"wide-62/spf/{SNAP}"
BASE = "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/survey-of-professional-forecasters/"
FILES = {
    "meanLevel.xlsx": BASE + "historical-data/meanLevel.xlsx",
    "anxious_index_chart.xlsx": BASE + "anxious-index/anxious_index_chart.xlsx",
    "spf-release-dates.txt": BASE + "spf-release-dates.txt",
    "prob.xlsx": BASE + "historical-data/prob.xlsx",
}
AGENT = "research-script"  # generic


def _curl(url: str) -> bytes:  # pragma: no cover - network
    cmd = ["curl", "-sS", "-f", "-m", "180", "-A", AGENT, url]
    return subprocess.run(cmd, check=True, capture_output=True).stdout


def main() -> None:  # pragma: no cover - network
    root = cache_root()
    for name, url in FILES.items():
        rel = f"{SPF_DIR}/{name}"
        if (root / rel).exists():
            continue
        write_once(root, rel, _curl(url), url)
        print(rel, (root / rel).stat().st_size, flush=True)
        time.sleep(2.0)


if __name__ == "__main__":
    main()
