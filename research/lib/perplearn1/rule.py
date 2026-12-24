# ruff: noqa
"""How forecasts become positions: risk-scaled, optionally without market exposure, and moved slowly toward the target."""

import sys

sys.path.insert(0, "code")
from gb import *
from numba import njit


def z(D, p):
    return np.where(D.ok, p / (p.std(1, keepdims=True) + 1e-9), 0).astype("f4")


def hedge(
    D, a
):  # least change in risk units that leaves no net dollars and no net market exposure over the list
    h = np.where(D.ok, 1 / np.maximum(D.slot(D.vol), 0.002) ** 2, 0)
    b = np.where(D.ok, np.clip(D.slot(D.beta), 0, 3), 0)
    A, B, C = h.sum(1), (h * b).sum(1), (h * b * b).sum(1)
    y, x = a.sum(1), (a * b).sum(1)
    d = np.maximum(A * C - B * B, 1e-9)
    return a - h * (((C * y - B * x) / d)[:, None] + ((A * x - B * y) / d)[:, None] * b)


@njit
def _ema(S, A, eta, N):
    G, K = S.shape
    W = np.zeros((G, N), np.float32)
    w = np.zeros(N, np.float32)
    t = np.zeros(N, np.float32)
    for g in range(G):
        t[:] = 0
        seen = np.zeros(N, np.bool_)
        for k in range(K):
            if S[g, k] >= 0:
                t[S[g, k]] = A[g, k]
                seen[S[g, k]] = True
        for i in range(N):
            w[i] = w[i] + eta * (t[i] - w[i]) if seen[i] else 0.0
            W[g, i] = w[i]
    return W


def book(D, F, eta, hedged=True, cap=0.05):
    a = np.where(D.ok, F / np.maximum(D.slot(D.vol), 0.002), 0)
    a = hedge(D, a) if hedged else a
    a = a / np.maximum(np.abs(a).sum(1, keepdims=True), 1e-12)
    W = sides(_ema(D.S, a.astype("f4"), eta, D.N))
    return sides(np.clip(W, -cap, cap)) if cap else W


def line(D, W, **k):
    r = score(D, W, "train")
    return dict(
        **k,
        cv=r["net"],
        gross=r["gross"],
        turn=r["turn"],
        yr=r["yr"],
        vol=r["vol"],
        dd=r["dd"],
        a=score(D, W, "fit21-22")["net"],
        b=score(D, W, "val23-24")["net"],
    )
