"""Pick the latest dated snapshot in the shared data cache.

Snapshot folders (and FRED files) are named by their fetch date, `YYYY-MM-DD`. Other lanes add
named folders next to them (e.g. `yahoo-1d/combo2-spgsci`), which sort after the dated ones;
"last-sorted entry" therefore is not "latest snapshot". Only dated names count here.
"""

from __future__ import annotations

import re
from pathlib import Path

DATED = re.compile(r"\d{4}-\d{2}-\d{2}")

# Pinned snapshots, relative to the cache root. Lanes whose records cite a fixed fetch read these
# folders on purpose (not the latest one), so a rerun reproduces the recorded numbers. Name every
# pinned folder here, once; `tests/test_cache_picks.py` fails on a hard-coded copy elsewhere.
YAHOO_1D_PIN = "yahoo-1d/2026-11-12"
FRENCH_PIN = "french/2026-11-12"  # Ken French's factor and industry files
FRENCH_WIDE49_PIN = "french/2026-12-07"  # factor files fetched by wide-49, read by wide-50
SHILLER_PIN = "shiller/2026-11-12"  # Shiller's ie_data.xls
CBOE_PIN = "cboe/2026-11-12"  # Cboe index histories (VIX, ...)
FEAR_GREED_PIN = "fear-greed/2026-11-12"  # fear and greed index history
PHILLY_RTDSM_PIN = "philly-rtdsm/2026-11-12"  # Philadelphia Fed real-time data set
YALE_IMM_PIN = "data-wide-2/yale/2026-11-25"  # Yale ICF files (IMM Totaldata.csv); never committed


def latest_dated(base: Path, suffix: str = "", need: str | None = None) -> Path:
    """The last-dated entry `YYYY-MM-DD<suffix>` under `base`.

    With `suffix=""` only folders count (and, with `need`, only folders holding that file);
    otherwise only files named `YYYY-MM-DD<suffix>`.
    """
    picks = []
    for p in base.iterdir():
        stem = p.name[: len(p.name) - len(suffix)] if suffix else p.name
        if not (p.name.endswith(suffix) and DATED.fullmatch(stem)):
            continue
        if (p.is_file() if suffix else p.is_dir()) and (need is None or (p / need).exists()):
            picks.append(p)
    if not picks:
        what = f"YYYY-MM-DD{suffix}" + (f"/{need}" if need else "")
        raise FileNotFoundError(f"no dated snapshot {what} under {base}")
    return max(picks, key=lambda p: p.name)
