"""Lane held-rows-rebuild-1: fetch the Philadelphia Fed real-time industrial production vintages.

W83's open route (wide-51's held row; gate-power-custody, gate-power-cure-1): the Real-Time Data
Set's total industrial production index, monthly vintages (`iptMvMd.xlsx`), into a new dated
folder `held-rows-rebuild-1/phil/2026-12-09/` (manifest line with sha256). A name the site does
not serve is skipped (a real workbook starts with the zip magic `PK`; an error page is not kept).

robots.txt (copy of 2026-12-08, inputs-wide-1): `www.philadelphiafed.org` disallows `/api/`, error
pages and search only; the RTDS files were fetched by script before (wide-59, wide-61,
dose-rebuild-1, gate-power-cure-1). Source ruled free and open (P6 -> open, CoS 2026-12-08 05:42
UTC); files never committed. Generic User-Agent, no contact e-mail, 2 s between requests.

    uv run python -I research/lib/heldrebuild1_fetch.py
"""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from p8exit import refuse  # noqa: E402

from grimstrade.cache import cache_root, write_once  # noqa: E402

SNAP = "2026-12-09"
PHIL_DIR = f"held-rows-rebuild-1/phil/{SNAP}"
PHIL_URL = (
    "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/"
    "data-files/xlsx/{name}"
)
PHIL_FILES = ("iptMvMd.xlsx",)  # industrial production index, total: monthly vintages
AGENT = "research-script"


def _curl(url: str) -> subprocess.CompletedProcess[bytes]:  # pragma: no cover - network
    """One GET by curl; refuses a P8 URL before any request (as doserebuild1._curl)."""
    refuse(url)
    return subprocess.run(
        ["curl", "-sS", "-f", "-L", "-m", "180", "-A", AGENT, url], capture_output=True
    )


def main() -> None:  # pragma: no cover - network
    root = cache_root()
    for name in PHIL_FILES:
        rel = f"{PHIL_DIR}/{name}"
        if (root / rel).exists():
            continue
        url = PHIL_URL.format(name=name)
        r = _curl(url)
        if r.returncode != 0 or not r.stdout.startswith(b"PK"):
            print(f"{name}: not served (curl {r.returncode}, {len(r.stdout)} bytes); skipped")
        else:
            write_once(root, rel, r.stdout, url)
            print(rel, len(r.stdout), flush=True)
        time.sleep(2.0)


if __name__ == "__main__":
    main()
