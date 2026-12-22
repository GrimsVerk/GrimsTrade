"""Peeking test: scramble everything after the last bar a forecast may see; the forecast must not move by a single bit.
usage: peek.py real FMT CUT DAYS(comma) [tag] [ASSETS]"""

import sys, copy
from calib import *
import rivals


def scramble(px, last, rng):
    """a copy of px whose bars after minute `last` are nonsense"""
    q = copy.copy(px)
    i = last + 1 - px.t0
    for k in ("o", "h", "l", "c", "v", "qv", "cnt", "tbv"):
        x = getattr(px, k).copy()
        x[i:] = x[i:][rng.permutation(len(x) - i)] * rng.uniform(0.2, 5, len(x) - i)
        setattr(q, k, x)
    with np.errstate(all="ignore"):
        q.r = np.diff(np.log(q.c), prepend=np.nan)
        hh, ll = np.fmax(q.h, np.r_[np.nan, q.c[:-1]]), np.fmin(q.l, np.r_[np.nan, q.c[:-1]])
        q.pk = np.log(hh / ll) ** 2 / (4 * np.log(2))
    return q


def real(fmt, cut, days, tag="", assets=("BTC", "ETH")):
    m = Storm(fmt, cut, tag)
    rng = np.random.default_rng(9)
    worst = 0.0
    n = 0
    last_day = max(minute(d) for d in days) + 2880
    P = {a: Px(a, end=last_day) for a in dict.fromkeys(("BTC", "ETH") + tuple(assets))}
    sec = {}
    for a, px in P.items():
        x = sec_load(a, px.t0, px.n)
        sec[a] = x if np.isfinite(x[-3000:, 0]).any() else None
    bv = {b: bvol_state(b, P[b].t0, P[b].n) for b in ("BTC", "ETH")}
    i0 = lambda px: max(0, px.cols(minute(min(days)) - 75 * 1440))
    A = {a: State(px, m.season(a), sec[a], i0(px)) for a, px in P.items()}
    for d in days:
        g = minute(d) + int(rng.integers(300, 1100))
        e = g - FMT[fmt]["lag"]
        Q = {a: scramble(px, e, rng) for a, px in P.items()}
        C = {}
        for a, px in P.items():
            s = None
            if sec[a] is not None:
                s = sec[a].copy()
                j = e + 1 - px.t0
                s[j:] = s[j:][rng.permutation(len(s) - j)] * 7
            C[a] = State(Q[a], m.season(a), s, i0(px))
        bw = {}
        for b in bv:
            bw[b] = {k: v.copy() for k, v in bv[b].items()}
            [v.__setitem__(slice(e + 1 - P[b].t0, None), 99.0) for v in bw[b].values()]
        for a in assets:
            u = m.prepare(a, np.array([g]), A, bv, P[a])
            v = m.prepare(a, np.array([g]), C, bw, Q[a])
            x = m.fn(u)(P[a], fmt, g)
            y = m.fn(v)(Q[a], fmt, g)
            worst = max(worst, float(np.abs(x - y).max()))
            n += 1
    print(f"peek {fmt} {cut}: {n} forecasts, largest change after scrambling the future: {worst}")
    assert worst == 0
    for a in assets:  # what is learned before the cut must not change either
        s1 = Season(P[a], minute(cut))
        s2 = Season(scramble(P[a], minute(cut) - 1, rng), minute(cut))
        assert np.array_equal(s1.P, s2.P) and s1.cap == s2.cap and all(np.array_equal(s1.E[k][1], s2.E[k][1]) for k in s1.E)
        print("season", a, "unchanged")


if __name__ == "__main__":
    real(
        sys.argv[2],
        sys.argv[3],
        sys.argv[4].split(","),
        sys.argv[5] if len(sys.argv) > 5 else "",
        tuple(sys.argv[6].split(",")) if len(sys.argv) > 6 else ("BTC", "ETH"),
    )
