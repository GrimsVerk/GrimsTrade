"""Leak test of the whole chain on real data: tables, price forecast, trees and tilt.

    python grid/trials/chain_leak.py 2024-07-12 final-lean final-flat                 # after final.py forecast
    python grid/trials/chain_leak.py 2024-07-12 m4-trees-lean m4-trees-flat --devtrain  # the 19 only

In a copy of the raw data every value published after 06:00 UTC on that refit date is changed (and the load
published exactly then). Tables, price forecast and both tree models are made again from the copy, with the
saved Chronos-3 forecasts. Every final forecast issued up to and including that moment must be identical to
the saved run. Later ones must differ, or the test tests nothing. Prints no score. PASS or FAIL at the end.
"""

import os
import shutil
import subprocess
import sys

import numpy as np
import pandas as pd

from gridlib import DATA, HERE, QCOLS, RAW, RUNS, dev_keys, key, provider

names = [a for a in sys.argv[2:] if not a.startswith("--")]
devtrain = "--devtrain" in sys.argv
cut = pd.Timestamp(sys.argv[1], tz="UTC") + pd.Timedelta(hours=6)
copy = DATA / "synth-leak"  # "synth" in the name: nothing done there is logged as a try
if copy.exists():
    shutil.rmtree(copy)
shutil.copytree(RAW, copy / "liander_dataset")
changed = 0
for p in (copy / "liander_dataset").rglob("*.parquet"):
    d = pd.read_parquet(p)
    if "available_at" not in d:
        continue
    late = (d["available_at"] > cut).to_numpy()
    if "load" in d:
        late = late | (d["available_at"] == cut).to_numpy()
    for c in d.columns.drop(["timestamp", "available_at"], errors="ignore"):
        if pd.api.types.is_numeric_dtype(d[c]):
            v = d[c].to_numpy(copy=True)  # in its own number format: rounding alone moves the price trees
            v[late] = (v[late] * 7 + 1000).astype(v.dtype)
            d[c] = v
    changed += int(late.sum())
    d.to_parquet(p)
(copy / "zeroshot").symlink_to((DATA / "zeroshot").resolve())
print("rows changed:", changed, flush=True)

env = {**os.environ, "GRID_DATA": str(copy)}
py = [sys.executable, "-W", "ignore"]


def run(*args: str) -> None:
    r = subprocess.run([*py, *args], env=env, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])


run(str(HERE / "table.py"))
run(str(HERE / "market.py"))
zs = ["c3s-base" if devtrain else "c3s-gpu", "c3s-wide", "c3s-c120", "c3s-nb"]
opt = ["--step", "60", "--every", "28", "--rounds", "200", "--dev", *(["--devtrain"] if devtrain else [])]
for n in names:
    run(str(HERE / "train.py"), "--zs", *zs, "--lean", str(int("lean" in n)), "--name", n, *opt)

ts = provider().get_targets()
keys = sorted(dev_keys(ts) if devtrain else {key(t) for t in ts})
ok = True
for n in names:
    before = after = bad = moved = 0
    for k in keys:
        a, b = (
            pd.read_parquet(r / n / "backtest" / k / "predictions.parquet") for r in (RUNS, copy / "runs")
        )
        early_a, early_b = a[a["available_at"] <= cut], b[b["available_at"] <= cut]
        same_rows = early_a.index.equals(early_b.index)
        x, y = early_a[QCOLS].to_numpy(), early_b[QCOLS].to_numpy()
        bad += len(x) if not same_rows else int((x != y).any(axis=1).sum())
        before += len(x)
        late_a = a.loc[a["available_at"] > cut, QCOLS]
        late_b = b[QCOLS].reindex(late_a.index)
        after += len(late_a)
        moved += int((np.abs(late_a.to_numpy() - late_b.to_numpy()) > 0).any(axis=1).sum())
    ok &= bad == 0 and before > 0 and moved > after / 2
    print(
        f"{n}: {len(keys)} stations; issued up to {cut:%d %B %H:%M}: {bad} of {before} forecasts differ; ",
        end="",
    )
    print(f"issued later: {moved} of {after} differ", flush=True)
shutil.rmtree(copy)
print("PASS" if ok else "FAIL")
