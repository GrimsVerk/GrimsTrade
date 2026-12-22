# ruff: noqa
"""Decision grid (every 6 h: closes at 00, 06, 12, 18 UTC), past-only universe, ranked features, forward returns.
usage: features.py PANELDIR OUTDIR [scramble BAR]   'scramble' replaces every bar after BAR by noise: rows up to BAR must not change."""

import json, os, sys, numpy as np, pandas as pd

sys.path.insert(0, "code")
from tradfi import is_tradfi

P, O = sys.argv[1], sys.argv[2]
SCR = int(sys.argv[4]) if len(sys.argv) > 4 else None
os.makedirs(O + "/f", exist_ok=True)
TOP = 150
allsym = json.load(open(P + "/sym.json"))
sym = json.load(open(P + "/uni200.json"))
keep = [allsym.index(s) for s in sym]

t = np.load(P + "/t.npy")
T = len(t)
N = len(sym)
tt = pd.to_datetime(t, unit="s", utc=True)
wk = np.asarray(tt.dayofweek >= 5)[:, None]
rng = np.random.default_rng(1)


def L(k):
    x = np.load(f"{P}/{k}.npy", mmap_mode="r")[keep].T.copy()
    if SCR is not None:
        tail = x[SCR + 1 :]
        x[SCR + 1 :] = tail[rng.permutation(len(tail))] * rng.uniform(0.3, 3, tail.shape).astype(
            "f4"
        )
    return x


def cum(x, n):
    c = np.cumsum(np.nan_to_num(x), 0, dtype="f8")
    c[n:] -= c[:-n].copy()
    return c.astype("f4")


v = L("v")
live = v > 0
g = np.arange(5, T - 8, 6)
G = len(g)  # g: the last closed bar at the decision; t[g]+3600 is 00/06/12/18
c = pd.DataFrame(L("c")).ffill(limit=72).to_numpy("f4")
lc = np.log(c)
R = np.zeros((T, N), "f4")
R[1:] = np.clip(np.nan_to_num(c[1:].astype("f8") / c[:-1] - 1), -0.99, 3).astype("f4")
a = np.cumsum(v * wk, 0, "f8")[g] / np.maximum(np.cumsum(live & wk, 0, "i4")[g], 1)
b = np.cumsum(v * ~wk, 0, "f8")[g] / np.maximum(np.cumsum(live & ~wk, 0, "i4")[g], 1)
trad = (a / np.maximum(b, 1) < 0.45) | np.array([is_tradfi(s) for s in sym])
del a, b
age = np.cumsum(live, 0, "i4")
v30 = cum(v, 720)
v24 = cum(v, 24)
elig = (age[g] >= 720) & live[g] & (cum(live, 24)[g] >= 24) & ~trad & (v30[g] > 0)
S = np.full((G, TOP), -1, "i2")
for i in range(G):  # the list changes once a day, at the 00:00 decision
    if i % 4 == 3 or i == 0 or t[g[i]] // 3600 % 24 == 23:
        x = np.where(elig[i], v30[g[i]], -1)
        o = np.argsort(-x, kind="stable")[:TOP]
        o = o[x[o] > 0]
        cur = o if len(o) >= 30 else o[:0]
    m = cur[live[g[i]][cur] & (cum_ok := elig[i][cur])]
    S[i, : len(m)] = m
ok = S >= 0
idx = np.where(ok, S, 0)
row = np.arange(G)[:, None]


def put(name, x, at_grid=False):
    x = (x if at_grid else x[g])[row, idx]
    x = np.where(ok & np.isfinite(x), x, np.inf)
    f = np.isfinite(x)
    n = f.sum(1, keepdims=True)
    r = np.argsort(np.argsort(x, 1, kind="stable"), 1, kind="stable")
    np.save(
        f"{O}/f/{name}.npy",
        np.where(f & (n >= 20), (r + 0.5) / np.maximum(n, 1) - 0.5, 0).astype("f2"),
    )
    names.append(name)


names = []


def lag(n):
    y = np.full_like(lc, np.nan)
    y[n:] = lc[:-n]
    return y


for nm, a_, b_ in (
    ("r1", 0, 1),
    ("r6", 0, 6),
    ("r24", 0, 24),
    ("r72", 0, 72),
    ("r168", 0, 168),
    ("m7", 24, 192),
    ("m30", 168, 888),
    ("m90", 720, 2880),
):
    put(nm, (lag(a_) if a_ else lc) - lag(b_))
