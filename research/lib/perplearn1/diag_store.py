# ruff: noqa
"""Rank features exactly as the trial defined them, as T x N memmaps in out/diag (symbols ever in its universe only)."""

import json, os, numpy as np, pandas as pd

P = "panel"
O = "out/diag"
os.makedirs(O, exist_ok=True)
sym = json.load(open(P + "/sym.json"))
t = np.load(P + "/t.npy")
tt = pd.to_datetime(t, unit="s", utc=True)
at = lambda s: int(np.searchsorted(t, pd.Timestamp(s, tz="UTC").timestamp()))
V = np.load(P + "/v.npy", mmap_mode="r")
N0, T = V.shape
wk = np.asarray(tt.dayofweek >= 5)
HARD = set(
    "XAUUSDT XAGUSDT PAXGUSDT XAUTUSDT BTCDOMUSDT DEFIUSDT FOOTBALLUSDT BLUEBIRDUSDT USDCUSDT".split()
)
s25 = at("2025-06-01")
D = {}


def rollv(x, n):
    c = np.cumsum(np.nan_to_num(x), dtype="f8")
    r = c.copy()
    r[n:] -= c[:-n]
    return r.astype("f4")


v30d = np.full((N0, T // 24), -1.0, "f8")
for j in range(N0):
    v = np.asarray(V[j])
    live = v > 0
    a = v[wk].sum(dtype="f8") / max((live & wk).sum(), 1)
    b = v[~wk].sum(dtype="f8") / max((live & ~wk).sum(), 1)
    if sym[j] in HARD or (live.argmax() > s25 and a / max(b, 1) < 0.45):
        continue
    r = rollv(v, 720)
    e = (np.cumsum(live) >= 720) & live & (rollv(live, 24) >= 24) & (r > 0)
    v30d[j] = np.where(e, r, -1)[::24]
o = np.argsort(-v30d, 0)[:150]
top = np.zeros_like(v30d, bool)
np.put_along_axis(top, o, True, 0)
top &= v30d > 0
top[:, top.sum(0) < 30] = False
keep = np.flatnonzero(top.any(1))
N = len(keep)
json.dump([sym[j] for j in keep], open(O + "/sym.json", "w"))
G = lambda k: np.load(f"{P}/{k}.npy", mmap_mode="r")[keep].T
U = np.zeros((T, N), bool)
U[1:] = np.repeat(top[keep].T, 24, 0)[:-1]
v = G("v")
U &= v > 0
np.save(O + "/U.npy", U)


def roll(x, n):
    c = np.cumsum(np.nan_to_num(x), 0, dtype="f8")
    c[n:] -= c[:-n].copy()
    return c.astype("f4")


c = pd.DataFrame(G("c").astype("f8")).ffill(limit=72).to_numpy()
R = np.zeros((T, N), "f4")
R[1:] = np.clip(np.nan_to_num(c[1:] / c[:-1] - 1), -1, 3)
lc = np.log(c).astype("f4")
del c
np.save(O + "/R.npy", R)
fu = G("fu")
np.save(O + "/fu.npy", fu)
vol = np.maximum(np.sqrt(roll(R * R, 168) / 168), 0.002)
np.save(O + "/vol.npy", vol)


def lag(n):
    y = np.full_like(lc, np.nan)
    y[n:] = lc[:-n]
    return y


v30 = roll(v, 720)
np.save(O + "/v30.npy", v30)
S = {
    "REV1h": lambda: lag(1) - lc,
    "REV24h": lambda: lag(24) - lc,
    "MOM7d": lambda: lag(24) - lag(192),
    "MOM30d": lambda: lag(168) - lag(888),
    "CARRY": lambda: -roll(fu, 168),
    "VOLSHOCK": lambda: roll(v, 24) / v30 * 30,
    "TAKER": lambda: roll(G("tb"), 24) / np.maximum(roll(v, 24), 1),
    "LOWVOL": lambda: -vol,
    "LIQ": lambda: v30,
}
for k, f in S.items():
    x = np.where(U, f(), np.nan)
    x = np.where(np.isfinite(x), x, np.inf)
    n = np.isfinite(x).sum(1, keepdims=True)
    r = np.argsort(np.argsort(x, 1), 1).astype("f4")
    np.save(
        f"{O}/rk_{k}.npy",
        np.where(np.isfinite(x) & (n >= 30), (r + 0.5) / np.maximum(n, 1) - 0.5, 0).astype("f4"),
    )
    print(k, flush=True)
import resource

print(N, "peak GB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)
