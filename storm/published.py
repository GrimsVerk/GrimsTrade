"""Rough gap to the toolkit project's published averages (synth-bench verdicts), same dates and spacing of start times. Not a rank and not a paired test:
their start times and price feed differ slightly from ours, so the contest's sample entry, published for some dates, shows how far apart the two set-ups are.
usage: published.py VERDICTS.json MODEL_CUT START END ASSETS"""

import json
import pickle
import sys
from calib import *
from board import run
import rivals

if __name__ == "__main__":
    pub = json.load(open(sys.argv[1]))
    cut, a0, a1 = sys.argv[2:5]
    assets = sys.argv[5].split(",")
    for fmt, comp, every in (("24h", "crypto-24h", 60), ("1h", "crypto-1h", 10)):
        m = Storm(fmt, cut)
        P, S = states(assets, m.season, minute(a1) + 1440, minute(a0) - 75 * 1440)
        for a in assets:
            px = P[a]
            end = minute(a1) - FMT[fmt]["length"] // 60 if fmt == "24h" else minute(a1)
            g = np.arange(minute(a0) + 1, end, every)
            i = g - px.t0
            H = FMT[fmt]["steps"] * FMT[fmt]["inc"]
            bad = np.r_[0, np.cumsum(~np.isfinite(px.c))]
            g = g[(bad[i + H + 1] - bad[i - 5]) == 0]
            bv = {b: bvol_state(b, px.t0, px.n) for b in ("BTC", "ETH")}
            with open(f"{W}/rival_har2_{a}_{fmt}_{cut}.pkl", "rb") as h:
                q = pickle.load(h).attach(px)
            r = {"storm": run("storm", a, fmt, m.fn(m.prepare(a, g, S, bv, px)), px, g, out=False)[:, 0].mean()}
            r["har2"] = run("har2", a, fmt, q, px, g, out=False)[:, 0].mean()
            r["sample"] = run("sample", a, fmt, rivals.sample_entry(a), px, g, out=False)[:, 0].mean()
            w = [x for x in pub if (x["start"], x["end"], x["comp"], x["asset"]) == (a0, a1, comp, a) and x["crps"]]
            base = [x["crps"] for x in w if "baseline" in x["run"]]
            best = min((x for x in w if "baseline" not in x["run"]), key=lambda x: x["crps"], default=None)
            out = dict(window=[a0, a1], asset=a, fmt=fmt, ours=len(g), theirs=best and best["n"], **{k: round(float(v), 1) for k, v in r.items()})
            out.update(published_best=best and round(best["crps"], 1), run=best and best["run"], published_sample=[round(x, 1) for x in base])
            if best:
                out["rough_gap_pct"] = round(100 * (1 - r["storm"] / best["crps"]), 2)
            if base:
                out["setup_difference_pct"] = round(100 * (r["sample"] / float(np.mean(base)) - 1), 2)
            print("PUB", json.dumps(out), flush=True)
