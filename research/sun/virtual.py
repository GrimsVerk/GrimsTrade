"""Virtual farms: satellite pictures turned into thousands of practice farms around every place.

1. eye:   from picture to output. Learned where a real farm stands under the picture.
2. The eye looks at 17 spots around each place, every hour, and so gives a made-up output for 17 virtual farms.
3. far:   day-ahead weather run -> output of a virtual farm.   near: last picture, cloud motion and newest run -> output 1 and 2 hours on.
Both learn from hundreds of thousands of virtual hours instead of the few farm hours, and hand their forecast for the
real spot to the final models. Everything is refitted at each fold from older days only.

virtual.py x PLACE       inputs from the weather files  -> virtx/PLACE.npz
virtual.py fit           -> FEAT/../virt/PLACE.npz"""

import os
import sys
import time

import lightgbm as lgb
import numpy as np
from scipy.ndimage import map_coordinates, uniform_filter

import feat
from core import FEAT, FOLDS
from feat import D1, M, clear, load_day
from loc import HOME, LOC, SITE, ij, sun
from sat import pix

XD = HOME + "/virtx/"
VD = os.path.join(FEAT, "..", "virt") + "/"
H0, H9 = 9, 29  # valid hours kept, UTC of the solar day
E_ = np.array([0, *np.repeat([-54, -18, 18, 54], 4)])  # km east and north of the farm
N_ = np.array([0, *np.tile([-54, -18, 18, 54], 4)])


def spots(
    k,
):  # rows, columns of the 17 spots on the 27x27 weather map, the 9x9 cloud map, the 64x64 picture
    la, lo = LOC[k][:2]
    a = la + N_ / 111.2
    b = lo + E_ / (111.3 * np.cos(np.deg2rad(la)))
    i, j = ij(a, b)
    i0, j0 = ij(la, lo)
    hr = np.stack([13 + (i - i0) / 3, 13 + (j - j0) / 3])
    cl = np.clip(np.round(np.stack([4 + (i - i0) / 3, 4 + (j - j0) / 3])).astype(int), 0, 8)
    p = np.array([_pix(x, y) for x, y in zip(a, b, strict=True)]) - np.array(_pix(la, lo))
    return hr, cl[0] * 9 + cl[1], 31.75 + p.T / 2


def _pix(la, lo):
    LOC["_"] = (la, lo)
    r = pix("_", "C13")
    del LOC["_"]
    return r


def look(A, p, o=0):  # value of map A at points p (2 x n), nan outside
    return map_coordinates(A, p, order=o, cval=np.nan, mode="constant")


def smooth(A, s):
    b = np.isnan(A)
    if b.all():
        return A
    if b.any():
        A = np.where(b, np.nanmean(A), A)
    return uniform_filter(A, s, mode="nearest")


SAT = ["ci1", "R1", "ni1", "bt1", "ci3", "bt4", "sd"]
FAR = ["k1", "k3", "k9", "kB", "sB", "kE", "kW", "km", "kp", "g_k", "g_s", "g_tc", "g_ts"]
CLV = list(range(12))  # all cloud, temperature, snow, sight, rain and wind fields
NEAR = [f"{m}{v}" for v in "brw" for m in ("c1", "c3", "b3")] + ["i1", "i3", "iB"]


