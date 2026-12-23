"""What is known at the last bar before a forecast: many estimates of the current wildness, all with the usual time-of-day and news shape taken out."""

import numpy as np, pandas as pd
from base import *

HL = [2, 5, 15, 45, 120, 360, 1080, 3240, 10080, 43200]
HLs = [2, 5, 15, 45, 120, 360]
BUCK = {
    "1h": [(0, 2), (2, 5), (5, 10), (10, 20), (20, 40), (40, 60)],
    "24h": [(0, 3), (3, 6), (6, 12), (12, 24), (24, 48), (48, 96), (96, 144), (144, 216), (216, 288)],
}
ND = 12  # steps per bucket used in the fit


class State:
    """trailing filters of one asset on its whole minute grid, given a season learned earlier"""

    def __init__(self, px, sea, sec=None, i0=0):
        self.px, self.sea = px, sea
        sl = slice(i0, px.n)
        self.i0 = i0
        m = px.m[sl]
        s = sea.scale(m)
        self.s = s
        r = px.r[sl]
        r = np.where(np.isfinite(r), r, np.nan)
        lg = lambda x: np.log(np.maximum(x, 1e-7)).astype("f4")
        F = {}
        a = np.abs(r) / s
        cap = sea.cap
        a = np.minimum(a, cap)
        pk = np.minimum(px.pk[sl] / s**2, cap**2)
        for h in HL:
            F[f"a{h}"] = lg(ewma(a, h) * np.sqrt(np.pi / 2))
            F[f"q{h}"] = lg(np.sqrt(ewma(a * a, h)))
            F[f"p{h}"] = lg(np.sqrt(ewma(pk, h)))
        F["z60"] = ewma((r == 0).astype(float), 60).astype("f4")
        F["z3d"] = ewma((r == 0).astype(float), 4320).astype("f4")
        n = px.cnt[sl] / s
        q = px.qv[sl] / s
        for h in (5, 30, 360, 10080):
            F[f"n{h}"] = np.log(ewma(n, h) + 1).astype("f4")
            F[f"v{h}"] = np.log(ewma(q, h) + 1).astype("f4")
        im = np.where(px.v[sl] > 0, 2 * px.tbv[sl] / np.where(px.v[sl] > 0, px.v[sl], 1) - 1, 0.0)
        F["im15"] = ewma(im, 15).astype("f4")
        r0 = np.where(np.isfinite(r), r, 0.0)
        c = np.cumsum(r0)
        q2 = np.cumsum(r0**2)
        for k in (15, 60, 360, 1440, 10080):
            d = np.r_[np.zeros(k), c[k:] - c[:-k]]
            e = np.sqrt(np.maximum(np.r_[np.zeros(k), q2[k:] - q2[:-k]], 1e-16))
            F[f"m{k}"] = np.clip(d / e, -5, 5).astype("f4")
        # do moves tend to continue or reverse (variance ratios)
        for k, h in ((5, 1440), (30, 4320)):
            d = np.r_[np.full(k, np.nan), c[k:] - c[:-k]] / s
            F[f"vr{k}"] = (
                lg(ewma(np.minimum(np.abs(d), cap * k), h) * np.sqrt(np.pi / 2)) - F[f"a{h if h in HL else 1080 if h == 1440 else 3240}"] - 0.5 * np.log(k)
            ).astype("f4")
        if sec is not None:
            x = sec[sl].astype(float)
            s2 = s**2
            for h in HLs:
                F[f"e{h}"] = lg(np.sqrt(ewma(np.minimum(x[:, 1] / s2, cap**2), h)))
                F[f"f{h}"] = lg(np.sqrt(ewma(np.minimum(x[:, 2] / s2, cap**2), h)))
                F[f"b{h}"] = lg(np.sqrt(ewma(np.minimum(x[:, 4] / s2, cap**2), h)))
            for h in (5, 45, 360):
                F[f"o{h}"] = lg(np.sqrt(ewma(np.minimum(x[:, 0] / s2, cap**2), h)))
            F["j15"] = lg(ewma(x[:, 5] / s, 15)) - F["e15"]
            F["act15"] = ewma(x[:, 6], 15).astype("f4")
            F["tox15"] = ewma(np.abs(x[:, 7]), 15).astype("f4")
            F["bst15"] = ewma(x[:, 8], 15).astype("f4")
        self.F = F
        self.cs = np.cumsum(s)
        self.cs2 = np.cumsum(s * s)
        self.bad = np.cumsum(~np.isfinite(px.c[sl]))
        self.logc = np.log(px.c[sl])

    def at(self, m, keys=None):
        i = m - self.px.t0 - self.i0
        return {k: self.F[k][i] for k in (keys or self.F)}


def bvol_state(asset, t0, n):
    d = np.load(f"{DATA}/px/BVOL_{asset}.npz")
    x = np.full(n, np.nan)
    a = int(d["t0"]) - t0
    X = d["X"]
    i0, i1 = max(a, 0), min(a + len(X), n)
    if i1 > i0:  # the index starts in June 2024
        x[i0:i1] = X[i0 - a : i1 - a]
    x = pd.Series(x).ffill(limit=30).to_numpy()
    l = np.log(x)
    lag = lambda k: np.r_[np.full(k, np.nan), l[:-k]]
    return {"bv": l, "bv60": l - lag(60), "bv1d": l - lag(1440), "bv7d": l - lag(10080)}


