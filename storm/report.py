"""Gain over the strongest rival with honest uncertainty: whole days (24h: 3-day blocks) are redrawn, never single forecasts."""

import json, sys, os
import numpy as np
from base import *

STD = ("sample", "fixed", "ewma", "har", "har2")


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


def table(assets, model="storm", rivals=STD, fmts=("1h", "24h")):
    R = {}
    for a in assets:
        for fmt in fmts:
            try:
                g, S = load(model, a, fmt)
            except FileNotFoundError:
                continue
            sc = {model: S}
            for k in rivals:
                try:
                    h, Q = load(k, a, fmt)
                except FileNotFoundError:
                    continue
                c, i, j = np.intersect1d(h, g, return_indices=True)
                if len(c) == len(g):
                    sc[k] = Q[i]
            if len(sc) > 1:
                R[f"{a} {fmt}"] = compare(g, sc, model=model)
                print(a, fmt, json.dumps(R[f"{a} {fmt}"]))
    return R


if __name__ == "__main__":
    table(sys.argv[2].split(","), sys.argv[1], fmts=(sys.argv[3].split(",") if len(sys.argv) > 3 else ("1h", "24h")))
