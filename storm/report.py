"""Gain over the strongest rival with honest uncertainty: whole days (24h: 3-day blocks) are redrawn, never single forecasts."""

import json, sys, os
import numpy as np
from base import *
from terms import RIVALS


def groups(assets):
    g = [("", [a for a in assets if a in CRYPTO]), ("_eq", [a for a in assets if a not in CRYPTO])]
    return [x for x in g if x[1]]


def compare(g, sc, block=None, n=4000, model="storm"):
    """sc: name -> [prompts, 1 + parts] scores. Percent gain of the model over each rival, 90% range by day blocks; strongest = lowest mean over the whole stretch"""
    day = np.asarray(g) // 1440
    u, ix = np.unique(day, return_inverse=True)
    D = len(u)
    names = [k for k in sc if k != model]
    rng = np.random.default_rng(0)
    bl = block or (3 if D > 9 else 1)
    A = np.stack([np.bincount(ix, sc[k][:, 0], D) for k in [model] + names], 1)
    i = (rng.integers(0, D, (n, D // bl + 1, 1)) + np.arange(bl)).reshape(n, -1)[:, :D] % D
    T = A[i].sum(1)
    o = {}
    for j, k in enumerate(names):
        q = 100 * (1 - T[:, 0] / T[:, j + 1])
        o[k] = [round(float(100 * (1 - A[:, 0].sum() / A[:, j + 1].sum())), 2), *[round(float(x), 2) for x in np.percentile(q, [5, 95])]]
    best = min(names, key=lambda k: sc[k][:, 0].mean())
    return dict(days=D, prompts=len(g), mean=round(float(sc[model][:, 0].mean()), 1), strongest=best, gain=o[best], against=o)


def load(name, a, fmt):
    d = np.load(f"{DATA}/scores/{name}_{a}_{fmt}.npz")
    return d["g"], d["S"]


def paired(a, fmt, model="storm", rivals=RIVALS):
    """scores of the model and of every rival on the model's start times; stops if a rival or one of its start times is missing"""
    g, S = load(model, a, fmt)
    sc = {model: S}
    for k in rivals:
        h, Q = load(k, a, fmt)
        c, i, _ = np.intersect1d(h, g, return_indices=True)
        if len(c) != len(g):
            raise SystemExit(f"{k} {a} {fmt}: {len(g) - len(c)} start times missing")
        sc[k] = Q[i]
    return g, sc


def average(cells, model="storm", n=4000, bl=3):
    """gain over each cell's strongest rival, averaged with equal weight over cells; blocks of days are redrawn for all cells together"""
    days = np.unique(np.concatenate([g // 1440 for g, _ in cells]))
    D = len(days)
    T = []
    for g, sc in cells:
        ix = np.searchsorted(days, g // 1440)
        best = min((k for k in sc if k != model), key=lambda k: sc[k][:, 0].mean())
        T.append([np.bincount(ix, sc[k][:, 0], D) for k in (model, best)])
    T = np.array(T)  # cells x (model, rival) x days
    rng = np.random.default_rng(0)
    i = (rng.integers(0, D, (n, D // bl + 1, 1)) + np.arange(bl)).reshape(n, -1)[:, :D] % D
    gain = lambda x: 100 * (1 - x[:, 0] / x[:, 1]).mean(0)
    q = gain(np.stack([T[:, :, j].sum(2) for j in i], 2))
    return [round(float(gain(T.sum(2)[:, :, None])[0]), 3), *[round(float(x), 3) for x in np.percentile(q, [5, 95])]]


def table(assets, model="storm", rivals=RIVALS, fmts=("1h", "24h"), periods=()):
    """every asset and horizon over the whole stretch and each period (pairs of dates), then the average over Bitcoin and Ethereum"""
    R = {}
    for name, a0, a1 in [("all", None, None)] + [(f"{x} to {y}", minute(x), minute(y)) for x, y in periods]:
        cells = []
        for a in assets:
            for fmt in fmts if a in CRYPTO else ("24h",):
                g, sc = paired(a, fmt, model, rivals)
                s = np.ones(len(g), bool) if a0 is None else (g >= a0) & (g < a1)
                if not s.any():
                    continue
                g, sc = g[s], {k: v[s] for k, v in sc.items()}
                R[f"{name} | {a} {fmt}"] = compare(g, sc, model=model)
                print(name, "|", a, fmt, json.dumps(R[f"{name} | {a} {fmt}"]))
                if a in ("BTC", "ETH"):
                    cells.append((g, sc))
        if cells:
            R[f"{name} | main"] = average(cells, model)
            print(name, "| average of Bitcoin and Ethereum over", len(cells), "cells", R[f"{name} | main"])
    return R


if __name__ == "__main__":
    P = [("2026-03-01", "2026-06-01"), ("2026-06-01", "2026-09-01"), ("2026-09-01", "2026-12-01")]
    r = table(sys.argv[1].split(","), fmts=(sys.argv[2].split(",") if len(sys.argv) > 2 else ("1h", "24h")), periods=P)
    with open(f"{DATA}/scores/report.json", "w") as h:
        json.dump(r, h, indent=1)
