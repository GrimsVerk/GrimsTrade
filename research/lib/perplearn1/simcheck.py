# ruff: noqa
"""The full simulator against the fast accounting, bar by bar. usage: simcheck.py W.npy|mix FROM TO [real]"""

import sys

sys.path[:0] = ["code", "../wt-crypto/src"]
from ev import *
from grimstrade.perp_gym import *


def market(D, a, e, real=False, P="panel/"):
    al = json.load(open(P + "sym.json"))
    k = [al.index(s) for s in D.sym]
    g = np.load(D.d + "/g.npy")
    t0, t1 = g[a], min(g[e - 1] + 8, len(np.load(P + "t.npy")))
    c = np.load(P + "c.npy", mmap_mode="r")[k, t0:t1].T.astype("f8")
    fu = np.load(P + "fu.npy", mmap_mode="r")[k, t0:t1].T.astype("f8")
    hs = np.full(c.shape, 5e-4)
    vol = np.full(c.shape, 0.05)
    adv = np.full(c.shape, 1e12)
    rep = np.minimum((np.arange(t1 - t0)) // 6, e - a - 1) + a
    if real:
        hs = np.maximum(D.creal[rep] - 5e-4, 0).astype("f8")
        vol = np.maximum(D.full(D.slot(D.vol))[rep] * 24**0.5, 0.01)
        adv = np.maximum(D.adv[rep], 1e5)
    return PerpMarket(c, fu, hs, adv, vol)


def run(D, W, frm, to, cash=1e5, real=False, impact=0.0, panel="panel/"):
    a, e = D.at(frm), min(D.at(to), D.G)
    m = market(D, a, e, real, panel)
    r = simulate(
        m,
        [((g - a) * 6, W[g].astype("f8")) for g in range(a, e)],
        cash,
        PerpCosts(5e-4, impact),
        PerpRules(min_order=5.0 if real else 0.0, neutral=False, max_gross=1.02),
    )
    eq = np.concatenate([[cash], r.equity])
    ret = eq[1:] / eq[:-1] - 1
    n = len(ret) // 24 * 24
    d = ret[:n].reshape(-1, 24).sum(1)
    return (
        r,
        d,
        dict(
            sharpe=sharpe(d),
            yr=d.mean() * 365,
            vol=d.std() * 365**0.5,
            turn_day=float((r.traded / eq[:-1]).sum() / len(ret) * 24),
            maxnet=float(np.abs(r.net).max()),
            fund=float((r.funding_pnl / eq[:-1]).sum() / len(ret) * 8760),
            cost=float((r.costs / eq[:-1]).sum() / len(ret) * 8760),
            end=float(eq[-1]),
        ),
    )


if __name__ == "__main__":
    D = Data()
    W = mix(D) if sys.argv[1] == "mix" else np.load(sys.argv[1])
    t = time.time()
    r, d, s = run(D, W, sys.argv[2], sys.argv[3])
    print(
        "full simulator", {k: round(v, 4) for k, v in s.items()}, "secs", round(time.time() - t, 1)
    )
    a, e = D.at(sys.argv[2]), min(D.at(sys.argv[3]), D.G)
    g, f, c, tr = pnl(D, W, a, e)
    n = daily(g + f - c)
    print(
        "fast accounting",
        dict(
            sharpe=round(sharpe(n), 4),
            yr=round(n.mean() * 365, 4),
            turn=round(daily(tr).mean(), 4),
            fund=round(daily(f).mean() * 365, 4),
            cost=round(daily(c).mean() * 365, 4),
        ),
        "daily corr",
        round(np.corrcoef(d[: len(n)], n[: len(d)])[0, 1], 4),
    )
