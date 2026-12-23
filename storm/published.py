"""Rough gap to the toolkit project's published averages (synth-bench verdicts), same dates and spacing of start times. Not a rank and not a paired test:
their start times and price feed differ slightly from ours, so the contest's sample entry, published for some dates, shows how far apart the two set-ups are.
usage: published.py VERDICTS.json MODEL_CUT START END ASSETS"""

import json
import sys
from states import *
from board import run
import rivals

if __name__ == "__main__":
    pub = json.load(open(sys.argv[1]))
    cut, a0, a1 = sys.argv[2:5]
    assets = sys.argv[5].split(",")
    for fmt, comp, every in (("24h", "crypto-24h", 60), ("1h", "crypto-1h", 20)):
        m = Storm(fmt, cut)
        P, S = states(assets, m.season, minute(a1) + 1440, minute(a0) - 75 * 1440)
        for a in assets:
            px = P[a]
            w = [x for x in pub if (x["start"], x["end"], x["comp"], x["asset"]) == (a0, a1, comp, a) and x["crps"]]
            full = fmt == "1h" or max((x["n"] for x in w), default=0) * every >= minute(a1) - minute(a0)
            end = minute(a1) - (0 if full else FMT[fmt]["length"] // 60)  # some published runs leave out the last day's start times, some do not
            g = np.arange(minute(a0) + 1, end, every)
            i = g - px.t0
            H = FMT[fmt]["steps"] * FMT[fmt]["inc"]
            bad = np.r_[0, np.cumsum(~np.isfinite(px.c))]
            g = g[(bad[i + H + 1] - bad[i - 5]) == 0]
            bv = {b: bvol_state(b, px.t0, px.n) for b in ("BTC", "ETH")}
            r = {"storm": run("storm", a, fmt, m.fn(m.prepare(a, g, S, bv, px)), px, g, out=False)[:, 0].mean()}
            r["sample"] = run("sample", a, fmt, rivals.sample_entry(a), px, g, out=False)[:, 0].mean()
            base = [x["crps"] for x in w if "baseline" in x["run"]]
            best = min((x for x in w if "baseline" not in x["run"]), key=lambda x: x["crps"], default=None)
            out = dict(window=[a0, a1], asset=a, fmt=fmt, ours=len(g), theirs=best and best["n"], **{k: round(float(v), 1) for k, v in r.items()})
            out.update(published_best=best and round(best["crps"], 1), run=best and best["run"], published_sample=[round(x, 1) for x in base])
            if best:
                out["rough_gap_pct"] = round(100 * (1 - r["storm"] / best["crps"]), 2)
            if base:
                out["setup_difference_pct"] = round(100 * (r["sample"] / float(np.mean(base)) - 1), 2)
            print("PUB", json.dumps(out), flush=True)
