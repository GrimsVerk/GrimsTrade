import sys, numpy as np, pandas as pd
from gridlib import *
from stack import *
from train import WIDE

IQ = [2, 3, 5, 7, 9, 11, 12]
sets = [s.split("+") for s in sys.argv[1:]]
names = sorted({n for s in sets for n in s})
R = {tuple(s): [] for s in sets}
for t in provider().get_targets():
    k = key(t)
    if k not in dev_keys(provider().get_targets()) or not has_zeroshot(names, k):
        continue
    d = pd.read_parquet(CACHE / "table" / f"{k}.parquet", columns=["y", "scored", "s_abs"])
    Q = {n: zeroshot_on(d.index, n, k, WIDE) for n in names}
    y = d.y.to_numpy()
    ok = d.scored.to_numpy() & np.isfinite(d.s_abs.to_numpy())
    m = ok & np.all([np.isfinite(v).all(1) for v in Q.values()], 0)
    full = y[ok]
    for s in R:
        R[s].append(
            fast_scores(y[m], lean(np.mean([Q[n][m] for n in s], 0), WIDE, d.s_abs.to_numpy()[m]), full=full)
        )
for s, v in R.items():
    v = pd.DataFrame(v)
    print("+".join(s), len(v), v.mean().round(5).to_dict())
    log_try(
        "blend " + "+".join(s), "dev", v.mean().to_dict(), "tilted average, days all runs share", n=len(v)
    )
