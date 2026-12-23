"""practice scores of the forecaster on the fixed board, each stretch with the model learned before it.
usage: runstorm.py NAME FMT ASSETS CUTS(comma) END [thin] [tag]"""

import sys
from states import *
from board import board, run, PARTS

if __name__ == "__main__":
    name, fmt = sys.argv[1:3]
    assets = sys.argv[3].split(",")
    cuts = sys.argv[4].split(",") + [sys.argv[5]]
    thin = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    tag = sys.argv[7] if len(sys.argv) > 7 else ""
    out = {a: [] for a in assets}
    for c0, c1 in zip(cuts[:-1], cuts[1:]):
        m = Storm(fmt, c0, tag)
        P, S = states(assets, m.season, minute(c1), minute(c0) - 75 * 1440)
        for a in assets:
            px = P[a]
            full = board(px, fmt)
            g = full[(full >= minute(c0)) & (full < minute(c1))][::thin]
            bv = {b: bvol_state(b, px.t0, px.n) for b in ("BTC", "ETH")}
            out[a].append((g, run(name, a, fmt, m.fn(m.prepare(a, g, S, bv, px)), px, g, out=False)))
    for a in assets:
        g = np.concatenate([x[0] for x in out[a]])
        s = np.concatenate([x[1] for x in out[a]])
        np.savez(f"{DATA}/scores/{name}_{a}_{fmt}.npz", g=g, S=s)
        print("ALL", name, a, fmt, len(g), s[:, 0].mean(), flush=True)
