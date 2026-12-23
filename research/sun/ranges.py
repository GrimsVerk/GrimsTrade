"""Honest ranges around the final forecast. The net says where the range is wide; how wide is learned from how far off earlier
forecasts were.  ranges.py KIND CENTRE NET   writes out/KIND_CENTRE_q.npy (19 levels, 5% to 95%)"""

import sys

import numpy as np

from core import FOLDS, OUT, data

TAU = np.arange(0.05, 0.96, 0.05)


def spread(Q):
    return np.maximum(Q[:, 16] - Q[:, 2], 0.01)  # 15% to 85% level of the net


def bucket(R, p):  # clear, mixed or dull according to the forecast itself
    return np.digitize(p / (np.maximum(R["pc"], 0.02) * R["G"]), [0.35, 0.8])


def fit(R, p, Q, days=2, least=1500):
    w = spread(Q)
    e = (R["y"] - p) / w
    b = bucket(R, p)
    ok = np.isfinite(e) & R["ok"]
    o = np.full((len(p), 19), np.nan, "f4")
    for f in range(len(FOLDS) - 1):
        te = R["fold"] == f
        tr = ok & (R["t"] < FOLDS[f] - np.timedelta64(days, "D")) & (R["fold"] >= 0)
        for k in range(3):
            a, c = tr & (b == k), te & (b == k)
            if c.any():
                z = np.quantile(e[a], TAU) if a.sum() >= least else None
                o[c] = p[c, None] + w[c, None] * z if z is not None else Q[c]
    return np.clip(o, 0, 1.2)


def pinball(y, Q, lv=TAU):
    e = y[:, None] - Q
    return np.maximum(lv * e, (lv - 1) * e).mean(1) * 2


def report(R, Q, m):
    y = R["y"][m]
    q = Q[m]
    return dict(
        inside_80=float(((y >= q[:, 1]) & (y <= q[:, 17])).mean()),
        inside_50=float(((y >= q[:, 4]) & (y <= q[:, 14])).mean()),
        below_10=float((y < q[:, 1]).mean()),
        above_90=float((y > q[:, 17]).mean()),
        loss=float(pinball(y, q).sum() / y.sum()),
    )


if __name__ == "__main__":
    kind, c, n = sys.argv[1:4]
    R = data(kind, shapes=False)
    p = np.load(f"{OUT}/{kind}_{c}.npy")
    Q = np.load(f"{OUT}/{kind}_{n}_q.npy").astype("f4")
    o = fit(R, p, Q)
    np.save(f"{OUT}/{kind}_{c}_q.npy", o.astype("f2"))
    m = R["ok"] & np.isfinite(o).all(1) & np.isfinite(Q).all(1) & (R["fold"] >= 2)
    print("net alone", report(R, Q, m))
    print("corrected", report(R, o, m))