def extract(k):
    """everything about one place, per day, hour and spot"""
    la, lo = LOC[k][:2]
    hr, cs, sp = spots(k)
    days = np.arange(np.datetime64(LOC[k][2]) + D1, np.datetime64(LOC[k][3]) + D1)
    days = np.array(
        [d for d in days if os.path.exists(f"{feat.W}da/{str(d).replace('-', '')}.npz")]
    )
    nh = H9 - H0
    S = np.full((len(days), nh, 17, len(SAT)), np.nan, "f4")
    F = np.full((len(days), nh, 17, len(FAR) + len(CLV)), np.nan, "f4")
    Z = np.full((len(days), nh, 17, 2, len(NEAR)), np.nan, "f4")
    Q = np.full((len(days), nh, 4), np.nan, "f4")  # speed and quality of both cloud motions
    hist = {}
    for n, d in enumerate(days):
        hm = d.astype("M8[m]")
        z = load_day("da", d, k)
        if z is not None:
            z, q = z
            hv = z["hs"].astype(int)
            hc = clear(sun(hm + hv * 60 * M, la, lo)[0])
            g = np.where(
                hc[:, None] > 15, z["a"][q].astype("f4") / np.maximum(hc, 15)[:, None], np.nan
            )
            o = np.full((nh, 17, 9), np.nan, "f4")
            for m, h in enumerate(hv):
                if not H0 <= h < H9 or not np.isfinite(g[m]).all():
                    continue
                w = g[m, 225:].reshape(27, 27)
                b1, b3, b9 = w, uniform_filter(w, 3), uniform_filter(w, 9)
                v = [look(b, hr, 1) for b in (b1, b3, b9)]
                o[h - H0, :, 0], o[h - H0, :, 1], o[h - H0, :, 2] = v
                o[h - H0, :, 3] = w.mean()
                o[h - H0, :, 4] = w.std()
                o[h - H0, :, 5] = look(b3, hr + np.array([[0], [4]]), 1)
                o[h - H0, :, 6] = look(b3, hr - np.array([[0], [4]]), 1)
            o[1:, :, 7] = o[:-1, :, 1]
            o[:-1, :, 8] = o[1:, :, 1]
            F[n, ..., :9] = o
        z = load_day("cl", d, k)
        u7 = v7 = np.full(nh, np.nan)
        if z is not None:
            z, q = z
            hv = z["hs"].astype(int)
            u = (hv >= H0) & (hv < H9)
            a = z["a"][:, q].astype("f4")
            F[n, hv[u] - H0, :, 13:] = np.moveaxis(a[:, u][:, :, cs], 0, -1)
            u7, v7 = u7.copy(), v7.copy()
            u7[hv[u] - H0] = a[10][u].mean(1)
            v7[hv[u] - H0] = a[11][u].mean(1)
        z = load_day("ge", d, k)
        if z is not None:
            a = z[0]["a"][..., z[1]]
            x = d.astype("M8[m]") + (np.arange(6 * 60, 30 * 60, 10) + 5) * M
            cc = clear(sun(x, la, lo)[0]).reshape(4, 36).mean(1)
            kk = np.where(cc > 8, a[0] / np.maximum(cc, 8), np.nan)
            b = np.clip((np.arange(H0, H9) - 6) // 6, 0, 3)
            F[n, ..., 9:13] = np.stack([kk[0][b], kk[1][b], a[1, 0][b], a[1, 1][b]], 1)[:, None]
        z = load_day("id", d, k)
        if z is not None:
            z, q = z
            for m, h in enumerate(z["hs"].astype(int)):
                if not H0 <= h < H9:
                    continue
                for l, mi in ((0, 82.5), (1, 127.5)):
                    w = z["a"][q][m, l].astype("f4")
                    c = clear(sun(np.array([hm + int(h * 60 + mi) * M]), la, lo)[0])[0]
                    if c < 15 or not np.isfinite(w).all():
                        continue
                    w = w[225:].reshape(27, 27) / c
                    Z[n, h - H0, :, l, 9] = look(w, hr, 1)
                    Z[n, h - H0, :, l, 10] = look(uniform_filter(w, 3), hr, 1)
                    Z[n, h - H0, :, l, 11] = w.mean()
        z = load_day("sa", d, k)
        if z is None:
            continue
        z, q = z
        A = z["a"][q].astype("f4")
        A[A == 255] = np.nan
        for m, h in enumerate(z["hs"].astype(int)):
            if not H0 <= h < H9 or np.isnan(A[m, 2]).all():
                continue
            c = max(float(sun(hm + (h * 60 + 6) * M, la, lo)[0]), 0)
            bt = (A[m, 2] / 2 + 190).reshape(64, 64)
            ci = np.full((64, 64), np.nan, "f4")
            R = ni = ci
            if c > 0.05:
                r = A[m, 0] / 200 / max(c, 0.08)
                hb = hist.setdefault(int(h), [])
                bg = (
                    np.percentile(np.stack(hb), 15, axis=0) if len(hb) >= 5 else np.full(4096, 0.13)
                )
                if np.isfinite(r).all():
                    hb.append(r)
                    hb[:] = hb[-25:]
                ci = np.clip((r - bg) / np.maximum(0.95 - bg, 0.2), -0.2, 1.3).reshape(64, 64)
                R = r.reshape(64, 64)
                ni = (A[m, 1] / 200 / max(c, 0.08)).reshape(64, 64)
            c3, c7, b3, b7 = smooth(ci, 3), smooth(ci, 7), smooth(bt, 3), smooth(bt, 7)
            o = S[n, h - H0]
            o[:, 0], o[:, 1], o[:, 2] = (
                look(c3, sp),
                look(smooth(R, 3), sp),
                look(smooth(ni, 3), sp),
            )
            o[:, 3], o[:, 4], o[:, 5] = look(b3, sp), look(c7, sp), look(b7, sp)
            o[:, 6] = look(np.sqrt(np.maximum(smooth(ci * ci, 7) - c7 * c7, 0)), sp)
            V = []
            for l in (0, 1):
                dy, dx, mn, qu = z["f"][q][m, l]
                ok = np.isfinite(dy) and mn > 0
                V.append((dy / mn / 2, dx / mn / 2) if ok else None)
                if ok:
                    Q[n, h - H0, l] = np.hypot(dy, dx) / mn * 30
                    Q[n, h - H0, 2 + l] = qu
            w = (-v7[h - H0] * 60 / 4600, u7[h - H0] * 60 / 4000)
            V.append(w if np.isfinite(w[0]) else None)
            for i, v in enumerate(V):
                if v is None:
                    continue
                for l in (0, 1):
                    s = sp - np.array(v)[:, None] * 60 * (l + 1)
                    for e, mp in enumerate((c3, c7, b7)):
                        Z[n, h - H0, :, l, 3 * i + e] = look(mp, s)
    t = days[:, None].astype("M8[m]") + np.arange(H0, H9) * 60 * M + 6 * M
    cz, az = sun(t.ravel(), la, lo)
    os.makedirs(XD, exist_ok=True)
    np.savez(
        XD + k + ".tmp.npz",
        days=days, S=S, F=F, Z=Z, Q=Q, cz=cz.reshape(t.shape).astype("f4"), az=az.reshape(t.shape).astype("f4"),
    )  # fmt: skip
    os.replace(XD + k + ".tmp.npz", XD + k + ".npz")
    print(k, len(days), "days; hours with a picture", int(np.isfinite(S[:, :, 0, 3]).sum()))


def tree(X, y, n=150, leaves=63, w=None, obj="l1", mind=300, seed=0):
    P = dict(
        objective=obj, learning_rate=0.08, num_leaves=leaves, min_data_in_leaf=mind, feature_fraction=0.5,
        bagging_fraction=0.5, bagging_freq=1, lambda_l2=5, verbose=-1, num_threads=1, max_bin=63, seed=seed,
    )  # fmt: skip
    return lgb.train(P, lgb.Dataset(X, y, weight=w), n)


class Place:
    def __init__(s, k):
        z = np.load(XD + k + ".npz")
        s.k = k
        for q in z.files:
            setattr(s, q, z[q])
        nd, nh = s.cz.shape
        s.shape = (nd, nh, 17)
        doy = (s.days - s.days.astype("M8[Y]")).astype(int)
        base = [s.cz, s.az, np.arange(H0, H9)[None] + LOC[k][1] / 15 + np.zeros((nd, 1))]
        base += [np.repeat(f(2 * np.pi * doy / 365.25)[:, None], nh, 1) for f in (np.sin, np.cos)]
        base += [np.full((nd, nh), LOC[k][0]), np.full((nd, nh), LOC[k][1])]
        s.B = np.repeat(np.stack(base, -1)[:, :, None].astype("f4"), 17, 2)
        s.dd = np.repeat(s.days[:, None], nh, 1)

    def eye(s):
        return np.concatenate([s.S, s.B[..., [0, 3, 4]], s.F[..., [13 + 4, 13 + 6, 13 + 7]]], -1)

    def far(s):
        return np.concatenate([s.F, s.B], -1)

    def near(s, l):  # inputs at the hour of issue, for one or two hours later
        o = np.concatenate(
            [s.S, s.Z[:, :, :, l], np.repeat(s.Q[:, :, None], 17, 2), np.full((*s.shape, 1), l), s.B], -1
        ).astype("f4")  # fmt: skip
        f = np.full((*s.shape, 6), np.nan, "f4")  # day-ahead run at the target hour
        f[:, : -(l + 1)] = s.F[:, (l + 1) :][..., [0, 1, 2, 3, 13, 14]]
        cz = np.full((*s.shape, 1), np.nan, "f4")
        cz[:, : -(l + 1)] = s.B[:, (l + 1) :, :, :1]
        return np.concatenate([o, f, cz], -1)


def real(
    k, P
):  # what the farms at a place made during the quarter hour of each picture, relative to clear sky
    o = []
    for i, p in SITE.items():
        f = f"{FEAT}/{i}.npz"
        if p != k or not os.path.exists(f):
            continue
        z = np.load(f)
        t = z["t"]
        q = np.isfinite(z["y"]) & (z["pc"] > 0.08) & ((t - t.astype("M8[h]")).astype(int) == 0)
        t = t[q]
        d = feat.wday(t)
        n = np.searchsorted(P.days, d)
        h = ((t - d) / np.timedelta64(60, "m")).astype(int) - H0
        g = (n < len(P.days)) & (h >= 0) & (h < H9 - H0)
        g[g] &= P.days[n[g]] == d[g]
        o.append((n[g], h[g], np.clip(z["y"][q] / z["pc"][q] / z["G"][q], 0, 1.5)[g]))
    return [np.concatenate(x) for x in zip(*o, strict=True)] if o else None


def fit(cap=500000):
    t0 = time.time()
    PL = [Place(f[:-4]) for f in sorted(os.listdir(XD)) if f.endswith(".npz") and "tmp" not in f]
    E = [p.eye() for p in PL]
    A = [p.far() for p in PL]
    N = [[p.near(l) for l in (0, 1)] for p in PL]
    re = [real(p.k, p) for p in PL]
    out = [
        dict(far=np.full(p.shape[:2], np.nan, "f4"), near=np.full((*p.shape[:2], 2), np.nan, "f4"), now=np.full(p.shape[:2], np.nan, "f4"))
        for p in PL
    ]  # fmt: skip
    last = max(p.days[-1] for p in PL)
    lo = np.datetime64("2018-07-01")
    first = np.arange(lo, FOLDS[0], np.timedelta64(7, "D"))
    J = []  # (test from, test to, blocks of days that may be learned from)
    for w in range(
        5
    ):  # before the first refit: leave out every fifth week in turn, all of it older than any test
        J.append(("w", w))
    J += [("f", f) for f in range(len(FOLDS) - 1) if FOLDS[f] <= last]
    r = np.random.default_rng(0)
    for kind, f in J:

        def use(d, train):
            if kind == "w":
                w = (d - lo).astype(int) // 7 % 5
                return (d < FOLDS[0]) & ((w != f) if train else (w == f))  # noqa: B023
            return d < FOLDS[f] - 2 * D1 if train else (d >= FOLDS[f]) & (d < FOLDS[f + 1])  # noqa: B023

        X, y = [], []
        for p, e, q in zip(PL, E, re, strict=True):
            if q is not None:
                n, h, v = q
                g = use(p.days[n], True) & np.isfinite(p.S[n, h, 0, 0])
                X.append(e[n[g], h[g], 0])
                y.append(v[g])
        X, y = np.concatenate(X), np.concatenate(y)
        if len(y) < 1500:
            continue
        eye = tree(X, y, 120, 31, obj="l2", mind=60)
        XA, YA, XN, YN = [], [], [], []
        Y = []
        for p, e in zip(
            PL, E, strict=True
        ):  # the eye looks at every spot and hour it may learn from, and at the test hours of the farm
            ok = np.isfinite(e[..., 0]) & (p.cz[..., None] > 0.08)
            v = np.full(p.shape, np.nan, "f4")
            tr = ok & use(p.dd, True)[..., None]
            tr &= r.random(p.shape) < 0.75
            te = ok & use(p.dd, False)[..., None]
            te[..., 1:] = False
            u = tr | te
            if u.any():
                v[u] = eye.predict(e[u])
            Y.append((v, tr, te))
        tot = sum(int(b.sum()) for _, b, _ in Y)
        pr = min(1.0, cap / max(tot, 1))
        for i, (p, (v, tr, _)) in enumerate(zip(PL, Y, strict=True)):
            g = tr & (r.random(p.shape) < pr) & np.isfinite(p.F[..., 1])
            XA.append(A[i][g])
            YA.append(v[g])
            for l in (0, 1):
                t = np.full(p.shape, np.nan, "f4")
                t[:, : -(l + 1)] = np.where(tr, v, np.nan)[:, (l + 1) :]
                g = np.isfinite(t) & (r.random(p.shape) < pr * 0.6) & np.isfinite(p.S[..., 3])
                XN.append(N[i][l][g])
                YN.append(t[g])
        far = tree(np.concatenate(XA), np.concatenate(YA), 200, 127)
        near = (
            tree(np.concatenate(XN), np.concatenate(YN), 200, 127)
            if sum(map(len, YN)) > 5000
            else None
        )
        n1 = sum(map(len, YA))
        del XA, XN
        for i, p in enumerate(PL):
            s = use(p.dd, False)
            if not s.any():
                continue
            g = s & np.isfinite(p.F[:, :, 0, 1]) & (p.cz > 0.02)
            if g.any():
                out[i]["far"][g] = far.predict(A[i][g][:, 0])
            g = s & np.isfinite(p.S[:, :, 0, 3])
            if near is not None and g.any():
                for l in (0, 1):
                    out[i]["near"][g, l] = near.predict(N[i][l][g][:, 0])
            v, _, te = Y[i]
            out[i]["now"][te[..., 0]] = v[..., 0][te[..., 0]]
        print(
            kind,
            f,
            "real hours",
            len(y),
            "virtual hours",
            n1,
            round(time.time() - t0),
            "s",
            flush=True,
        )
    os.makedirs(VD, exist_ok=True)
    for p, o in zip(PL, out, strict=True):
        np.savez(VD + p.k + ".npz", days=p.days, **o)


def columns(site, t):
    """the virtual-farm forecasts for given farm rows: day-ahead, 1-2 hours ahead, and what the eye sees now"""
    o = np.full((len(t), 3), np.nan, "f4")
    for i in np.unique(site):
        f = f"{VD}{SITE[int(i)]}.npz"
        if not os.path.exists(f):
            continue
        z = np.load(f)
        s = np.flatnonzero(site == i)
        d = feat.wday(t[s])
        n = np.searchsorted(z["days"], d)
        g = n < len(z["days"])
        g[g] &= z["days"][n[g]] == d[g]
        s, d, n = s[g], d[g], n[g]
        m = (
            (t[s] - d) / np.timedelta64(1, "m")
        ) + 7.5  # minutes of the solar day at the middle of the quarter
        x = (m - 6) / 60 - H0
        a = np.clip(np.floor(x).astype(int), 0, H9 - H0 - 1)
        b = np.clip(a + 1, 0, H9 - H0 - 1)
        w = np.clip(x - a, 0, 1)
        u, v = z["far"][n, a], z["far"][n, b]
        o[s, 0] = np.where(np.isnan(u), v, np.where(np.isnan(v), u, u * (1 - w) + v * w))
        h = np.floor((m - 7.5 - 75) / 60).astype(int) - H0  # hour of issue
        ok = (h >= 0) & (h < H9 - H0)
        hh = np.clip(h, 0, H9 - H0 - 1)
        w = np.clip((m - 6) / 60 - (hh + H0) - 1, 0, 1)
        u, v = z["near"][n, hh, 0], z["near"][n, hh, 1]
        q = np.where(np.isnan(u), v, np.where(np.isnan(v), u, u * (1 - w) + v * w))
        o[s, 1] = np.where(ok, q, np.nan)
        o[s, 2] = np.where(ok, z["now"][n, hh], np.nan)
    return o


if __name__ == "__main__":
    import warnings

    warnings.filterwarnings("ignore")
    if sys.argv[1] == "x":
        for k in sys.argv[2:]:
            extract(k)
    else:
        fit()
