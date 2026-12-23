"""Peeking test: scramble everything after the last bar a forecast may see; the forecast must not move by a single bit. The same for what is learned before a cut:
season, the learning examples of our model, and every rival refitted from scratch. Invalid numbers fail too.
usage: peek.py FMT CUT DAYS(comma) [ASSETS] [tag]"""

import sys, copy
from states import *
import fit, rivals

KINDS = ("fixed", "ewma", "har", "har2")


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


def same(x, y, what):
    """equal to the last bit; forecasts must also be finite"""
    if not np.isfinite(x).all() or not np.array_equal(x, y):
        raise SystemExit(f"PEEK TEST FAILED: {what}")


def later(bv, P, last):
    out = {}
    for b in bv:
        out[b] = {k: v.copy() for k, v in bv[b].items()}
        for v in out[b].values():
            v[last + 1 - P[b].t0 :] = 99.0
    return out


def learned(P, cut, fmt, rng, assets):
    """nothing learned before the cut may depend on prices after it"""
    c = minute(cut)
    Q = {a: scramble(px, c - 1, rng) for a, px in P.items()}
    F = FMT[fmt]
    bv = {b: bvol_state(b, P[b].t0, P[b].n) for b in ("BTC", "ETH")}
    ex = []
    for X, w in ((P, bv), (Q, later(bv, P, c - 1))):
        S = {a: State(px, Season(px, c), None, max(0, px.cols(c - 120 * 1440))) for a, px in X.items()}
        g = np.arange(c - 40 * 1440, c - F["steps"] * F["inc"] - 6, 977)
        ex.append({a: (S[a].sea, fit.examples(a, S[a], fmt, g, {b: S[b] for b in ("BTC", "ETH")}, w)) for a in assets})
    for a in assets:
        (s1, e1), (s2, e2) = ex[0][a], ex[1][a]
        ok = np.array_equal(s1.P, s2.P) and s1.cap == s2.cap and all(np.array_equal(s1.E[k][1], s2.E[k][1]) for k in s1.E)
        ok = ok and all(np.array_equal(x, y, equal_nan=True) for x, y in zip(e1[1:], e2[1:]))
        if not ok:
            raise SystemExit(f"PEEK TEST FAILED: season or learning examples of {a}")
        for k in KINDS:
            r = [rivals.Standard(k, X[a], fmt, c, str(stamp(c - 100 * 1440))[:10], every=601) for X in (P, Q)]
            if r[0].best[1] != r[1].best[1]:
                raise SystemExit(f"PEEK TEST FAILED: setting chosen by {k} {a}")
            same(r[0].best[2], r[1].best[2], f"fit of {k} {a}")
            same(r[0].best[3], r[1].best[3], f"tails of {k} {a}")
        print("learned before the cut, unchanged:", a, "(season, examples, four rivals)")


def main(fmt, cut, days, assets, tag=""):
    m = Storm(fmt, cut, tag)
    rng = np.random.default_rng(9)
    stop = max(minute(d) for d in days) + 2880
    P = {a: Px(a, end=stop) for a in dict.fromkeys(("BTC", "ETH") + tuple(assets))}
    bv = {b: bvol_state(b, P[b].t0, P[b].n) for b in ("BTC", "ETH")}
    i0 = lambda px: max(0, px.cols(minute(min(days)) - 75 * 1440))
    A = {a: State(px, m.season(a), None, i0(px)) for a, px in P.items()}
    G = np.array([minute(d) + int(rng.integers(300, 1100)) for d in days])
    U = {a: m.prepare(a, G, A, bv, P[a]) for a in assets}  # all start times together, as the scoring runs do
    riv = {}
    for a in assets:
        for k in KINDS:
            with open(f"{W}/rival_{k}_{a}_{fmt}_{cut}.pkl", "rb") as h:
                riv[k, a] = pickle.load(h).attach(P[a])
    n = 0
    for g in G:
        e = int(g) - FMT[fmt]["lag"]
        Q = {a: scramble(px, e, rng) for a, px in P.items()}
        C = {a: State(Q[a], m.season(a), None, i0(px)) for a, px in P.items()}
        w = later(bv, P, e)
        one = np.array([g])
        for a in assets:
            x = m.fn(m.prepare(a, one, A, bv, P[a]))(P[a], fmt, int(g))
            same(x, m.fn(m.prepare(a, one, C, w, Q[a]))(Q[a], fmt, int(g)), f"our forecast {a} {stamp(g)}")
            # many start times together, as the scoring runs do: the last digits of the arithmetic may differ, which can move a price by one step
            y = m.fn(U[a])(P[a], fmt, int(g))
            if np.abs(x - y).max() > 1.001 * U[a]["tick"].max() or (x != y).mean() > 0.001:
                raise SystemExit(f"PEEK TEST FAILED: together and alone differ, {a} {stamp(g)}")
            for k in KINDS:
                x = riv[k, a](P[a], fmt, int(g))
                y = copy.copy(riv[k, a]).attach(Q[a])(Q[a], fmt, int(g))
                same(x, y, f"{k} {a} {stamp(g)}")
            n += 1 + len(KINDS)
    print(f"{fmt} {cut}: {n} forecasts (ours and four rivals), none changed when the future was scrambled")
    learned(P, cut, fmt, rng, assets)


if __name__ == "__main__":
    main(
        sys.argv[1],
        sys.argv[2],
        sys.argv[3].split(","),
        tuple(sys.argv[4].split(",")) if len(sys.argv) > 4 else ("BTC", "ETH"),
        sys.argv[5] if len(sys.argv) > 5 else "",
    )
