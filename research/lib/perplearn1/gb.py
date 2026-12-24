# ruff: noqa
"""Goal 3: boosted trees predict profit per unit of risk (price result plus funding, next h hours), traded by a slow rule."""

import sys

sys.path.insert(0, "code")
from ev import *
import lightgbm as lgb


def fwd(D, h):  # h in 6-hour steps; compounded price result minus funding, from the fill on
    r = np.log1p(np.clip(D.r, -0.95, 3))
    c = np.cumsum(r, 0, dtype="f8")
    f = np.cumsum(D.f, 0, dtype="f8")
    y = np.full_like(D.r, np.nan)
    y[0] = np.nan
    y[1 : D.G - h + 1] = np.expm1(c[h:] - c[:-h]) - (f[h:] - f[:-h])
    return y  # y[g] covers steps g..g+h-1


def ema(D, A, eta):
    W = np.zeros((D.G, D.N), "f4")
    w = np.zeros(D.N, "f4")
    for g in range(D.G):
        i = D.S[g][D.ok[g]]
        o = w[i].copy()
        w[:] = 0
        w[i] = o + eta * (A[g][D.ok[g]] - o)
        W[g] = w
    return sides(W)


def fold(D):
    return np.asarray(D.dt.year * 2 + (D.dt.month > 6))


class GB:
    def __init__(s, D, feats, h=4, clip=5.0, every=2, seeds=2, **kw):
        s.D, s.h, s.seeds, s.every = D, h, seeds, every
        s.feats = feats
        s.X = np.nan_to_num(np.stack([D.feat(k) for k in feats], 2))
        y = D.slot(fwd(D, h))
        v = np.maximum(D.slot(D.vol), 0.002) * (6 * h) ** 0.5
        b = np.clip(D.slot(D.beta), 0, 3)
        ok = D.ok & np.isfinite(y)
        s.good = ok
        y = np.where(ok, y, 0)
        n = np.maximum(ok.sum(1, keepdims=True), 1)
        m = y.sum(1, keepdims=True) / n
        s.y = np.where(ok, np.clip((y - m) / v, -clip, clip), 0).astype("f4")
        s.iv = 1 / np.maximum(D.slot(D.vol), 0.002)
        s.par = (
            dict(
                objective="l2",
                learning_rate=0.03,
                num_leaves=12,
                min_data_in_leaf=4000,
                feature_fraction=0.4,
                bagging_fraction=0.4,
                bagging_freq=1,
                lambda_l2=50,
                num_threads=1,
                verbose=-1,
                trees=250,
            )
            | kw
        )

    def train(s, mask):  # mask over grid rows
        g = np.flatnonzero(mask)[:: s.every]
        k = s.good[g]
        X = s.X[g][k]
        Y = s.y[g][k]
        p = dict(s.par)
        n = p.pop("trees")
        ds = lgb.Dataset(X, Y, free_raw_data=False)
        return [lgb.train(p | dict(seed=i), ds, n) for i in range(s.seeds)]

    def predict(s, ms, a, e):
        A = np.zeros((s.D.G, s.D.K), "f4")
        k = s.D.ok[a:e]
        A[a:e][k] = sum(m.predict(s.X[a:e][k], num_threads=1) for m in ms) / len(ms)
        n = np.maximum(s.D.ok.sum(1, keepdims=True), 1)
        return np.where(s.D.ok, A - A.sum(1, keepdims=True) / n, 0)

    def cv(s):
        f = fold(s.D)
        a, e = s.D.at("2020-09-01"), s.D.at("2025-01-01")
        P = np.zeros((s.D.G, s.D.K), "f4")
        s.models = {}
        for h in sorted(set(f[a:e])):
            te = np.flatnonzero((f == h) & (np.arange(len(f)) >= a) & (np.arange(len(f)) < e))
            m = np.zeros(s.D.G, bool)
            m[a : e - s.h - 1] = True
            m[max(te[0] - 28 - s.h, 0) : te[-1] + 1 + 28] = False
            ms = s.train(m)
            P[te[0] : te[-1] + 1] = s.predict(ms, te[0], te[-1] + 1)[te[0] : te[-1] + 1]
        return P

    def final(s):
        a, e = s.D.at("2020-09-01"), s.D.at("2025-01-01")
        m = np.zeros(s.D.G, bool)
        m[a : e - s.h - 1] = True
        s.ms = s.train(m)
        return s.predict(s.ms, e - 120, s.D.G)
