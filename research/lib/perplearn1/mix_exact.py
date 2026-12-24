# ruff: noqa
"""Independent rebuild of the trial's three-signal mix (same rules, own code, own panel).
usage: mix_exact.py PANEL [clean]   'clean' = stock/metal filter from past data only"""

import sys, json, numpy as np, pandas as pd

P = sys.argv[1]
CLEAN = "clean" in sys.argv
sym = json.load(open(P + "/sym.json"))
t = np.load(P + "/t.npy")
L = lambda k: np.load(f"{P}/{k}.npy").T
tt = pd.to_datetime(t, unit="s", utc=True)
at = lambda s: int(np.searchsorted(t, pd.Timestamp(s, tz="UTC").timestamp()))


def roll(x, n):
    c = np.cumsum(np.nan_to_num(x), 0, dtype="f8")
    r = c.copy()
    r[n:] -= c[:-n]
    return r.astype("f4")


c = L("c").astype("f8")
v = L("v")
T, N = c.shape
live = v > 0
cf = pd.DataFrame(c).ffill(limit=72).to_numpy()
del c
R = np.zeros((T, N), "f4")
R[1:] = np.clip(np.nan_to_num(cf[1:] / cf[:-1] - 1), -1, 3)
lc = np.log(cf).astype("f4")
del cf
wk = np.asarray(tt.dayofweek >= 5)[:, None]
HARD = set(
    "XAUUSDT XAGUSDT PAXGUSDT XAUTUSDT BTCDOMUSDT DEFIUSDT FOOTBALLUSDT BLUEBIRDUSDT USDCUSDT".split()
)
hard = np.array([s in HARD for s in sym])
if not CLEAN:
    a = (v * wk).sum(0) / np.maximum((live & wk).sum(0), 1)
    b = (v * ~wk).sum(0) / np.maximum((live & ~wk).sum(0), 1)
    trad = np.broadcast_to(
        hard | ((live.argmax(0) > at("2025-06-01")) & (a / np.maximum(b, 1) < 0.45)), (T, N)
    )
else:  # expanding ratio, known at the time; needs at least two weekends (coins are >= 30 days old anyway)
    a = np.cumsum(v * wk, 0, "f8").astype("f4") / np.maximum(np.cumsum(live & wk, 0), 1)
    b = np.cumsum(v * ~wk, 0, "f8").astype("f4") / np.maximum(np.cumsum(live & ~wk, 0), 1)
    trad = hard | (a / np.maximum(b, 1) < 0.45)
v30 = roll(v, 720)
elig = (np.cumsum(live, 0) >= 720) & live & (roll(live, 24) >= 24) & ~trad & (v30 > 0)
U = np.zeros((T, N), bool)
for k in range(0, T, 24):
    x = np.where(elig[k], v30[k], -1)
    o = np.argsort(-x)[:150]
    o = o[x[o] > 0]
    if len(o) >= 30:
        U[k + 1 : k + 25, o] = True
U &= live
del elig


def lag(n):
    y = np.full_like(lc, np.nan)
    y[n:] = lc[:-n]
    return y


vol = np.maximum(np.sqrt(roll(R * R, 168) / 168), 0.002)
tb = L("tb")
fu = L("fu")
sig = {
    "CARRY": (lambda: -roll(fu, 168), 24),
    "TAKER": (lambda: roll(tb, 24) / np.maximum(roll(v, 24), 1), 168),
    "MOM30d": (lambda: lag(168) - lag(888), 168),
}


def rank(x):
    x = np.where(U & np.isfinite(x), x, np.inf)
    f = np.isfinite(x)
    n = f.sum(1, keepdims=True)
    r = np.argsort(np.argsort(x, 1), 1).astype("f4")
    return np.where(f & (n >= 30), (r + 0.5) / np.maximum(n, 1) - 0.5, 0).astype("f4")


def book(r):
    w = r / vol
    p = np.maximum(w, 0)
    m = np.maximum(-w, 0)
    sp = p.sum(1, keepdims=True)
    sm = m.sum(1, keepdims=True)
    return np.where(
        (sp > 0) & (sm > 0), 0.5 * p / np.maximum(sp, 1e-9) - 0.5 * m / np.maximum(sm, 1e-9), 0
    ).astype("f4")


def pnl(W, s, e):  # weights at close k earn bar k+2 (decide at close, fill one hour later)
    pos = W[s - 2 : e - 2]
    tr = np.abs(np.diff(W[s - 3 : e - 2], axis=0)).sum(1)
    return (pos * R[s:e]).sum(1), -(pos * fu[s:e]).sum(1), tr


day = lambda x: x[: len(x) // 24 * 24].reshape(-1, 24).sum(1)
sh = lambda x: x.mean() / x.std() * 365**0.5


def stat(W, s, e):
    g, f, tr = map(day, pnl(W, s, e))
    n = g + f - tr * 1e-3
    return dict(
        gross_px=sh(g),
        gross=sh(g + f),
        turn_day=tr.mean(),
        net5=sh(g + f - tr * 5e-4),
        net10=sh(n),
        net20=sh(g + f - tr * 2e-3),
        net10_yr=n.mean() * 365,
        vol_yr=n.std() * 365**0.5,
    )


per = [
    ("train", "2020-09-01", "2025-01-01"),
    ("2025-01..2026-11", "2025-01-01", "2026-12-01"),
    ("2025-01..10", "2025-01-01", "2025-11-01"),
    ("2025-11..2026-11", "2025-11-01", "2026-12-01"),
]
rows = []
W = 0
for k, (f, H) in sig.items():
    w = roll(book(rank(f())), H) / H
    W = W + w / 3
    for p, s, e in per:
        rows.append(dict(sig=k, per=p, **stat(w, at(s), min(at(e), T))))
for p, s, e in per:
    rows.append(dict(sig="MIX", per=p, **stat(W, at(s), min(at(e), T))))
pd.set_option("display.width", 200)
print("mode", "clean" if CLEAN else "as trial", "ever in universe", U.any(0).sum())
print(pd.DataFrame(rows).round(3).to_string())
g, f, tr = map(day, pnl(W, at("2020-09-01"), T))
np.savez(f"out/mix_{'clean' if CLEAN else 'trial'}.npz", g=g, f=f, tr=tr)
import resource

print("peak GB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
