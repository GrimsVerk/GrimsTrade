"""Everything known at the moment of each forecast, per farm and quarter hour.
Day-ahead: issued 17:00 UTC (noon in the East) the day before.  Intraday: issued at HH:15 for HH+1:15 .. HH+2:15.
feat.py SITE [sealed]  -> feat/SITE.npz (practice) or sealed/sun/feat/SITE.npz"""

import os
import sys

import numpy as np
import pandas as pd

import clean
from loc import HOME, LOC, SEALED, SITE, sun

W = HOME + "/wx/"
Q = np.timedelta64(15, "m")
H1 = np.timedelta64(1, "h")
D1 = np.timedelta64(1, "D")
M = np.timedelta64(1, "m")
GEO = {
    9069: (20, 180, 0),
    9068: (0, 180, 1),
    2107: (25, 180, 0),
    14200: (0, 180, 1),
    14201: (0, 180, 1),
    1332: (16.8, 180, 0),
    1283: (10, 165, 0),
    1199: (20, 180, 0),
    1200: (10, 205, 0),
    1201: (10, 230, 0),
    1202: (10, 230, 0),
    1203: (20, 205, 0),
    1239: (10, 155, 0),
    1278: (10, 180, 0),
    1403: (35, 180, 0),
    1367: (12, 172, 0),
}


def clear(cz):
    return np.where(cz > 0.01, 1098 * cz * np.exp(-0.057 / np.maximum(cz, 0.01)), 0.0)


def poa(ghi, cz, az, doy, geo):  # sunlight on the panels from sunlight on the ground (Erbs split)
    tilt, paz, trk = geo
    cz = np.maximum(cz, 0.02)
    sz = np.sqrt(1 - cz**2)
    e0 = 1367 * (1 + 0.033 * np.cos(2 * np.pi * doy / 365))
    kt = np.clip(ghi / (e0 * np.maximum(cz, 0.05)), 0, 1.1)
    fd = np.where(
        kt <= 0.22,
        1 - 0.09 * kt,
        np.where(
            kt <= 0.8, 0.9511 - 0.1604 * kt + 4.388 * kt**2 - 16.638 * kt**3 + 12.336 * kt**4, 0.165
        ),
    )
    dh = ghi * fd
    dn = np.minimum((ghi - dh) / np.maximum(cz, 0.087), 1100)
    if trk:
        r = np.clip(np.arctan2(sz * np.sin(az), cz), -np.deg2rad(52), np.deg2rad(52))
        ct = np.cos(r)
        ca = np.maximum(cz * np.cos(r) + sz * np.sin(az) * np.sin(r), 0)
    else:
        b = np.deg2rad(tilt)
        ct = np.cos(b)
        ca = np.maximum(cz * np.cos(b) + sz * np.sin(b) * np.cos(az - np.deg2rad(paz)), 0)
    return dn * ca + dh * (1 + ct) / 2 + ghi * 0.1 * (1 - ct)


def wday(t):
    return (t - 6 * H1).astype("M8[D]")


def load_day(mode, d, k):
    f = f"{W}{mode}/{str(d).replace('-', '')}.npz"
    if not os.path.exists(f):
        return None
    z = np.load(f)
    ks = list(z["ks"])
    return (z, ks.index(k)) if k in ks else None


def pct(a, q):  # np.nanpercentile along the first axis, a hundred times quicker
    s = np.sort(a, 0)
    n = np.isfinite(s).sum(0)
    h = (n - 1) * q / 100
    lo = np.clip(np.floor(h).astype(int), 0, None)
    hi = np.minimum(lo + 1, np.maximum(n - 1, 0))
    c = np.arange(s.shape[1])
    return np.where(n > 0, s[lo, c] * (1 - (h - lo)) + s[hi, c] * (h - lo), np.nan)


def interp(
    hv, V, h
):  # V[n_hours,...] at hours hv -> at fractional hours h; gaps filled from the nearest good hour within 3 h
    V = np.asarray(V, "f4")
    s = V.shape
    V = V.reshape(len(hv), -1)
    ok = np.isfinite(V).all(1)
    if ok.sum() < 4:
        return np.full((len(h),) + s[1:], np.nan, "f4")
    x = np.asarray(hv, "f4")[ok]
    V = V[ok]
    i = np.clip(np.searchsorted(x, h) - 1, 0, len(x) - 2)
    w = np.clip((h - x[i]) / (x[i + 1] - x[i]), 0, 1).astype("f4")[:, None]
    o = V[i] * (1 - w) + V[i + 1] * w
    far = (h < x[0] - 3) | (h > x[-1] + 3)
    o[far] = np.nan
    return o.reshape((len(h),) + s[1:])


