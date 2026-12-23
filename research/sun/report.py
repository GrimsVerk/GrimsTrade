"""Gain of one forecast over another: all periods from the third on, per period, and under both outage rules.
report.py KIND OURS RIVAL [first period, default 2]      Counted as a look in out/tries.jsonl."""

import sys

import numpy as np

from core import FOLDS, compare, data, load, tried


def line(n, g):
    return f"{n:<28}{g['cost_b']:>8.2%}{g['cost_a']:>8.2%}{g['gain']:>8.1%}  ({g['lo']:.1%} to {g['hi']:.1%})  {len(g['sites'])} farms, {g['weeks']} weeks, {g['rows']} quarters"


def table(R, a, b, first=2):
    ok = R["ok"] & np.isfinite(a) & np.isfinite(b)
    late = ok & (R["fold"] >= first)
    G = compare(R, a, b, late)
    o = [f"{'':<28}{'rival':>8}{'ours':>8}{'gain':>8}", line("DECISION PERIODS", G)]
    for f in np.unique(R["fold"][ok & (R["fold"] >= 0)]):
        m = ok & (R["fold"] == f)
        o.append(line(f"from {FOLDS[f]}", compare(R, a, b, m, n=500)))
    o.append(line("without kept zero hours", compare(R, a, b, late & (R["flag"] == 0))))
    S = {  # every zero hour in high sun counts as zero output, broken farm or not
        **R,
        "y": np.where((R["flag"] == 2) & np.isfinite(R["live"]), 0, R["y"]),
    }
    S["ok"] = np.isfinite(S["y"])
    m = np.isfinite(a) & np.isfinite(b) & (R["fold"] >= first)
    o.append(line("all zero hours put back", compare(S, a, b, m)))
    o.append("per farm: " + " ".join(f"{s}:{v:+.1%}" for s, v in G["sites"].items()))
    return G, "\n".join(o)


if __name__ == "__main__":
    kind, a, b = sys.argv[1:4]
    R = data(kind, shapes=False)
    G, t = table(R, load(R, kind, a), load(R, kind, b), *[int(x) for x in sys.argv[4:5]])
    tried(f"look:{a}-vs-{b}", kind, G["gain"], "gain over the rival, periods 2 and later")
    print(kind, a, "against", b)
    print(t)
