"""Fixed boards of start times, and the contest's own score of a model on them.
Results go to storm-data/scores/MODEL_ASSET_FMT.npz"""

import os, time
import numpy as np
from base import *
import official
from feats import prompts

EVERY = {"1h": 60, "24h": 240}
PARTS = {"1h": ["1min", "2min", "5min", "15min", "30min", "60min_abs", "Gaps", "Vol"], "24h": ["5min", "30min", "3hour", "24hour_abs"]}


def board(px, fmt, a="2026-03-01", b="2026-12-01", every=None):
    return prompts(px, fmt, minute(a), minute(b), every or EVERY[fmt], 77)


def real(px, fmt, g):
    F = FMT[fmt]
    i = g - px.t0
    return px.c[i : i + F["steps"] * F["inc"] + 1 : F["inc"]]


def run(name, asset, fmt, fn, px=None, g=None, tag="", out=True):
    """fn(px, fmt, start minute) -> 1000 price paths; scored by the unchanged contest code"""
    px = px or Px(asset)
    g = board(px, fmt) if g is None else g
    S = np.empty((len(g), 1 + len(PARTS[fmt])))
    t = time.time()
    comp = "eq" if (fmt == "24h" and asset not in CRYPTO) else fmt
    for i, x in enumerate(g):
        tot, d = official.score(fn(px, fmt, int(x)), real(px, fmt, x), comp)
        S[i] = [tot] + [d.get(k, 0.0) for k in PARTS[fmt]]
    os.makedirs(f"{DATA}/scores", exist_ok=True)
    if out:
        np.savez(f"{DATA}/scores/{name}_{asset}_{fmt}{tag}.npz", g=g, S=S)
    print(name, asset, fmt, len(g), "mean", round(S[:, 0].mean(), 3), f"{time.time() - t:.0f}s", flush=True)
    return S
