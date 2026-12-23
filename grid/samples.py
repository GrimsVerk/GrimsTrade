"""Training samples for further training of Chronos-3: what it would have seen at past issue times.

    python grid/samples.py --dev [--jobs 6]      # writes samples/<group>/<name>.npz

One sample is a station and an issue time (06:00 and 18:00 UTC every day): the same input rows as in
`zeroshot.py`, the outcomes of the next three days, and when each outcome was published. A training run may
use an outcome only if it was published before the moment it trains.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from gridlib import DATA, dev_keys, key, provider
from table import load_frame
from zeroshot import STEP, build

CTX, HOR = 60 * 96, 304
FIRST = pd.Timestamp("2024-02-01T06:00", tz="UTC")  # where the benchmark lets training start


def one(k: str) -> str:
    tp = provider()
    t = next(t for t in tp.get_targets() if key(t) == k)
    f = DATA / "samples" / f"{k}.npz"
    if f.exists():
        return f"{k}: done before"
    issues = pd.date_range(FIRST, pd.Timestamp(t.benchmark_end).tz_convert("UTC"), freq="12h")
    got = list(build(t, issues, "base", CTX, HOR, tp, None))
    iss = pd.DatetimeIndex([i for i, _ in got]).as_unit("ns")
    x = np.stack([m for _, m in got])
    x[:, 0, CTX:] = np.nan  # the outcomes are kept apart
    lf = load_frame(tp, t)
    y, at = np.full((2, len(iss), HOR), np.nan)
    known = pd.DatetimeIndex(lf["available_at"]).as_unit("ns").asi8.astype("f8")
    for i, s in enumerate(iss):
        rows = lf.index.get_indexer(pd.date_range(s, periods=HOR, freq=STEP))
        ok = rows >= 0
        y[i, ok] = lf["load"].to_numpy()[rows[ok]]
        at[i, ok] = known[rows[ok]]
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp.npz")
    served = (iss >= pd.Timestamp(t.benchmark_start)) & (iss.hour == 6)
    np.savez(tmp, issues=iss.asi8, served=served, x=x, y=y.astype("f4"), at=at)
    tmp.rename(f)
    return f"{k}: {len(iss)} samples"


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--dev", action="store_true")
    p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    ts = provider().get_targets()
    ks = sorted(dev_keys(ts) if a.dev else {key(t) for t in ts})
    with ProcessPoolExecutor(a.jobs) as ex:
        for line in ex.map(one, ks):
            print(line, flush=True)


if __name__ == "__main__":
    main()
