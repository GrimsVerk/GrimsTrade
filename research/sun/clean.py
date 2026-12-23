"""One clean power series per farm: 15-minute mean kW, time in UTC (start of the quarter hour)."""

import os

import numpy as np
import pandas as pd

from loc import HOME, LOC, SEALED, SITE, sun

CAP = {
    9069: 38687,
    9068: 4738,
    2107: 893,
    14200: 1000,
    14201: 1340,
    1332: 1153,
    1283: 408,
    1199: 52.9,
    1200: 51.8,
    1201: 140,
    1202: 51.8,
    1203: 197,
    1239: 20.2,
    1278: 171,
    1403: 6,
    1367: 64,
}
# clock: fixed offset in hours, or a zone name
CLK = {i: None for i in CAP}


def cols(d, *k):
    return [c for c in d if any(x in c for x in k)]


def kw(
    x, cap, u=1.0
):  # u: factor to kW before the source switched to watts; the switch is the first day over 3x capacity
    m = (x * u).resample("D").max()
    j = m[m > 3 * cap].index
    if len(j) == 0:
        return x * u
    return pd.concat([x[x.index < j[0]] * u, x[x.index >= j[0]] / 1000.0])


def raw(i, d):
    c = CAP[i]
    if i == 1199:
        q = d[cols(d, "inv")]
        return (q.mean(axis=1) * 7 / 1000).where(q.notna().sum(axis=1) >= 5)
    if i in (1200, 1202, 1239):
        return kw(d[cols(d, "metered_kw")[0]], c)
    if i == 1201:
        return kw(d[cols(d, "ac_power_hw")[0]], c, 0.1)
    if i == 1203:
        return kw(d[cols(d, "meter_1")[0]], c / 2) + kw(d[cols(d, "meter_2")[0]], c / 2)
    if i == 1278:
        return kw(d[cols(d, "inv1_ac_power_hw")[0]], c * 0.72, 0.1) + kw(
            d[cols(d, "inv2_ac_power_hw")[0]], c * 0.28, 0.1
        )
    if i == 1367:
        return d[cols(d, "ac_power_1_")[0]] / 1000
    if i == 2107:
        return d.iloc[:, 0]
    return special(i, d)


def special(i, d):
    if i == 1283:
        return kw(d[cols(d, "ac_power_metered_kw")[0]], CAP[i])
    if i == 1332:
        return kw(d[cols(d, "metered_ac_power")[0]], CAP[i])
    if i == 9069:  # 40 inverters; the two farm meters cover only parts of the time
        q = d[cols(d, "inverter_")]
        return (q.mean(axis=1) * q.shape[1]).where(q.notna().sum(axis=1) >= 0.7 * q.shape[1])
    if i == 9068:  # two inverters
        return d[cols(d, "inverter_1_ac", "inverter_2_ac")].sum(axis=1, min_count=2)
    if i in (14200, 14201):  # farm meter, clock already UTC
        return d[cols(d, "power_meter")[0]]
    if i == 1403:  # one of two equal inverters failed in 2019, so the other stands for both
        return d[cols(d, "inv2")[0]] * 2 / 1000
    raise NotImplementedError(i)


def load(i, sealed=False):
    d = pd.read_parquet(f"{HOME}/farm/{i}.parquet")
    if sealed:
        d = pd.concat([d, pd.read_parquet(f"{SEALED}/farm/{i}.parquet")])
    return raw(i, d.sort_index())


SW = pd.Timestamp(
    "2018-08-05"
)  # the archive switched units and clocks during 4 August 2018; that day is dropped
CLOCK = {
    1199: ("US/Eastern", "US/Eastern"),
    1200: (-5, "US/Eastern"),
    1201: (-4, "US/Eastern"),
    1202: (-4, "US/Eastern"),
    1203: (-4, "US/Eastern"),
    1239: (-5, "US/Eastern"),
    1278: (-8, "US/Pacific"),
    1367: (-8, "US/Pacific"),
    2107: ("US/Pacific", "US/Pacific"),
    9068: ("US/Mountain", "US/Mountain"),
    9069: ("US/Eastern", "US/Eastern"),
    14200: (0, 0),
    14201: (0, 0),
    1403: (-5, -5),
    1283: (-7, -7),
    1332: (-7, -7),
}


def utc(ix, c):
    if isinstance(c, (int, float)):
        return ix - pd.Timedelta(hours=c)
    return ix.tz_localize(c, ambiguous="NaT", nonexistent="NaT").tz_convert("UTC").tz_localize(None)


