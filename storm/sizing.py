"""Do better forecasts of wildness make better bet sizes? The same trading rule, the same costs (the robot's own gym), only the size differs.
Rules: 'hold' (always want the coin) and 'trend' (want it while its 12-month return is positive, decided daily). Size = min(1, target / expected volatility) of an equal slot.
Sizes compared: 'full' (no sizing), 'month' (21 daily returns, as in strategies/vol_target.py; a coin's year has 365 days), 'year' (52 weeks, the measure own_vol.py uses),
'har' (hour-day-week-month volatility of 5-minute moves), 'storm' (our forecast of the day ahead).
usage: sizing.py forecast CUT END    then    sizing.py test"""

import sys, os, json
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
    from calib import states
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
    n = px.n // 1440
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


def test(target=0.5, seed=0):
    from grimstrade.data import Bar, CRYPTO as KIND, close_time
    from grimstrade.gym import Decision, simulate

    uni = {a: KIND for a in COINS}
    hist = {}
    vol = {}
    mom = {}
    real = {}
    D0, D1 = date.fromisoformat(T0), date.fromisoformat(T1)
    for a in COINS:
        px = Px(a, end=minute(T1))
        ds, c = daily(px)
        hist[a] = [Bar(d, *map(float, r[["o", "h", "l", "c", "v"]])) for d, (_, r) in zip(ds, c.iterrows())]
        cl = pd.Series(c.c.to_numpy(), index=pd.DatetimeIndex(ds))
        r = np.log(cl).diff()
        r5 = np.log(pd.Series(px.c)).ffill(limit=30)
        at = pd.date_range(T0, T1, freq="D", inclusive="left")
        g = np.array([minute(d) for d in at]) + AT
        R = r5.diff(5).to_numpy()[4::5]
        tt = px.t0 + 4 + 5 * np.arange(len(R))
        q = np.r_[0, np.cumsum(np.nan_to_num(R) ** 2)]
        i = np.searchsorted(tt, g - LEAD, "right")
        win = lambda k: np.sqrt((q[i] - q[i - k]) / k * 288)
        real[a] = pd.Series(np.sqrt(q[np.minimum(i + 288, len(q) - 1)] - q[i]), at)
        L = np.log(np.stack([win(12), win(288), win(2016), win(8640)], 1))
        y = np.log(np.maximum(real[a].to_numpy(), 1e-6))
        H = np.full(len(at), np.nan)
        gh = np.arange(px.t0 + 60 * 1440 + AT, minute(T1) - 1441, 1440)
        gh -= (gh - AT) % 1440
        ih = np.searchsorted(tt, gh - LEAD, "right")
        wh = lambda k: np.sqrt((q[ih] - q[ih - k]) / k * 288)
        LH = np.log(np.maximum(np.stack([wh(12), wh(288), wh(2016), wh(8640)], 1), 1e-6))
        yh = 0.5 * np.log(np.maximum(q[np.minimum(ih + 288, len(q) - 1)] - q[ih], 1e-12))
        for yr in range(2023, 2027):
            s = gh + 1440 < minute(f"{yr}-01-01")
            w, *_ = np.linalg.lstsq(np.c_[LH[s], np.ones(s.sum())], yh[s], rcond=None)
            e = np.exp((yh[s] - np.c_[LH[s], np.ones(s.sum())] @ w).var())
            k = at.year == yr
            H[k] = np.exp(np.c_[L[k], np.ones(k.sum())] @ w) * np.sqrt(e)
        wk = r.rolling(7).sum()
        F = (
            pd.concat(
                [
                    pd.Series((d := np.load(f))["v"], pd.DatetimeIndex([stamp(x).date() for x in d["g"]]))
                    for f in sorted(__import__("glob").glob(f"{OUT}/f_{a}_*.npz"))
                ]
            ).sort_index()
            if os.path.exists(OUT)
            else None
        )
        prev = at - pd.Timedelta(days=1)  # at 22:30 the day's own bar is still open: daily measures end the day before
        vol[a] = pd.DataFrame(
            dict(
                month=r.rolling(21).std().reindex(prev).to_numpy(),
                year=wk.iloc[6::7].rolling(52).std().reindex(cl.index, method="ffill").reindex(prev).to_numpy() / np.sqrt(7),
                har=H,
                storm=F.reindex(at).to_numpy() if F is not None else np.nan,
            ),
            at,
        ) * np.sqrt(365)
        mom[a] = pd.Series((cl / cl.shift(365) - 1).reindex(prev).to_numpy() > 0, at)
    out = {}
    days = pd.date_range(T0, T1, freq="D", inclusive="left")
    V = vol
    miss = {a: V[a].isna().sum().to_dict() for a in COINS}
    ec = {}
    for rule in ("hold", "trend"):
        for size in ("full", "month", "year", "har", "storm"):
            for band in (0.0, 0.1):  # 10-point no-trade band: change the size only when it moved enough
                dec = []
                w0 = {a: 0.0 for a in COINS}
                for d in days:
                    for a in COINS:
                        v = 0.0 if size == "full" else V[a][size].get(d)
                        s = 1.0 if size == "full" else (min(1.0, target / v) if v == v and v else None)
                        on = rule == "hold" or bool(mom[a].get(d))
                        w = w0[a] if s is None else (0.5 * s if on else 0.0)
                        if abs(w - w0[a]) >= band * 0.5 or (w == 0) != (w0[a] == 0):
                            w0[a] = w
                    dec.append(Decision(datetime(d.year, d.month, d.day, 22, 30, tzinfo=UTC), dict(w0)))
                res = simulate(dec, hist, universe=uni)
                e = pd.Series({t: v for t, v in res.equity}) if hasattr(res, "equity") else None
                e.index = pd.to_datetime(e.index, utc=True)
                e = e.groupby(e.index.floor("D")).last()
                x = e.pct_change().dropna()
                ec[f"{rule}|{size}|{band}"] = x
                mv = x.rolling(30).std() * np.sqrt(365)
                out[f"{rule}|{size}|{band}"] = dict(
                    sharpe=x.mean() / x.std() * np.sqrt(365),
                    ret=(e.iloc[-1] / e.iloc[0]) ** (365 / len(x)) - 1,
                    vol=x.std() * np.sqrt(365),
                    worst_fall=float((e / e.cummax() - 1).min()),
                    trades=len(res.fills),
                    wobble=float(mv.std()),
                    fees=float(sum(f.fee for f in res.fills)),
                    worst_day=float(x.min()),
                )
    # accuracy of each size's volatility, on the realised volatility of the day it sized
    acc = {}
    for a in COINS:
        y = real[a].iloc[:-1] * np.sqrt(365)
        for k in ("month", "year", "har", "storm"):
            f = V[a][k].reindex(y.index)
            o = f.notna() & (y > 0)
            z = (y / f)[o]
            acc[f"{a}|{k}"] = dict(miss=float(np.sqrt((np.log(z) ** 2).mean())), qlike=float((z**2 - 2 * np.log(z) - 1).mean()), n=int(o.sum()))
    rng = np.random.default_rng(seed)
    dif = {}
    for rule in ("hold", "trend"):
        for band in (0.0, 0.1):
            for b in ("full", "month", "year", "har"):
                A = pd.concat([ec[f"{rule}|storm|{band}"], ec[f"{rule}|{b}|{band}"]], axis=1).dropna().to_numpy()
                n = len(A)
                bl = 20
                sh = lambda q: q.mean(0) / q.std(0) * np.sqrt(365)
                s = []
                for _ in range(2000):
                    i = (rng.integers(0, n, (n // bl + 1, 1)) + np.arange(bl)).ravel()[:n] % n
                    q = sh(A[i])
                    s.append(q[0] - q[1])
                q = sh(A)
                dif[f"{rule}|storm-{b}|{band}"] = [float(q[0] - q[1]), *map(float, np.percentile(s, [5, 95]))]
    json.dump(dict(target=target, out=out, acc=acc, dif=dif, missing=miss, days=len(days)), open(f"{OUT}/result_{target}.json", "w"), indent=1, default=float)
    print(pd.DataFrame(out).T.round(3).to_string())
    print(pd.DataFrame(acc).T.round(3).to_string())
    print(json.dumps({k: [round(x, 2) for x in v] for k, v in dif.items()}, indent=0))
    print(miss)


if __name__ == "__main__":
    if sys.argv[1] == "forecast":
        forecast(sys.argv[2], sys.argv[3])
    else:
        test(float(sys.argv[2]) if len(sys.argv) > 2 else 0.5)
