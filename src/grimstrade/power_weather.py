"""Before the power desk locks a day: put back the weather it needs from the days before.

`python -m grimstrade.power_weather DAY`, started by `power_trail.lock` inside the work folder,
with the desk's own Python. The desk recomputes its last five days of weather features on every
lock and reads the raw files from disk, but a fresh GitHub machine has none: without this step
those days would turn into gaps. It also fills the feature rows of days on which no lock ran.
Uses the desk's own downloaders and formulas (`gfs`, `ecmwf`, `panel`), so nothing is redefined.
"""

from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from importlib import import_module
from pathlib import Path
from typing import Any

REDONE = 5  # delivery days live.py recomputes, the new one included
ATTEMPTS = 3


def main(day: date) -> None:
    import numpy as np

    panel = import_module("panel")
    loaders = {"wx": import_module("gfs"), "ec": import_module("ecmwf")}
    first = date.fromisoformat(panel.D0)
    upto = (day - first).days + 1 - REDONE  # rows the caches must hold before live.py runs
    caches = {}
    for name in ("wxfeat", "wxec"):
        with np.load(f"data/{name}.npz") as z:
            caches[name] = {k: z[k] for k in z.files}
    have = min(len(a) for c in caches.values() for a in c.values())
    # The weather for delivery day d is the model run of d-1. live.py fetches the last run itself.
    start = min(have, upto)
    runs = [first + timedelta(i - 1) for i in range(start, (day - first).days)]
    for _ in range(ATTEMPTS):
        todo = [(f, r) for f in loaders for r in runs if not Path(f, f"{r:%Y%m%d}.npz").exists()]
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda t: loaders[t[0]].day(t[1]), todo))
    lost = [f"{f}/{r}" for f in loaders for r in runs if not Path(f, f"{r:%Y%m%d}.npz").exists()]
    if lost:
        print("::warning::weather not found, left as gaps:", ", ".join(lost), flush=True)
    if have >= upto:
        return
    pandas = import_module("pandas")
    new = pandas.date_range(first + timedelta(have), first + timedelta(upto - 1))
    print(f"adding weather rows for {len(new)} days without a lock", flush=True)
    temperature_wind_sun, coarse = panel.weather(new)
    rows = {"wxfeat": {"H": temperature_wind_sun, "G": coarse}, "wxec": {"H": panel.weather2(new)}}
    for name, cache in caches.items():
        grown: dict[str, Any] = {
            k: np.concatenate([a[:have], rows[name][k]]) for k, a in cache.items()
        }
        np.savez(f"data/{name}.npz", **grown)


if __name__ == "__main__":
    main(date.fromisoformat(sys.argv[1]))
