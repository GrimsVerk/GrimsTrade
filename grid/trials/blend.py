"""Averages of zero-shot runs, on the days that all of them have, development stations only.

    python grid/trials/blend.py c3s-base c3s-wide c3s-base+c3s-wide [--save]

Prints the tilted and the plain score of every average and logs them. `--save` also writes each as a run
(`mix-A+B` and `mix-A+B-lean`), for `gain.py`.
"""

import sys

import numpy as np
import pandas as pd

from gridlib import dev_keys, fast_scores, log_try, provider
from stack import has_zeroshot, lean, load_tables, save_run, zeroshot_on
from train import WIDE

IQ = [2, 3, 5, 7, 9, 11, 12]
sets = [s.split("+") for s in sys.argv[1:] if not s.startswith("--")]
names = sorted({n for s in sets for n in s})
keys = {k for k in dev_keys(provider().get_targets()) if has_zeroshot(names, k)}
df = load_tables(["y", "issue", "served", "scored", "s_abs", "key"], keys)
groups = df.groupby("key", observed=True).indices
Q = {n: np.full((len(df), len(WIDE)), np.nan) for n in names}
for k, g in groups.items():
    for n in names:
        Q[n][g] = zeroshot_on(pd.DatetimeIndex(df["t"].to_numpy()[g], tz="UTC"), n, k, WIDE)
both = np.all([np.isfinite(v).all(1) for v in Q.values()], 0)
y, s_abs, scored = (df[c].to_numpy() for c in ("y", "s_abs", "scored"))
for s in sets:
    q = np.mean([Q[n] for n in s], 0)
    q[~both] = np.nan
    plain = q[:, IQ]
    tilted = np.where(np.isfinite(s_abs)[:, None], lean(np.nan_to_num(q), WIDE, s_abs), plain)
    tilted[~both] = np.nan
    label = "+".join(s)
    for how, p in (("tilted", tilted), ("plain", plain)):
        rows = [fast_scores(y[m], p[m], full=y[g[scored[g]]]) for g in groups.values()
                for m in [g[scored[g] & both[g]]]]  # fmt: skip
        v = pd.DataFrame(rows)
        days = (scored & both).sum() / 96
        print(f"{label:40} {how:6} {len(v)} stations {days:.0f} days", v.mean().round(5).to_dict())
        log_try(f"blend {label}", "dev", v.mean().to_dict(), f"{how} average, days shared by {names}", len(v))
        if "--save" in sys.argv:
            save_run(f"mix-{label}" + ("-lean" if how == "tilted" else ""), df, p)
