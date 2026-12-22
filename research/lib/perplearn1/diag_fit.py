# ruff: noqa
"""Refit the trial's two learned models (same rows, targets, settings) and store their predictions for 2025 on."""

import json, numpy as np, pandas as pd, lightgbm as lgb

O = "out/diag/"
L = lambda k: np.load(O + k + ".npy", mmap_mode="r")
t = np.load("panel/t.npy")
at = lambda s: int(np.searchsorted(t, pd.Timestamp(s, tz="UTC").timestamp()))
N_ = ["REV1h", "REV24h", "MOM7d", "MOM30d", "CARRY", "VOLSHOCK", "TAKER", "LOWVOL", "LIQ"]
F = [L("rk_" + k) for k in N_]
U = L("U")
R = L("R")
vol = L("vol")
T, N = U.shape
st, ho = at("2020-09-01"), at("2025-01-01")
cs = np.cumsum(np.log1p(np.clip(R, -0.95, 3)), 0, dtype="f8")
h = 24


def y(k):
    return ((cs[k + h + 1] - cs[k + 1]) / (vol[k] * h**0.5)).astype("f4")


X, Y = [], []
for k in range(st, ho - h - 2, 7):
    m = U[k]
    if m.sum() < 30:
        continue
    z = y(k)[m]
    X.append(np.stack([f[k, m] for f in F], 1))
    Y.append((np.argsort(np.argsort(z)) / m.sum() - 0.5).astype("f4"))
X = np.concatenate(X)
Y = np.concatenate(Y)
b = np.linalg.solve(X.T @ X + 100 * np.eye(9), X.T @ Y)
m = lgb.train(
    dict(
        objective="l2",
        learning_rate=0.03,
        num_leaves=15,
        min_data_in_leaf=3000,
        feature_fraction=0.7,
        bagging_fraction=0.5,
        bagging_freq=1,
        lambda_l2=10,
        num_threads=1,
        verbose=-1,
        seed=1,
    ),
    lgb.Dataset(X, Y),
    200,
)
print(len(Y), dict(zip(N_, b.round(3).tolist())))
print(
    "gain",
    dict(
        zip(
            N_,
            (m.feature_importance("gain") / m.feature_importance("gain").sum()).round(3).tolist(),
        )
    ),
)
s0 = ho - 200
for nm in ("ridge", "lgb"):
    p = np.zeros((T - s0, N), "f4")
    i, j = np.nonzero(U[s0:])
    for a in range(0, len(i), 500000):
        ii, jj = i[a : a + 500000], j[a : a + 500000]
        Z = np.stack([f[ii + s0, jj] for f in F], 1)
        p[ii, jj] = Z @ b if nm == "ridge" else m.predict(Z, num_threads=1)
    u = U[s0:]
    p = np.where(u, p - p.sum(1, keepdims=True) / np.maximum(u.sum(1, keepdims=True), 1), 0).astype(
        "f4"
    )
    np.save(f"{O}pred_{nm}.npy", p)