def snowy(
    i, days
):  # was there snow on the ground in the day-ahead weather run?  (used only to tell snow from a broken farm)
    from feat import load_day

    o = []
    for d in days:
        z = load_day("cl", np.datetime64(d, "D"), SITE[i])
        o.append(
            bool(np.nanmax(z[0]["a"][6, z[1]]) > 0.005 or np.nanmax(z[0]["a"][7, z[1]]) > 5)
            if z is not None and np.isfinite(z[0]["a"][6, z[1]]).any()
            else True
        )
    return np.array(o)


NEAR = [  # farms close enough to share a storm
    (1199, 1200, 1201, 1202, 1203),
    (1332, 1283),
    (1278, 1367),
    (14200, 14201),
]


def series(i, sealed=False):
    """output for the score and older history, what the meter shows at once, and a flag per quarter hour:
    1 = an hour or more of nothing in high sun, kept because snow was forecast or a farm nearby stood still too;
    2 = the same without such a reason, so taken for a broken farm and left out"""
    y, live, cand, d = _series(i, sealed)
    flag = pd.Series(0, y.index)
    if cand.any():
        days = d[cand.values].unique()
        why = set(days[snowy(i, days)])
        for g in NEAR:
            for j in g if i in g else ():
                if j != i and os.path.exists(f"{HOME}/farm/{j}.parquet"):
                    c = _series(j, sealed)[2]
                    why |= set((c[c].index - pd.Timedelta(hours=6)).normalize())
        flag[cand] = np.where(d[cand.values].isin(why), 1, 2)
    return y.where(flag != 2), live, flag


def _series(i, sealed=False):
    x = load(i, sealed)
    c = CLOCK[i]
    a = x[x.index < SW - pd.Timedelta(days=1)]
    b = x[x.index >= SW]
    p = []
    for q, k in ((a, c[0]), (b, c[1])):
        q = q.copy()
        q.index = utc(q.index, k)
        p.append(q[q.index.notna()])
    x = pd.concat(p)
    x = x[~x.index.duplicated()].sort_index()
    step = x.index.to_series().diff().dt.total_seconds().median() / 60
    r = x.resample("15min")
    y = r.mean().where(r.count() >= (2 if step < 8 else 1)) / CAP[i]
    y = y.clip(lower=0)
    y = y.where(y < 1.3)
    live = y.copy()  # what a meter shows at once; the checks below look at whole days, so they only serve the score and older history
    lat, lon = LOC[SITE[i]][:2]
    cz = pd.Series(sun(y.index.values + np.timedelta64(450, "s"), lat, lon)[0], y.index)
    d = (y.index - pd.Timedelta(hours=6)).normalize()
    hi = y.where(cz > 0.15).groupby(d).max()
    lo = hi[hi < 0.01].index
    lo = lo[lo >= pd.Timestamp("2018-07-01")]
    bad = set(hi[(hi < 0.01) & (hi.index < "2018-07-01")].index)
    if len(lo):
        bad |= set(lo[~snowy(i, lo)])
    y = y.where(~d.isin(bad))
    z = (y < 0.002) & (cz > 0.35)
    run = z.groupby((~z).cumsum()).transform("sum")
    dz = pd.Series(d, y.index)
    cand = (
        (run >= 4) & z & ~dz.isin(lo)
    )  # an hour or more of nothing in high sun, on a day that did produce
    st = (y > 0.02) & (y.diff().abs() < 1e-7)
    run = st.groupby((~st).cumsum()).transform("sum")
    return y.where(~(st & (run >= 8))), live, cand, d


if __name__ == "__main__":
    for i in CAP:
        try:
            s = load(i)
        except Exception as e:
            print(i, repr(e)[:100])
            continue
        s = s.clip(lower=0)
        q = s.resample("15min").mean()
        lat, lon = LOC[SITE[i]][:2]
        o = []
        for m, g in q.groupby(q.index.to_period("M")):
            p = g.groupby(g.index.hour + g.index.minute / 60 + 0.125).mean()
            if len(p) < 90 or p.sum() == 0:
                o.append((str(m), np.nan))
                continue
            c = (p * p.index).sum() / p.sum()
            t = np.datetime64(str(m) + "-15T00:00") + np.arange(0, 2880, 2) * np.timedelta64(1, "m")
            cz = np.array(sun(t, lat, lon)[0])
            w = np.clip(cz[:], 0, None) ** 1.2
            k = np.argmax(cz[300:1200]) + 300
            o.append((str(m), round(c - k * 2 / 60, 2)))
        print(
            i,
            "max kW",
            round(float(q.quantile(0.999)), 1),
            "cap",
            CAP[i],
            " ".join(f"{a[2:]}:{b}" for a, b in o[::2]),
        )
