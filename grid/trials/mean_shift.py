"""Development-station experiments on the first correction step: one mean model that shifts all quantiles."""

import sys, time, json, numpy as np, pandas as pd, lightgbm as lgb
from gridlib import *
from stack import *
from train import features, ns, WIDE
from stack import lean as LQ

IQ = [2, 3, 5, 7, 9, 11, 12]
zs = sys.argv[1].split(",")
tag = sys.argv[2]
only = sys.argv[3:]
ks = {k for k in dev_keys(provider().get_targets()) if has_zeroshot(zs, k)}
df = load_tables(keys=ks)
df = df[df.issue >= df.loc[df.served, "issue"].min()].reset_index(drop=True)
X, z, rng = features(df, zs)
y = df.y.to_numpy()
iss, known = ns(df.issue), ns(df.avail)
sa = df.s_abs.to_numpy()
base = LQ(z, WIDE, sa)
bad = ~np.isfinite(sa)
base[bad] = z[bad][:, IQ]
good = np.isfinite(y) & np.isfinite(base).all(1) & (rng > 0) & df.served.to_numpy()
w = np.clip(abs(y) / sa, 0.1, 1)
w = np.where(np.isfinite(w), w, 0)
mn = (ns(df.t) // 60_000_000_000) % 1440
dn = ns(df.t) // 86_400_000_000_000
even = (mn + (dn % 4) * 15) % 60 == 0
DAY = 86_400_000_000_000
first = iss[good].min() + 21 * DAY
XV = X.to_numpy("f4")
cols = list(X)


def grp(q):
    s = score_frame(df, q)
    return s[["w", "u", "mae"]].mean().round(5).to_dict(), s.assign(g=s.key.str.split("/").str[0]).groupby(
        "g"
    ).w.mean().round(4).to_dict()


print("base", len(ks), grp(base), flush=True)


def shift(par, rounds, sub, every=28, weight=True, halflife=0):
    out = np.zeros(len(y))
    r = (y - base[:, 3]) / rng
    st = first
    while st <= iss.max():
        tr = np.flatnonzero(good & even & (known < st))
        te = np.flatnonzero((iss >= st) & (iss < st + every * DAY) & np.isfinite(base).all(1))
        ww = w[tr] if weight else np.ones(len(tr))
        if halflife:
            ww = ww * 0.5 ** ((st - iss[tr]) / DAY / halflife)
        n = int(rounds * min(1, 0.3 + 0.7 * (st - first) / DAY / 150))
        m = lgb.train(
            dict(
                objective="huber", alpha=0.15, num_threads=1, verbosity=-1, bagging_freq=1, max_bin=63, **par
            ),
            lgb.Dataset(XV[tr][:, sub], label=np.clip(r[tr], -0.5, 0.5), weight=ww),
            n,
        )
        out[te] = m.predict(XV[te][:, sub])
        st += every * DAY
    return out


P = dict(
    learning_rate=0.04,
    num_leaves=15,
    min_child_samples=500,
    feature_fraction=0.4,
    bagging_fraction=0.5,
    lambda_l2=20.0,
)
all_ = list(range(len(cols)))
few = [
    i
    for i, c in enumerate(cols)
    if not c.startswith(("x_E", "x_nl", "x_price")) and not c.endswith(("_old", "_near"))
]
C = {
    "A15": (P, 250, all_, {}),
    "A31": ({**P, "num_leaves": 31, "min_child_samples": 200}, 300, all_, {}),
    "A7": ({**P, "num_leaves": 7, "min_child_samples": 1000}, 400, all_, {}),
    "few15": (P, 250, few, {}),
    "big": ({**P, "min_child_samples": 2000, "lambda_l2": 200.0}, 250, all_, {}),
    "hl90": (P, 250, all_, {"halflife": 90}),
}
S = {}
for n, (p, r, sub, kw) in C.items():
    if only and n not in only:
        continue
    t = time.time()
    s = shift(p, r, sub, **kw)
    S[n] = s
    for f in (0.5, 1.0):
        g = grp(np.sort(base + f * (s * rng)[:, None], 1))
        print(n, f, g, "%.0fs" % (time.time() - t), flush=True)
        log_try(f"exp1-{tag}-{n}", "dev", g[0], f"mean-shift correction, strength {f}", n=len(ks))
np.savez(DATA / "cache" / f"exp1-{tag}.npz", **S)
