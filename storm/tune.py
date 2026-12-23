"""Fit and score the standard rivals, each stretch with settings chosen on data before it.
usage: tune.py ASSET 1h|24h KINDS CUTS(comma) END [TRAIN_FROM]   (END equal to the last cut: fit only)"""

import os
import pickle
import sys
from board import *
import rivals

if __name__ == "__main__":
    a, fmt, kinds = sys.argv[1:4]
    cuts = sys.argv[4].split(",") + [sys.argv[5]]
    since = sys.argv[6] if len(sys.argv) > 6 else "2024-06-01"
    px = Px(a, end=minute("2026-12-01"))
    os.makedirs(f"{DATA}/fit", exist_ok=True)
    os.makedirs(f"{DATA}/scores/parts", exist_ok=True)
    g = board(px, fmt)[:: 3 if fmt == "1h" else 1]
    g = g[(g >= minute(cuts[0])) & (g < minute(cuts[-1]))]
    for k in kinds.split(","):
        if k == "sample":
            run(k, a, fmt, rivals.sample_entry(a), px, g)
            continue
        S, G = [], []
        for c0, c1 in zip(cuts[:-1], cuts[1:]):
            gg = g[(g >= minute(c0)) & (g < minute(c1))]
            f, part = f"{DATA}/fit/rival_{k}_{a}_{fmt}_{c0}.pkl", f"{DATA}/scores/parts/{k}_{a}_{fmt}_{c0}.npz"
            if os.path.exists(f) and os.path.exists(part) and np.array_equal(np.load(part)["g"], gg):
                s = np.load(part)["S"]  # finished before an interruption; delete scores/parts to start afresh
            else:
                t = time.time()
                m = rivals.Standard(k, px, fmt, minute(c0), since)
                with open(f + ".tmp", "wb") as h:
                    pickle.dump(m, h)
                os.replace(f + ".tmp", f)
                print(k, c0, round(m.best[0], 4), m.best[1], f"{m.tried} settings, {time.time() - t:.0f}s", flush=True)
                s = run(k, a, fmt, m, px, gg, out=False) if len(gg) else np.empty((0, 1))
                np.savez(part[:-4] + ".tmp.npz", g=gg, S=s)
                os.replace(part[:-4] + ".tmp.npz", part)
            if len(gg):
                S.append(s)
                G.append(gg)
        if G:
            np.savez(f"{DATA}/scores/{k}_{a}_{fmt}.npz", g=np.concatenate(G), S=np.concatenate(S))
            print("ALL", k, a, fmt, np.concatenate(S)[:, 0].mean(), flush=True)
