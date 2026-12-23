"""Do better forecasts of wildness make better bet sizes? The same trading rule, the same costs (the robot's own gym), only the size differs.

Fixed on 23 December 2026, before any sizing result was seen. Practice, because the forecaster's design was shaped on 2026 data; 2023 to November 2026, Bitcoin and Ethereum.
Rules: 'trend' (want a coin while its 12-month return is positive, checked daily) and 'hold' (always). Size = min(1, 50% / expected yearly volatility) of an equal slot.
MAIN COMPARISON: rule 'trend', sizes changed only when they move by 10 points, our forecast ('storm') against the standard multi-day model ('har'), yearly return
divided by yearly volatility after costs. Better sizing is shown only if the 90% range (blocks of 20 days) lies above zero. All else is a side result.
Sizes: 'full' (none), 'month' (21 daily returns up to last midnight, as strategies/vol_target.py; a coin's year has 365 days), 'month_now' (the same with 24-hour returns
up to the decision, so fresher prices cannot pass for a better model), 'year' (52 weeks, the measure own_vol.py uses), 'har' (hour, day, week and month volatility of
5-minute moves, refitted every year on earlier data) and 'storm'. All are the root of an expected variance, so they share one scale.
A cautious size holds less, so the main comparison is repeated with every size's target moved until all hold the same on average. Cash earns nothing here.
usage: sizing.py forecast CUT END    then    sizing.py test"""

import glob, sys, os, json
from datetime import UTC, date, datetime, timedelta
import numpy as np, pandas as pd
from base import *

OUT = f"{DATA}/sizing"
COINS = ("BTC", "ETH")
T0, T1 = "2023-01-01", "2026-12-01"
AT = 22 * 60 + 30
LEAD = 3


def forecast(cut, end):
    """expected daily volatility for the 24 hours after each 22:30 UTC decision, model learned before `cut`"""
    from states import states
    from storm import Storm
    from feats import bvol_state

    os.makedirs(OUT, exist_ok=True)
    m = Storm("24h", cut)
    P, S = states(COINS, m.season, minute(end), minute(cut) - 75 * 1440)
    for a in COINS:
        px = P[a]
        g = np.arange(minute(cut) + AT, minute(end), 1440)
        g = g[g - LEAD - px.t0 < px.n]
        ok = np.isfinite(px.c[g - LEAD - px.t0])
        g = g[ok]
        bv = {b: bvol_state(b, px.t0, px.n) for b in COINS}
        R = m.prepare(a, g, S, bv, px)
        v = np.sqrt(
            (R["s"] ** 2 * np.exp(np.minimum(R["tau"], 1.0) ** 2)).sum(1)
        )  # s is an average-size scale; the tail number turns it into a standard deviation
        np.savez(f"{OUT}/f_{a}_{cut}.npz", g=g, v=v)
        print(a, cut, len(g), "mean yearly", round(float(v.mean() * np.sqrt(365)), 3), flush=True)


def daily(px):
    """UTC day bars from the minutes: the robot's bar format"""
    a = (-px.t0) % 1440
    n = (px.n - a) // 1440
    c = (
        pd.DataFrame(
            dict(
                o=px.o[a : a + n * 1440],
                c=px.c[a : a + n * 1440],
                h=px.h[a : a + n * 1440],
                l=px.l[a : a + n * 1440],
                v=px.v[a : a + n * 1440],
                d=np.repeat(np.arange(n), 1440),
            )
        )
        .groupby("d")
        .agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), v=("v", "sum"))
    )
    return [stamp(px.t0 + a + i * 1440).date() for i in range(n)], c


TARGET, BAND = 0.5, 0.1
SIZES = ("full", "month", "month_now", "year", "har", "storm")


