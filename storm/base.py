"""Prices, clocks, the seasonal shape of wildness, and what a forecast may know. Bar m covers (m, m+1]; its close is the price at m+1."""

import os, functools
import numpy as np, pandas as pd
from numba import njit
import calendar_us as cal

DATA = os.environ.get("STORM_DATA") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "storm-data")
CRYPTO = ("BTC", "ETH", "SOL", "XRP", "HYPE")
STOCK = ("SPY", "QQQ", "NVDA", "TSLA", "AAPL", "GOOGL")
METAL = ("XAU", "PAXG", "CL")
# contest settings: minutes ahead, step, and the minutes between the last bar a forecaster can hold and the start (synth-lib: issuance lead + one bar)
FMT = {"1h": dict(steps=60, inc=1, lag=2, length=3600), "24h": dict(steps=288, inc=5, lag=3, length=86400)}


def minute(t):
    return int(pd.Timestamp(t).timestamp() // 60)


def stamp(m):
    return pd.Timestamp(int(m) * 60, unit="s", tz="UTC")


class Px:
    """one asset's minutes on a gap-free grid; missing minutes stay missing"""

    def __init__(self, asset, end=None, extra=None):
        d = np.load(f"{DATA}/px/{asset}.npz")
        X = d["X"]
        t0 = int(d["t0"])
        if extra is not None and len(extra[1]):
            t, x = extra
            n = max(len(X), int(t.max()) - t0 + 1)
            if n > len(X):
                X = np.concatenate([X, np.full((n - len(X), 8), np.nan)])
            X[t - t0] = x
        if end is not None:
            X = X[: max(0, end - t0)]
        self.asset, self.t0, self.n = asset, t0, len(X)
        self.o, self.h, self.l, self.c = X[:, 0], X[:, 1], X[:, 2], X[:, 3]
        self.qv, self.cnt, self.v, self.tbv = X[:, 5], X[:, 6], X[:, 4], X[:, 7]
        with np.errstate(all="ignore"):
            lc = np.log(self.c)
            self.r = np.diff(lc, prepend=np.nan)
            hh, ll = np.fmax(self.h, np.r_[np.nan, self.c[:-1]]), np.fmin(self.l, np.r_[np.nan, self.c[:-1]])
            self.pk = np.log(hh / ll) ** 2 / (4 * np.log(2))
        self.m = t0 + np.arange(self.n)

    def cols(self, m):
        return m - self.t0


def sec_load(asset, t0, n):
    """per-minute summaries of 1-second bars on the asset's grid (missing before they start)"""
    import glob

    out = np.full((n, 9), np.nan, "f4")
    for f in sorted(glob.glob(f"{DATA}/px/sec/{asset}-*.npz")):
        d = np.load(f)
        a = int(d["t0"]) - t0
        X = d["X"]
        i0, i1 = max(a, 0), min(a + len(X), n)
        if i1 > i0:
            out[i0:i1] = X[i0 - a : i1 - a]
    return out


# ---------------------------------------------------------------- clocks
@functools.lru_cache(8)
def _clock(m0, n, stock):
    m = m0 + np.arange(n)
    ny = cal.ny_minutes(m)
    day = ny // 1440
    mod = ny % 1440
    dow = (day + 3) % 7
    if stock:
        cl, _ = cal.closed_days()
        dow = np.where(np.isin(day, cl), 5, dow)
    return m, dow.astype("i2"), mod.astype("i2"), ((m // 1440 + 3) % 7).astype("i2"), (m % 1440).astype("i2")


def session(asset, dow, mod):
    """0 US day, 1 US shoulder or Europe, 2 night, 3 weekend"""
    wk = dow < 5
    s = np.full(len(dow), 2, "i2")
    if asset in STOCK:
        s[wk & (mod >= 570) & (mod < 960)] = 0
        s[wk & (((mod >= 240) & (mod < 570)) | ((mod >= 960) & (mod < 1200)))] = 1
        s[((dow == 4) & (mod >= 1200)) | (dow == 5) | ((dow == 6) & (mod < 1200))] = 3
    elif asset in METAL and asset != "PAXG":
        s[wk & (mod >= 480) & (mod < 1020)] = 0
        s[wk & (mod >= 180) & (mod < 480)] = 1
        s[((dow == 4) & (mod >= 1020)) | (dow == 5) | ((dow == 6) & (mod < 1080))] = 3
    else:
        s[wk & (mod >= 480) & (mod < 1020)] = 0
        s[wk & (mod >= 180) & (mod < 480)] = 1
        s[dow >= 5] = 3
    return s


@njit(cache=True)
def ewma(x, hl):
    """trailing average with half-life hl, missing values skipped"""
    k = 0.5 ** (1.0 / hl)
    a = 0.0
    w = 0.0
    o = np.empty(len(x))
    for i in range(len(x)):
        a *= k
        w *= k
        if x[i] == x[i]:
            a += x[i]
            w += 1.0
        o[i] = a / w if w > 1e-6 else np.nan
    return o


def smooth(x, w, k):
    """circular triangular smoother with weights"""
    q = np.r_[np.arange(1, k + 1), np.arange(k - 1, 0, -1)].astype(float)
    L = len(q) // 2
    f = lambda z: np.convolve(np.r_[z[-L:], z, z[:L]], q, "valid")
    return f(x * w) / np.maximum(f(w), 1e-12)


EDGE = {"FOMC": [0, 1, 2, 5, 10, 20, 30, 35, 45, 60, 90, 150]}
EDGE0 = [0, 1, 2, 3, 5, 10, 15, 30, 60, 90]
EDGE["EARN"] = [0, 5, 15, 30, 60, 120, 240]


class Season:
    """E|minute return| by New York time of week and by scheduled news, learned only from bars before `cut`"""

    def __init__(self, px, cut, days=540, pool=None):
        self.asset = px.asset
        i1 = min(px.cols(cut), px.n)
        i0 = max(0, i1 - days * 1440)
        m, dow, mod, ud, um = _clock(px.t0, px.n, px.asset in STOCK)
        m, dow, mod = m[i0:i1], dow[i0:i1], mod[i0:i1]
        a = np.abs(px.r[i0:i1])
        a[~np.isfinite(a)] = np.nan
        ev = self._ev(m, None)
        quiet = ev == 1
        lev = pd.Series(np.where(quiet, a, np.nan)).rolling(1440 * 7, center=True, min_periods=1440).mean().to_numpy()  # inside the fit window only
        cap = np.nanpercentile(a / lev, 99.97)
        x = np.minimum(a / lev, cap)
        ok = np.isfinite(x) & quiet
        age = (i1 - i0 - np.arange(i1 - i0)) / 1440.0
        wt = np.where(ok, 0.5 ** (age / 270.0), 0.0)
        x = np.where(ok, x, 0.0)
        P = np.ones((7, 1440))
        grp = [(0, 1, 2, 3, 4), (5,), (6,)]
        for g in grp:
            s = np.isin(dow, g)
            W = np.bincount(mod[s], wt[s], 1440)
            Y = np.bincount(mod[s], (wt * x)[s], 1440) / np.maximum(W, 1e-9)
            base = smooth(Y, W, 8 if g[0] == 0 else 20)
            ra = Y / np.maximum(base, 1e-9)
            # minute-of-hour habit, then the minute itself, each kept only as far as the data support it
            W2 = np.bincount(mod[s], (wt**2)[s], 1440)
            neff = W**2 / np.maximum(W2, 1e-9)
            se2 = 1.3 / np.maximum(neff, 1)
            hr = np.array([np.average(ra[k::60], weights=W[k::60] + 1e-9) for k in range(60)])
            hr /= hr.mean()
            res = ra / hr[np.arange(1440) % 60] - 1
            tau2 = max(np.average(res**2 - se2, weights=np.minimum(neff, 50)), 1e-5)
            big = np.abs(res) > 3.5 * np.sqrt(se2)
            sh = np.where(big, res**2 / (res**2 + se2), tau2 / (tau2 + se2) * 0.6)
            prof = base * hr[np.arange(1440) % 60] * (1 + sh * res)
            for d in g:
                P[d] = prof
        # each weekday's own slow shape (hour level), shrunk
        for d in range(5):
            s = dow == d
            W = np.bincount(mod[s] // 60, wt[s], 24)
            W2 = np.bincount(mod[s] // 60, (wt**2)[s], 24)
            ex = np.bincount(mod[s] // 60, (wt * P[0][mod])[s], 24)
            q = np.bincount(mod[s] // 60, (wt * x)[s], 24) / np.maximum(ex, 1e-9) - 1
            n = W**2 / np.maximum(W2, 1e-9) / 60
            se2 = 0.35 / np.maximum(n, 1)
            q = smooth(q, np.ones(24), 2) * (0.06**2 / (0.06**2 + se2 / 2))
            P[d] = P[d] * (1 + np.interp(np.arange(1440) / 60 - 0.5, np.arange(-1, 25), np.r_[q[-1], q, q[0]]))
        P = np.maximum(P, 0.1 * P.mean())
        P /= P.mean()
        self.P = P
        # scheduled news: how many times the usual size, by minutes since the release
        self.E = {}
        e = cal.events(px.asset)
        z = np.where(np.isfinite(a) & np.isfinite(lev), a / np.where(lev > 0, lev, np.nan) / P[dow, mod], np.nan)
        al = pd.Series(px.r[i0:i1]).abs()
        near = ewma(np.where(quiet, z, np.nan), 90.0)
        for k, t in e.items():
            t = t[(t >= m[0] + 1500) & (t + EDGE.get(k, EDGE0)[-1] < m[-1])] if len(m) else t[:0]
            ed = EDGE.get(k, EDGE0)
            mu = []
            for lo, hi in zip(ed[:-1], ed[1:]):
                v = np.array([np.nanmean(z[i + lo : i + hi]) / near[i - 1] for i in t - m[0]]) if len(t) else np.array([])
                v = v[np.isfinite(v)]
                lv = np.log(np.maximum(v, 0.05))
                n = len(v)
                g = np.exp(lv.mean() + 0.5 * min(lv.var(), 1.0)) if n else 1.0  # CRPS wants the average size
                mu.append(1 + (g - 1) * n / (n + 4.0) if n else 1.0)
            self.E[k] = (np.array(ed), np.maximum(np.array(mu), 1.0))
        self.ev = e
        q = np.abs(px.r[i0:i1]) / self.scale(m)
        self.cap = float(40 * np.nanmean(np.where(np.isfinite(q), q, np.nan)))  # largest move counted in full, from the fit window only

    def _ev(self, m, table):
        """news factor of each minute (table None: 2 where any news window is open)"""
        out = np.ones(len(m))
        e = cal.events(self.asset)
        for k, t in e.items():
            ed = np.array(EDGE.get(k, EDGE0))
            i = np.searchsorted(t, m, "right") - 1
            s = np.where(i >= 0, m - t[np.maximum(i, 0)], -1)
            b = np.searchsorted(ed, s, "right") - 1
            ok = (s >= 0) & (b < len(ed) - 1)
            out[ok] = np.maximum(out[ok], 2.0 if table is None else table[k][1][b[ok]])
        return out

    def scale(self, m):
        """expected |return| of minutes m relative to the asset's own average"""
        ny = cal.ny_minutes(m)
        day = ny // 1440
        mod = ny % 1440
        dow = (day + 3) % 7
        s = np.ones(len(m))
        if self.asset in STOCK:
            cl, ea = cal.closed_days()
            dow = np.where(np.isin(day, cl), 5, dow)
            s = np.where(np.isin(day, ea) & (mod >= 795) & (dow < 5), 0.4, 1.0)
        return self.P[dow, mod] * self._ev(m, self.E) * s

    def ses(self, m):
        ny = cal.ny_minutes(m)
        day = ny // 1440
        dow = (day + 3) % 7
        if self.asset in STOCK:
            dow = np.where(np.isin(day, cal.closed_days()[0]), 5, dow)
        return session(self.asset, dow.astype("i2"), (ny % 1440).astype("i2"))