def prompts(px, fmt, a, b, every, seed):
    """start minutes on a jittered grid, only where every price of the path and of the last day is present"""
    f = FMT[fmt]
    rng = np.random.default_rng(seed)
    g = np.arange(a, b - f["steps"] * f["inc"] - 1, every)
    g = g + rng.integers(0, every, len(g))
    i = g - px.t0
    H = f["steps"] * f["inc"]
    g = g[(i > 1500) & (i + H < px.n) & (g + H < b)]  # the jitter must not carry a path past b
    i = g - px.t0
    bad = np.r_[0, np.cumsum(~np.isfinite(px.c))]
    return g[(bad[i + H + 1] - bad[i - 1441]) == 0]


def table(asset, st, fmt, g, cross=None, bv=None):
    """X (prompt features, dict), and per bucket: usual scale of the bucket's steps, and |step move| / usual scale"""
    f = FMT[fmt]
    px = st.px
    e = g - f["lag"]
    X = st.at(e)
    R = X["a360"].copy()
    X["R"] = R
    i = g - px.t0 - st.i0
    inc, S = f["inc"], f["steps"]
    k = i[:, None] + inc * np.arange(S + 1)[None]
    L = st.logc[k]
    y = np.diff(L, axis=1)  # step moves
    V = np.sqrt(np.diff(st.cs2[k], axis=1))  # usual scale of each step
    now = np.sqrt((st.cs2[e - px.t0 - st.i0] - st.cs2[e - px.t0 - st.i0 - 60]) / 60)
    return X, y, V, now


def design(asset, X, V, now, fmt, g, st, cross, bv):
    """long table: one row per prompt and bucket"""
    f = FMT[fmt]
    R = X["R"]
    n = len(g)
    C = {}
    for h in HL:
        C[f"a{h}"] = X[f"a{h}"] - R
        C[f"q{h}"] = X[f"q{h}"] - X[f"a{h}"]
        C[f"p{h}"] = X[f"p{h}"] - X[f"a{h}"]
    have = "e5" in X
    for h in HLs:
        for c in "efb":
            C[f"{c}{h}"] = X[f"{c}{h}"] - X[f"a{h}"] if have else np.full(n, np.nan, "f4")
    for h in (5, 45, 360):
        C[f"o{h}"] = X[f"o{h}"] - X[f"a{h}"] if have else np.full(n, np.nan, "f4")
    for c in ("j15", "act15", "tox15", "bst15"):
        C[c] = X[c] if have else np.full(n, np.nan, "f4")
    for c in ("z60", "z3d", "im15", "m15", "m60", "m360", "m1440", "m10080", "vr5", "vr30"):
        C[c] = X[c]
    for h in (5, 30, 360):
        C[f"n{h}"] = X[f"n{h}"] - X["n10080"]
        C[f"v{h}"] = X[f"v{h}"] - X["v10080"]
    C["lvl"] = R
    e = g - f["lag"]
    for nm, cs in (cross or {}).items():
        Z = cs.at(e, ["a5", "a15", "a45", "a120", "a360", "a1080", "a3240", "a10080", "a43200"] + (["e5", "e15", "e45"] if "e5" in cs.F else []))
        for h in (5, 15, 45, 120, 360, 1080, 3240):
            C[f"{nm}_a{h}"] = (Z[f"a{h}"] - Z["a43200"]) - (X[f"a{h}"] - X["a43200"])
        C[f"{nm}_rel"] = Z["a45"] - Z["a1080"]
    if bv is not None:
        for nm, b in bv.items():
            i = e - st.px.t0
            C[f"{nm}_iv"] = (b["bv"][i] - R).astype("f4")
            for c in ("bv60", "bv1d", "bv7d"):
                C[f"{nm}_{c}"] = b[c][i].astype("f4")
    out = []
    B = BUCK[fmt]
    for j, (lo, hi) in enumerate(B):
        D = dict(C)
        mid = g + f["inc"] * (lo + hi) // 2
        ny = cal.ny_minutes(mid)
        D["b"] = np.full(n, j, "f4")
        D["hr"] = (ny % 1440 / 60).astype("f4")
        D["dw"] = ((ny // 1440 + 3) % 7).astype("f4")
        D["sN"] = st.sea.ses(e).astype("f4")
        D["sT"] = st.sea.ses(mid).astype("f4")
        D["sh"] = np.log(V[:, lo:hi].mean(1) / np.sqrt(f["inc"]) / now).astype("f4")
        D["shl"] = np.log(V[:, lo:hi].mean(1) / np.sqrt(f["inc"])).astype("f4")
        out.append(D)
    K = list(out[0])
    A = np.empty((len(B) * n, len(K)), "f4")
    for j, D in enumerate(out):
        for c, kk in enumerate(K):
            A[j * n : (j + 1) * n, c] = D[kk]
    return K, A
