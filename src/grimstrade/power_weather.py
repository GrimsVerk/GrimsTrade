"""The weather the power desk needs before it can lock a day.

    python -m grimstrade.power_weather catchup DAY   weather of the days before, any time
    python -m grimstrade.power_weather wait DAY      wait for last night's two model runs

Started by `power_trail.lock` inside the work folder, with the desk's own Python. The desk works
out the last days of its weather table again on every lock and reads the raw files from disk, but
a fresh GitHub machine has none: `catchup` puts them back, and fills the rows of days on which no
lock ran. `wait` returns once both files for DAY are on disk. The European model has come out at
07:34 UTC on 109 of 110 days, once at 11:18, so after PATIENCE the desk goes on with one model.
Uses the desk's own downloaders and formulas (`gfs`, `ecmwf`, `panel`): nothing is redefined.
"""

from __future__ import annotations

import sys
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, timedelta
from datetime import time as clock
from importlib import import_module
from pathlib import Path
from typing import Any

REDONE = 5  # delivery days live.py works out again, the new one included
ATTEMPTS = 3
MODELS = {"wx": "gfs", "ec": "ecmwf"}  # raw folder -> the desk's downloader
PATIENCE = clock(8, 10)  # UTC: then one model is enough. Serbia and Switzerland close at 09:00
POLL = 30  # seconds


def _file(folder: str, run: date) -> Path:
    return Path(folder, f"{run:%Y%m%d}.npz")


def catchup(day: date) -> None:
    import numpy as np

    panel = import_module("panel")
    first = date.fromisoformat(panel.D0)
    upto = (day - first).days + 1 - REDONE  # rows the tables must hold before live.py runs
    have = min(len(np.load(f)["H"]) for f in panel.WX.values())
    # The weather for delivery day d is the model run of d-1. The last run is for `wait`.
    runs = [first + timedelta(i - 1) for i in range(min(have, upto), (day - first).days)]
    for _ in range(ATTEMPTS):
        todo = [(f, r) for f in MODELS for r in runs if not _file(f, r).exists()]
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda t: import_module(MODELS[t[0]]).day(t[1]), todo))
    lost = [f"{f}/{r}" for f in MODELS for r in runs if not _file(f, r).exists()]
    if lost:
        print("::warning::weather not found, left as gaps:", ", ".join(lost), flush=True)
    if have < upto:
        print(f"adding weather rows for {upto - have} days without a lock", flush=True)
        pandas = import_module("pandas")
        panel.tables(pandas.date_range(first, first + timedelta(upto - 1)))


def wait(
    day: date,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
    sleep: Callable[[float], None] = time.sleep,
) -> list[str]:
    """Fetch both models' runs of the night before `day` as they come out. Returns what is there:
    both, or from PATIENCE on whatever has come. Without any it goes on waiting; the caller's
    deadline ends that."""
    run = day - timedelta(days=1)
    patience = datetime.combine(run, PATIENCE, UTC)
    said = ""
    while True:
        for folder, name in MODELS.items():
            model: Any = import_module(name)
            try:
                if not _file(folder, run).exists() and model.ready(run):
                    model.day(run)
            except Exception as e:  # a lost connection: the next round asks again
                print(f"{name}: {type(e).__name__}", flush=True)
        there = [name for folder, name in MODELS.items() if _file(folder, run).exists()]
        if len(there) == len(MODELS) or (there and now() >= patience):
            if len(there) < len(MODELS):
                print(f"::warning::only {there[0]} came out in time", flush=True)
            print(f"weather there at {now():%H:%M} UTC: {', '.join(there)}", flush=True)
            return there
        if said != (said := ", ".join(there) or "nothing"):
            print(f"{now():%H:%M} UTC, weather so far: {said}", flush=True)
        sleep(POLL)


if __name__ == "__main__":
    day_ = date.fromisoformat(sys.argv[2])
    if sys.argv[1] == "catchup":
        catchup(day_)
    else:
        wait(day_)