def measures(a):
    """expected yearly volatility by each method at every decision, the trend signal, and what then happened"""
    px = Px(a, end=minute(T1))
    ds, c = daily(px)
    cl = pd.Series(c.c.to_numpy(), index=pd.DatetimeIndex(ds))
    r = np.log(cl).diff()
    at = pd.date_range(T0, T1, freq="D", inclusive="left")
    prev = at - pd.Timedelta(days=1)  # at 22:30 the day's own bar is still open: daily measures end the day before
    lp = np.log(pd.Series(px.c)).ffill(limit=30).to_numpy()
    R = (lp[5:] - lp[:-5])[4::5]  # 5-minute moves; move k ends with minute px.t0 + 9 + 5k
    tt = px.t0 + 9 + 5 * np.arange(len(R))
    q = np.r_[0, np.cumsum(np.nan_to_num(R) ** 2)]
    n = len(q) - 1

    def parts(g):
        i = np.searchsorted(tt, g - LEAD, "right")
        X = np.stack([np.sqrt((q[i] - q[i - k]) / k * 288) for k in (12, 288, 2016, 8640)] + [np.ones(len(g))], 1)
        X[:, :4] = np.log(np.maximum(X[:, :4], 1e-6))
        return X, np.sqrt(np.maximum(q[np.minimum(i + 288, n)] - q[i], 1e-12))

    g = np.array([minute(d) for d in at]) + AT
    X, real = parts(g)
    h = np.arange(minute("2021-03-01") + AT, g[-1], 1440)
    Xh, yh = parts(h)
    har = np.full(len(at), np.nan)
    for y in range(2023, 2027):
        s = h + 1440 < minute(f"{y}-01-01")
        w, *_ = np.linalg.lstsq(Xh[s], np.log(yh[s]), rcond=None)
        k = at.year == y
        har[k] = np.exp(X[k] @ w + (np.log(yh[s]) - Xh[s] @ w).var())  # root of the expected variance, not the average volatility
    f = [np.load(x) for x in sorted(glob.glob(f"{OUT}/f_{a}_*.npz"))]
    storm = pd.Series(np.concatenate([x["v"] for x in f]), pd.DatetimeIndex([stamp(m).date() for x in f for m in x["g"]])).sort_index()
    e = g - LEAD - px.t0
    day = np.stack([lp[e - 1440 * k] - lp[e - 1440 * (k + 1)] for k in range(21)], 1)
    ahead = lp[np.minimum(e + 1440, len(lp) - 1)] - lp[e]
    wk = r.rolling(7).sum().iloc[6::7].rolling(52).std() / np.sqrt(7)
    V = pd.DataFrame(
        dict(
            full=0.0,
            month=r.rolling(21).std().reindex(prev).to_numpy(),
            month_now=day.std(1, ddof=1),
            year=wk.reindex(cl.index, method="ffill").reindex(prev).to_numpy(),
            har=har,
            storm=storm.reindex(at).to_numpy(),
        ),
        at,
    ) * np.sqrt(365)
    up = pd.Series((cl / cl.shift(365) - 1).reindex(prev).to_numpy() > 0, at)
    return dict(V=V, up=up, real=real * np.sqrt(365), ahead=np.abs(ahead) * np.sqrt(365), bars=(ds, c))


def weights(M, rule, size, target, band):
    """each day's share of each coin. No forecast: keep the size, but leave when the rule says so"""
    out = {}
    for a in COINS:
        v = M[a]["V"][size].to_numpy()
        on = M[a]["up"].to_numpy() if rule == "trend" else np.ones(len(v), bool)
        w = np.zeros(len(v))
        last = 0.0
        for i in range(len(v)):
            s = 1.0 if v[i] == 0 else min(1.0, target / v[i]) if v[i] == v[i] else None
            x = 0.0 if not on[i] else last if s is None else 0.5 * s
            if abs(x - last) >= band * 0.5 or (x == 0) != (last == 0):
                last = x
            w[i] = last
        out[a] = w
    return pd.DataFrame(out, M["BTC"]["V"].index)