DCT = np.stack(
    [
        np.cos(np.pi * (np.arange(27) + 0.5) * k / 27) * (1 if k == 0 else 2**0.5) / 27
        for k in range(5)
    ]
).astype("f4")  # smooth shapes over the 240 km square
CLN = ["lcc", "mcc", "hcc", "tcc", "t2", "dpt", "snod", "snowc", "vis", "rain", "u7", "v7"]


def power(i, sealed):
    s = clean.series(i, sealed)
    return s  # UTC, 15-min mean, normalised by nameplate


def build(i, sealed=False):
    k = SITE[i]
    lat, lon = LOC[k][:2]
    geo = GEO[i]
    s, lv, fl = power(i, sealed)
    t = np.arange(
        np.datetime64(s.index[0].date(), "m"), np.datetime64(s.index[-1].date(), "m") + D1, Q
    )
    y = s.reindex(pd.DatetimeIndex(t)).values.astype("f4")
    yl = lv.reindex(pd.DatetimeIndex(t)).values.astype("f4")
    fl = fl.reindex(pd.DatetimeIndex(t)).fillna(0).values.astype("i1")
    mid = t + np.timedelta64(450, "s")
    cz, az = sun(mid, lat, lon)
    up = cz > 0.03
    doy = (t.astype("M8[D]") - t.astype("M8[Y]")).astype("f8")
    gc = clear(cz)
    pc = poa(gc, cz, az, doy, geo)
    wd = wday(t)
    d0 = wd[0]
    dn = (wd - d0).astype(int)
    nd = dn[-1] + 1
    hr = ((mid - wd) / np.timedelta64(1, "s") / 3600).astype("f4")
    first = max(np.datetime64("2018-07-14"), np.datetime64(LOC[k][2]))
    last = np.datetime64(LOC[k][3])
    days = [d for d in d0 + np.arange(nd) if first <= d <= last]
    N = len(t)
    da = {}
    XD = np.full((N, 24), np.nan, "f4")

    def put(n, ix, v):
        da.setdefault(n, np.full(N, np.nan, "f4"))[ix] = v

    order = np.argsort(dn, kind="stable")
    st = np.searchsorted(dn[order], np.arange(nd + 1))
    for d in days:
        n = int((d - d0).astype(int))
        ix = order[st[n] : st[n + 1]]
        ix = ix[up[ix]]
        if len(ix) == 0:
            continue
        h = hr[ix]
        z = load_day("da", d, k)
        if z is not None:
            z, q = z
            hv = z["hs"]
            a = z["a"][q].astype("f4")
            hc = clear(sun(d.astype("M8[m]") + hv.astype(int) * 60 * M, lat, lon)[0])
            g = np.where(
                hc[:, None] > 15, a / np.maximum(hc, 15)[:, None], np.nan
            )  # sky clearness 0..~1.1
            hh = h
            C = g[:, :225].reshape(-1, 15, 15)
            O = g[:, 225:].reshape(-1, 27, 27)
            f = dict(
                k0=C[:, 7, 7],
                k3=C[:, 6:9, 6:9].mean((1, 2)),
                k15=C.mean((1, 2)),
                s15=C.std((1, 2)),
                kB=O.mean((1, 2)),
                sB=O.std((1, 2)),
                kN=O[:, 14:].mean((1, 2)),
                kS=O[:, :13].mean((1, 2)),
                kE=O[:, :, 14:].mean((1, 2)),
                kW=O[:, :, :13].mean((1, 2)),
                p1=np.percentile(np.nan_to_num(O.reshape(len(O), -1), nan=0), 10, axis=1),
                p9=np.percentile(np.nan_to_num(O.reshape(len(O), -1), nan=0), 90, axis=1),
            )
            bad = ~np.isfinite(f["k0"])
            K = np.einsum("hab,ia,jb->hij", np.nan_to_num(O), DCT, DCT).reshape(len(O), -1)[:, 1:]
            K[bad] = np.nan
            XD[ix] = interp(hv, K, hh)
            for n_, v in f.items():
                v = v.copy()
                v[bad] = np.nan
                put("h_" + n_, ix, interp(hv, v, hh))
            for l in (-1, 1):
                put(f"h_k3{l:+d}", ix, interp(hv, np.where(bad, np.nan, f["k3"]), hh + l))
                put(f"h_kB{l:+d}", ix, interp(hv, np.where(bad, np.nan, f["kB"]), hh + l))
            kd = np.nansum(a[:, 112]) / max(hc[np.isfinite(a[:, 112])].sum(), 1)
            put("h_day", ix, kd)
        z = load_day("cl", d, k)
        if z is not None:
            z, q = z
            hv = z["hs"]
            a = z["a"][:, q].astype("f4")
            for m, n_ in enumerate(CLN):
                w = a[m]
                put("c_" + n_, ix, interp(hv, w[:, 40], h))
                if m in (0, 1, 2, 3, 9):
                    put("c_" + n_ + "B", ix, interp(hv, w.mean(1), h))
            put("c_dsn", ix, np.nanmax(a[6, :, 40]) - a[6, 0, 40])
            put(
                "c_tmx",
                ix,
                np.nanmax(a[4, :, 40]) - 273.15 if np.isfinite(a[4, :, 40]).any() else np.nan,
            )
        z = load_day("ge", d, k)
        if z is not None:
            a = z[0]["a"][..., z[1]]
            b = np.clip(((h - 6) // 6).astype(int), 0, 3)
            hm = d.astype("M8[m]") + (np.arange(6 * 60, 30 * 60, 10) + 5) * M
            cc = clear(sun(hm, lat, lon)[0]).reshape(4, 36).mean(1)
            kk = a[0] / np.maximum(cc, 8)
            kk[:, cc < 8] = np.nan
            put("g_k", ix, kk[0][b])
            put("g_s", ix, kk[1][b])
            put("g_tc", ix, a[1, 0][b])
            put("g_ts", ix, a[1, 1][b])
            put("g_day", ix, np.nansum(a[0, 0]) / cc.sum() / 1.0)
            put("g_ds", ix, np.nansum(a[0, 1]) / cc.sum())
    F = dict(
        cz=cz,
        az=az,
        gc=gc / 1000,
        pc=pc / 1000,
        dsin=np.sin(2 * np.pi * doy / 365.25),
        dcos=np.cos(2 * np.pi * doy / 365.25),
        hr=hr,
        am=(az < np.pi).astype("f4"),
    )
    F = {a: np.asarray(b, "f4") for a, b in F.items()}
    F.update(da)
    if "h_k3" not in F:
        raise RuntimeError("no weather")
    F["c_dd"] = F["c_t2"] - F["c_dpt"]
    F["ph"] = (poa(F["h_k15"] * gc, cz, az, doy, geo) / 1000).astype("f4")
    F["pg"] = (poa(F["g_k"] * gc, cz, az, doy, geo) / 1000).astype("f4")
    # ---- the farm's own past, known at the day-ahead issue (17:00 UTC of d-1)
    pcu = np.where(up, pc, 0) / 1000
    ok = np.isfinite(y) & up
    Y = np.zeros((nd,), "f8")
    P = np.zeros(nd)
    PH = np.zeros(nd)
    YH = np.zeros(nd)
    hk = ok & np.isfinite(F["ph"])
    np.add.at(Y, dn[ok], y[ok])
    np.add.at(P, dn[ok], pcu[ok])
    np.add.at(PH, dn[hk], F["ph"][hk])
    np.add.at(YH, dn[hk], y[hk])
    dr = np.where(
        0.3 * np.maximum(pd.Series(np.bincount(dn, pcu, nd)).values, 1e-6) < P,
        Y / np.maximum(P, 1e-6),
        np.nan,
    )  # daily output per unit of clear-sky light
    ser = pd.Series(dr)
    gain = ser.shift(2).rolling(150, min_periods=10).quantile(0.9).values
    gain = np.where(np.isfinite(gain), gain, 0.75)
    G = gain[dn].astype("f4")
    F["r1"] = (ser.shift(2).values[dn] / G).astype("f4")
    for w in (3, 7, 30):
        F[f"r{w}"] = (ser.shift(2).rolling(w, min_periods=1).mean().values[dn] / G).astype("f4")
        a, b = (
            pd.Series(YH).shift(2).rolling(w, min_periods=1).sum(),
            pd.Series(PH).shift(2).rolling(w, min_periods=1).sum(),
        )
        F[f"q{w}"] = (np.where(b > 0.02 * w, a / np.maximum(b, 1e-6), np.nan)[dn] / G).astype("f4")
    hq = ((t - wd) / Q).astype(int)
    T = np.full((nd, 96 + 32), np.nan, "f4")
    PT = T.copy()
    T[dn, hq] = np.where(ok, y, np.nan)
    PT[dn, hq] = np.where(ok, F["ph"], np.nan)
    CT = np.full_like(T, np.nan)
    CT[dn, hq] = pcu
    m = (np.arange(128) * 15 < 17 * 60)[None] & np.isfinite(
        T
    )  # rows of the issue day whose quarter ended by 17:00
    TC, T = T, np.full_like(T, np.nan)
    T[dn, hq] = np.where(up, yl, np.nan)
    PT2 = PT
    PT = np.full_like(T, np.nan)
    PT[dn, hq] = np.where(up, F["ph"], np.nan)
    m = (np.arange(128) * 15 < 17 * 60 - 15)[None] & np.isfinite(T)
    a = np.where(m, T, 0).sum(1)
    b = np.where(m, CT, 0).sum(1)
    c = np.where(m & np.isfinite(PT), PT, 0).sum(1)
    a2 = np.where(m & np.isfinite(PT), T, 0).sum(1)

    def f(v):
        return np.concatenate([[np.nan], v[:-1]])

    F["m1"] = (f(np.where(b > 0.3, a / np.maximum(b, 1e-6), np.nan))[dn] / G).astype("f4")
    F["m2"] = (f(np.where(c > 0.3, a2 / np.maximum(c, 1e-6), np.nan))[dn] / G).astype("f4")
    T, PT = TC, PT2
    T2 = pd.DataFrame(T)
    P2 = pd.DataFrame(np.where(np.isfinite(T), PT, np.nan))
    C2 = pd.DataFrame(CT)
    F["l2"] = ((T2.shift(2) / C2.shift(2).clip(lower=0.02)).values[dn, hq] / G).astype("f4")

    def sm(X, w):
        return (
            X.shift(2)
            .rolling(w, min_periods=3)
            .sum()
            .T.rolling(3, center=True, min_periods=1)
            .sum()
            .T.values
        )

    P2f = P2.where(P2.notna() & T2.notna())
    T2f = T2.where(P2f.notna())
    b = sm(P2f, 30)
    F["lp"] = (np.where(b > 0.2, sm(T2f, 30) / np.maximum(b, 0.05), np.nan)[dn, hq] / G).astype(
        "f4"
    )
    # ---- intraday extras, issued at HH:15, target quarters HH+1:15 .. HH+2:00
    iss = (t - np.timedelta64(75, "m")).astype("M8[h]")
    lead = ((mid - iss) / M).astype("f4") - 15
    J = {}  # minutes from issue to the middle of the quarter

    def pj(n, ix, v):
        J.setdefault(n, np.full(N, np.nan, "f4"))[ix] = v

    i0 = ((iss - t[0].astype("M8[h]")) / H1).astype(int) * 4 + int(
        (t[0].astype("M8[h]") - t[0]) / Q
    )
    val = i0 >= 8
    lk = up & np.isfinite(yl)
    rr = np.where(lk & (pcu > 0.02), yl / np.maximum(pcu, 0.02), np.nan)

    def g(o):
        return np.where(
            val, rr[np.maximum(i0 - o, 0)], np.nan
        )  # o=0 is the quarter HH:00-HH:15, just finished

    L = np.stack([g(o) for o in range(8)])
    J["o0"] = L[0] / G
    J["o1"] = L[1] / G
    J["oh"] = np.nanmean(L[:4], 0) / G
    J["o2h"] = np.nanmean(L, 0) / G
    J["osd"] = np.nanstd(L, 0) / G
    J["odif"] = np.nanmean(L[:2], 0) / G - np.nanmean(L[4:6], 0) / G
    rk = np.where(np.isfinite(rr) & np.isfinite(F["ph"]), F["ph"] / np.maximum(pcu, 0.02), np.nan)
    LP = np.stack([np.where(val, rk[np.maximum(i0 - o, 0)], np.nan) for o in range(4)])
    J["oe"] = np.nanmean(L[:4], 0) / G - np.nanmean(LP, 0)
    lh = lk & np.isfinite(F["ph"])
    cy = np.cumsum(np.where(lh, yl, 0))
    cp = np.cumsum(np.where(lh, F["ph"], 0))
    ds = np.zeros(nd, int)
    u, fi = np.unique(dn, return_index=True)
    ds[u] = fi
    a = cy[np.maximum(i0, 0)] - cy[ds[dn]]
    b = cp[np.maximum(i0, 0)] - cp[ds[dn]]
    J["otd"] = (
        np.where(val & (b > 0.1) & (i0 > ds[dn]), a / np.maximum(b, 1e-6), np.nan) / G
    ).astype("f4")
    J["lead"] = lead
    hist = {}  # cloud-free background per pixel and issue hour, from earlier days only
    for d in days:
        n = int((d - d0).astype(int))
        ix = order[st[n] : st[n + 1]]
        ix = ix[up[ix]]
        if len(ix) == 0:
            continue
        ih = ((iss[ix] - d) / H1).astype(int)
        z = load_day("id", d, k)
        if z is not None:
            z, q = z
            hs = {int(h): n for n, h in enumerate(z["hs"])}
            a = z["a"][q].astype("f4")
            for h in np.unique(ih):
                if h not in hs:
                    continue
                s_ = ix[ih == h]
                e0 = d.astype("M8[s]") + (h * 60 + 75 + np.array([7.5, 52.5])) * np.timedelta64(
                    60, "s"
                )
                cg = clear(sun(e0, lat, lon)[0])
                g_ = a[hs[h]] / np.maximum(cg, 10)[:, None]
                g_[cg < 10] = np.nan
                w = np.clip((lead[s_] - 67.5) / 45, 0, 1)[:, None]
                g0_, g1_ = (
                    (g_[0], g_[1])
                    if np.isfinite(g_).all()
                    else ((g_[0], g_[0]) if np.isfinite(g_[0]).all() else (g_[1], g_[1]))
                )
                v = g0_ * (1 - w) + g1_ * w
                pj("i_k0", s_, v[:, 112])
                pj("i_k3", s_, v[:, :225].reshape(-1, 15, 15)[:, 6:9, 6:9].mean((1, 2)))
                pj("i_k15", s_, v[:, :225].mean(1))
                pj("i_kB", s_, v[:, 225:].mean(1))
                pj("i_sB", s_, v[:, 225:].std(1))
                pj("i_s15", s_, v[:, :225].std(1))
        z = load_day("sa", d, k)
        if z is not None:
            z, q = z
            hs = {int(h): n for n, h in enumerate(z["hs"])}
            A = z["a"][q].astype("f4")
            A[A == 255] = np.nan
            FL = z["f"][q]
            CC = z["c"][q].astype("f4")
            CC[CC == 255] = np.nan
            for h in np.unique(ih):
                if h not in hs:
                    continue
                n_ = hs[h]
                s_ = ix[ih == h]
                cs = max(float(sun(d.astype("M8[m]") + (h * 60 + 6) * M, lat, lon)[0]), 0)
                blue = A[n_, 0] / 200
                nir = A[n_, 1] / 200
                bt = A[n_, 2] / 2 + 190
                ld = lead[s_] + 9
                R_ = blue / max(cs, 0.08) if cs > 0.05 else np.full(4096, np.nan)
                hb = hist.setdefault(int(h), [])
                bg = pct(np.stack(hb), 15) if len(hb) >= 5 else np.full(4096, 0.13)
                if np.isfinite(R_).mean() > 0.9:
                    hb.append(R_.astype("f4"))
                    hb[:] = hb[-25:]
                ci = np.clip((R_ - bg) / np.maximum(0.95 - bg, 0.2), -0.2, 1.3).reshape(64, 64)
                bt = bt.reshape(64, 64)
                ni = (nir / max(cs, 0.08)).reshape(64, 64)
                if cs <= 0.05:
                    ni = ni * np.nan

                def box(X, y_, x_, r):  # mean over a (2r+1) block centred at fractional pixel
                    yy = np.clip(np.round(y_).astype(int), r, 63 - r)
                    xx = np.clip(np.round(x_).astype(int), r, 63 - r)
                    o = 0
                    for a_ in range(-r, r + 1):
                        for b_ in range(-r, r + 1):
                            o = o + X[yy + a_, xx + b_]
                    return o / (2 * r + 1) ** 2

                e = np.ones(len(s_))
                c0 = 31.5
                pj("s_c1", s_, box(ci, c0 * e, c0 * e, 1))
                pj("s_c4", s_, box(ci, c0 * e, c0 * e, 4))
                pj("s_cB", s_, np.nanmean(ci) if np.isfinite(ci).any() else np.nan)
                pj("s_b1", s_, box(bt, c0 * e, c0 * e, 1))
                pj("s_b4", s_, box(bt, c0 * e, c0 * e, 4))
                pj("s_n1", s_, box(ni, c0 * e, c0 * e, 1))
                pj("s_r1", s_, box(R_.reshape(64, 64), c0 * e, c0 * e, 1))
                pj(
                    "s_sd",
                    s_,
                    np.nanstd(ci[24:40, 24:40]) if np.isfinite(ci[24:40, 24:40]).any() else np.nan,
                )
                vs = []
                for m_, nm in ((0, "b"), (1, "r")):
                    dy, dx, mn, qu = FL[n_, m_]
                    if np.isfinite(dy) and mn > 0:
                        vs.append((nm, dy / mn / 2, dx / mn / 2, qu))  # 4 km pixels per minute
                u7, v7 = F["c_u7"][s_].mean(), F["c_v7"][s_].mean()
                np.deg2rad(lon + 97.5) * np.sin(np.deg2rad(38.5))
                if np.isfinite(u7):
                    vs.append(("w", -v7 * 60 / 4600.0, u7 * 60 / 4000.0, np.nan))
                for nm, vy, vx, qu in vs:
                    yy, xx = c0 - vy * ld, c0 - vx * ld
                    far = np.maximum(np.abs(yy - c0), np.abs(xx - c0))
                    pj("a_c1" + nm, s_, np.where(far < 34, box(ci, yy, xx, 1), np.nan))
                    pj("a_c3" + nm, s_, np.where(far < 36, box(ci, yy, xx, 3), np.nan))
                    pj("a_b3" + nm, s_, np.where(far < 36, box(bt, yy, xx, 3), np.nan))
                    if nm != "w":
                        pj("a_v" + nm, s_, np.hypot(vy, vx) * 60)
                        pj("a_q" + nm, s_, qu)
                        pj("a_h" + nm, s_, box(ci, c0 - vy * ld / 2, c0 - vx * ld / 2, 2))
    names = list(F)
    X = np.stack([np.asarray(F[n], "f4") for n in names], 1)
    nj = list(J)
    XJ = np.stack([np.asarray(J[n], "f4") for n in nj], 1)
    use = up & np.isfinite(F["h_k3"]) & (t >= first)
    return dict(
        t=t[use],
        y=y[use],
        live=yl[use],
        flag=fl[use],
        G=G[use],
        pc=pcu[use].astype("f4"),
        X=X[use],
        names=np.array(names),
        XJ=XJ[use],
        nj=np.array(nj),
        XD=XD[use],
        site=np.full(use.sum(), i),
    )


if __name__ == "__main__":
    import warnings

    warnings.filterwarnings("ignore")
    i = int(sys.argv[1])
    se = len(sys.argv) > 2 and sys.argv[2] == "sealed"
    r = build(i, se)
    o = (SEALED if se else HOME) + "/feat/"
    os.makedirs(o, exist_ok=True)
    np.savez(o + f"{i}.npz", **r)
    print(
        i,
        "rows",
        len(r["t"]),
        "inputs",
        r["X"].shape[1],
        r["XJ"].shape[1],
        ""
        if se
        else (str(r["t"][0]), str(r["t"][-1]), "with output", int(np.isfinite(r["y"]).sum())),
    )
