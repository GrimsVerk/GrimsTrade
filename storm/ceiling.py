"""How much could any forecaster gain? Give the fitted model the truth it cannot know: each window's realised wildness, as one number for the whole
window ('level'), or one per stretch ('each stretch'; also fits luck, so it overstates). Uses the closed-form score. usage: ceiling.py FMT CUT [tag]"""

import json
import sys
import numpy as np
from fit import *

if __name__ == "__main__":
    fmt, cut = sys.argv[1:3]
    tag = sys.argv[3] if len(sys.argv) > 3 else ""
    d = np.load(f"{W}/pred_{fmt}_{cut}{tag}.npz")
    with open(f"{W}/model_{fmt}_{cut}{tag}.pkl", "rb") as h:
        M = pickle.load(h)
    _, (A, Z, U, g, b, R, aid) = load(fmt, cut, M["assets"])
    te = g >= minute(cut)
    Z, U, nb = Z[te], U[te], b.max() + 1
    assert len(Z) == len(d["l"])
    C = (shape.G, shape.DG, shape.YG)
    grid = np.linspace(-1.2, 1.2, 49)
    L = np.stack([shape.loss_grad(d["l"] + x, d["tau"], Z, U, np.ones(len(Z)), *C)[0] for x in grid], 1)
    key = d["a"].astype(np.int64) * 10**9 + d["g"]
    u, ix = np.unique(key, return_inverse=True)
    T = np.stack([np.bincount(ix, L[:, k], len(u)) for k in range(len(grid))], 1)
    base = T[:, 24]
    out = {}
    for i, a in enumerate(M["assets"]):
        s = u // 10**9 == i
        r = d["a"] == i
        out[a] = dict(
            level=round(100 * (1 - T[s].min(1).sum() / base[s].sum()), 2),
            each_stretch=round(100 * (1 - L[r].min(1).sum() / L[r, 24].sum()), 2),
            spread_of_level_error=round(float(grid[T[s].argmin(1)].std()), 3),
        )
    print("CEILING", fmt, cut, json.dumps(out))