R2 = R * R
vol7 = np.maximum(np.sqrt(cum(R2, 168) / 168), 0.001)
vol30 = np.maximum(np.sqrt(cum(R2, 720) / 720), 0.001)
put("vol7", vol7)
put("vol30", vol30)
put("volr", np.sqrt(cum(R2, 24) / 24) / vol7)
put("skew", cum(R2 * R, 168) / 168 / vol7**3)
np.save(O + "/vol.npy", vol7[g])
del vol7
D = cum(R, 24)
put("max30", pd.DataFrame(D).rolling(720, min_periods=100).max().to_numpy("f4"))
del D
put("hi30", lc - pd.DataFrame(lc).rolling(720, min_periods=100).max().to_numpy("f4"))
put("liq", v30)
put("vsh", v24 / v30)
put("v7", cum(v, 168) / v30)
put("illiq", cum(np.abs(R), 720) / v30)
np.save(O + "/adv.npy", (v30 / 30)[g])
tb = L("tb")
put("tb1", cum(tb, 24) / np.maximum(v24, 1))
put("tb7", cum(tb, 168) / np.maximum(cum(v, 168), 1))
put("tb30", cum(tb, 720) / v30)
del tb
n = L("n")
put("tsz", v30 / np.maximum(cum(n, 720), 1))
put("tszr", v24 / np.maximum(cum(n, 24), 1) / (v30 / np.maximum(cum(n, 720), 1)))
del n
put("age", age.astype("f4"))
# beta to an equal-weight market of the current universe, 30 days
U = np.zeros((G, N), bool)
U[row, idx] = ok
Uh = np.zeros((T, N), bool)
Uh[g[0] + 1 : g[-1] + 7] = np.repeat(U, 6, 0)[: len(Uh[g[0] + 1 : g[-1] + 7])]
mk = ((np.where(Uh, R, 0)).sum(1) / np.maximum(Uh.sum(1), 1)).astype("f4")[:, None]
mv = cum(mk * mk, 720)
beta = cum(R * mk, 720) / np.maximum(mv, 1e-9)
put("beta", beta)
np.save(O + "/beta.npy", beta[g])
put("idio", beta * np.sqrt(mv / 720) / vol30)
put("ra7", lc - lag(168) - beta * cum(mk, 168))
del beta, vol30, R2, Uh
fu = L("fu")
put("fu1", cum(fu, 24))
put("fu7", cum(fu, 168))
put("fu30", cum(fu, 720))
fl = cum(fu, 24)[g]
np.save(O + "/fu24.npy", fl)
X = {"prem": P + "/prem", "met": P + "/met"}


def ext(d, i, name=None):
    x = np.full((T, N), np.nan, "f4")
    for j, s in enumerate(sym):
        f = f"{X[d]}/{s}.npy"
        if os.path.exists(f):
            x[:, j] = np.load(f, mmap_mode="r")[i]
    if SCR is not None:
        tail = x[SCR + 1 :]
        x[SCR + 1 :] = tail[rng.permutation(len(tail))] * rng.uniform(0.3, 3, tail.shape).astype(
            "f4"
        )
    return x


if "noext" not in sys.argv:
    p = ext("prem", 1)
    q = np.isfinite(p)
    put("pr1", cum(p, 24) / np.maximum(cum(q, 24), 1))
    put("pr7", cum(p, 168) / np.maximum(cum(q, 168), 1))
    put("pr0", ext("prem", 0))
    del p, q
    if os.path.exists(X["met"] + "/done"):
        ff = lambda x: pd.DataFrame(np.where(x > 0, x, np.nan)).ffill(limit=12).to_numpy("f4")

        def lg(x, n):
            y = np.full_like(x, np.nan)
            y[n:] = x[:-n]
            return y

        x = ff(ext("met", 1))
        put("oiv", x / v30)
        x = np.log(ff(ext("met", 0)))
        put("oi1", x - lg(x, 24))
        put("oi7", x - lg(x, 168))
        put("oi30", x - lg(x, 720))
        del x
        for nm, i in (("lst", 2), ("lsp", 3), ("lsg", 4)):
            x = np.log(ff(ext("met", i)))
            put(nm, x)
            put(nm + "d", x - lg(x, 168))
# forward: filled at the close of bar g+1, held to the close of bar g+7, funding of bars g+2..g+7
cf = pd.DataFrame(L("c")).ffill().to_numpy("f4").astype("f8")
r6 = np.nan_to_num(cf[g + 7] / cf[g + 1] - 1).astype("f4")
cs = np.cumsum(fu, 0, dtype="f8")
f6 = (cs[g + 7] - cs[g + 1]).astype("f4")
np.save(O + "/r6.npy", np.clip(r6, -1, 5))
np.save(O + "/f6.npy", f6)
np.save(O + "/S.npy", S)
np.save(O + "/g.npy", g)
np.save(O + "/tg.npy", t[g] + 3600)
np.save(O + "/tradable.npy", live[g + 1])
json.dump(names, open(O + "/names.json", "w"))
json.dump(sym, open(O + "/sym.json", "w"))
import resource

print(
    "grid",
    G,
    "features",
    len(names),
    names,
    "ever",
    U.any(0).sum(),
    "mean size",
    ok.sum(1)[2000:].mean(),
    "peak GB",
    resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6,
)
