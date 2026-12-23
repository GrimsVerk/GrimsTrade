"""Mix of several forecasts. Weights are learned only from earlier forecasts of the same members, so they are causal too.
stack.py KIND NAME member member ...   writes out/KIND_NAME.npy"""

import sys

import numpy as np
from scipy.optimize import minimize

from core import CLOUDY, FOLDS, OUT, cost, data, tried


def weights(P, y, w, start=None):
    """non-negative weights that add to one, smallest weighted miss (absolute miss, slightly rounded at zero)"""
    k = P.shape[1]
    s = 0.01

    def f(z):
        a = np.exp(z - z.max())
        a /= a.sum()
        e = P @ a - y
        r = np.sqrt(e * e + s * s)
        g = P.T @ (w * e / r)
        return (w * r).sum(), a * (g - a @ g)

    z = np.zeros(k) if start is None else np.log(np.maximum(start, 1e-3))
    z = minimize(f, z, jac=True, method="L-BFGS-B", bounds=[(-9, 9)] * k).x
    a = np.exp(z - z.max())
    return a / a.sum()


def mix(R, P, days=2, first=5000, shrink=3000):
    """P: rows x members. Before enough history exists: plain average. shrink: weight of the plain average in rows."""
    p = np.full(len(P), np.nan, "f4")
    ok = np.isfinite(P).all(1) & R["ok"]
    a = None
    log = []
    for f in range(len(FOLDS) - 1):
        te = np.flatnonzero(R["fold"] == f)
        if len(te) == 0:
            continue
        tr = np.flatnonzero(ok & (R["t"] < FOLDS[f] - np.timedelta64(days, "D")) & (R["fold"] >= 0))
        eq = np.full(P.shape[1], 1 / P.shape[1])
        if len(tr) > first:
            w = np.zeros(len(tr))
            for s in np.unique(R["site"][tr]):  # each farm counts by its output, as in the score
                q = R["site"][tr] == s
                w[q] = np.sqrt(q.sum()) / R["y"][tr][q].sum()
            a = weights(P[tr], R["y"][tr], w / w.mean(), a)
            c = len(tr) / (len(tr) + shrink)
            a = a * c + eq * (1 - c)
        else:
            a = None
        b = eq if a is None else a
        p[te] = P[te] @ b
        log.append((f, b.round(2)))
    return p, log


if __name__ == "__main__":
    kind, name, *mem = sys.argv[1:]
    R = data(kind, shapes=False)
    P = np.stack([np.load(f"{OUT}/{kind}_{m}.npy") for m in mem], 1)
    p, log = mix(R, P)
    np.save(f"{OUT}/{kind}_{name}.npy", p)
    c = cost(R, p)
    s = float(np.mean(list(c.values())))
    cl = float(np.mean([v for k, v in c.items() if k in CLOUDY]))
    tried(name, kind, s, "mix of " + " ".join(mem))
    print(kind, name, "cost", round(s, 4), "cloudy", round(cl, 4))
    print("last weights", dict(zip(mem, log[-1][1].tolist(), strict=True)))