def play(M, w):
    """daily account returns after the robot's costs, and its trades"""
    from grimstrade.data import Bar, CRYPTO as KIND
    from grimstrade.gym import Decision, simulate

    hist = {a: [Bar(d, *map(float, r)) for d, r in zip(M[a]["bars"][0], M[a]["bars"][1][["o", "h", "l", "c", "v"]].to_numpy())] for a in COINS}
    dec = [Decision(datetime(d.year, d.month, d.day, 22, 30, tzinfo=UTC), dict(r)) for d, r in zip(w.index, w.to_dict("records"))]
    res = simulate(dec, hist, universe={a: KIND for a in COINS})
    e = pd.Series(dict(res.equity))
    return e.pct_change().dropna(), res


def ratio(x):
    return x.mean(0) / x.std(0) * np.sqrt(365)


def gap(x, y, seed=0, bl=20):
    A = pd.concat([x, y], axis=1).dropna().to_numpy()
    n = len(A)
    rng = np.random.default_rng(seed)
    s = []
    for _ in range(4000):
        q = ratio(A[(rng.integers(0, n, (n // bl + 1, 1)) + np.arange(bl)).ravel()[:n] % n])
        s.append(q[0] - q[1])
    q = ratio(A)
    return [round(float(v), 3) for v in (q[0] - q[1], *np.percentile(s, [5, 95]))]


def test():
    M = {a: measures(a) for a in COINS}
    out, X = {}, {}
    for rule in ("trend", "hold"):
        for band in (BAND, 0.0):
            for size in SIZES:
                w = weights(M, rule, size, TARGET, band)
                x, res = play(M, w)
                e = (1 + x).cumprod()
                k = f"{rule}|{size}|{band}"
                X[k] = x
                out[k] = dict(
                    ratio=ratio(x),
                    yearly=e.iloc[-1] ** (365 / len(x)) - 1,
                    vol=x.std() * np.sqrt(365),
                    worst_fall=(e / np.maximum(e.cummax(), 1) - 1).min(),
                    held=w.sum(1).mean(),
                    trades=len(res.fills),
                    fees=sum(f.fee for f in res.fills),
                )
    acc = {}
    for a in COINS:
        for k in SIZES[1:]:
            f = M[a]["V"][k].to_numpy()[:-1]
            for name, y in (("5-minute moves", M[a]["real"][:-1]), ("daily move", M[a]["ahead"][:-1])):
                o = np.isfinite(f) & np.isfinite(y)
                acc[f"{a}|{k}|{name}"] = float((y[o] ** 2 / f[o] ** 2 + np.log(f[o] ** 2)).mean())  # standard loss for variance forecasts, lower is better
    main = gap(X[f"trend|storm|{BAND}"], X[f"trend|har|{BAND}"])
    side = {f"{r}|{b}|storm minus {k}": gap(X[f"{r}|storm|{b}"], X[f"{r}|{k}|{b}"]) for r in ("trend", "hold") for b in (BAND, 0.0) for k in SIZES[:-1]}
    want = weights(M, "trend", "storm", TARGET, BAND).sum(1).mean()
    level = {}
    for k in SIZES[1:-1]:
        lo, hi = 0.05, 5.0
        for _ in range(30):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if weights(M, "trend", k, mid, BAND).sum(1).mean() < want else (lo, mid)
        level[k] = dict(target=round(mid, 3), gap=gap(X[f"trend|storm|{BAND}"], play(M, weights(M, "trend", k, mid, BAND))[0]))
    miss = {a: M[a]["V"].isna().sum().to_dict() for a in COINS}
    with open(f"{OUT}/result.json", "w") as h:
        json.dump(dict(main=main, side=side, same_exposure=level, out=out, accuracy=acc, missing=miss), h, indent=1, default=float)
    print("MAIN (trend, 10-point band, storm minus har):", main)
    print("same average holding:", json.dumps(level))
    print(pd.DataFrame(out).T.astype(float).round(3).to_string())
    print(json.dumps(side, indent=0))
    print(pd.Series(acc).round(4).to_string())
    print("days without a forecast", miss)


if __name__ == "__main__":
    if sys.argv[1] == "forecast":
        forecast(sys.argv[2], sys.argv[3])
    else:
        test()
