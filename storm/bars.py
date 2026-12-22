"""Reads the zip files of data.binance.vision (1-minute bars, 1-second bars, implied volatility index) and builds a data folder that is
practice data plus later days, so a sealed or live run uses exactly the same forecasting code as practice."""

import datetime as dt, glob, io, os, zipfile
import numpy as np, pandas as pd

SYM = {
    **{a: a + "USDT" for a in ("BTC", "ETH", "SOL", "XRP", "HYPE", "PAXG")},
    **{a: "fut-" + s + "USDT" for a, s in dict(XAU="XAU", SPY="SPY", QQQ="QQQ", NVDA="NVDA", TSLA="TSLA", AAPL="AAPL", GOOGL="GOOGL", CL="CL").items()},
}


def csv(b, **kw):
    z = zipfile.ZipFile(io.BytesIO(b))
    return pd.read_csv(z.open(z.namelist()[0]), **kw)


C = ["open", "high", "low", "close", "volume", "close_time", "qvol", "count", "tbv", "tbq", "ig"]


def parse_kl(b, sec=False):
    d = csv(b, header=None, names=["t"] + C, low_memory=False)
    if not str(d.t.iloc[0]).isdigit():
        d = d.iloc[1:]
    d = d.astype({c: float for c in ["open", "high", "low", "close", "volume", "qvol", "count", "tbv"]})
    t = d.t.astype("int64").to_numpy()
    t = np.where(t > 10**14, t // 10**6, t // 10**3)
    return t, d


def secmin(t, d):
    """per-minute summaries of the 1-second bars"""
    c = d.close.to_numpy()
    v = d.qvol.to_numpy()
    n = d["count"].to_numpy()
    tb = d.tbv.to_numpy()
    vol = d.volume.to_numpy()
    m0 = t[0] // 60 * 60
    m1 = (t[-1] // 60 + 1) * 60
    N = m1 - m0
    P = np.full(N, np.nan)
    P[t - m0] = c
    P = pd.Series(P).ffill().bfill().to_numpy()
    L = np.log(P)
    M = N // 60
    out = np.zeros((M, 9))

    def grid(k, off=0):
        q = np.concatenate([[L[0]], L[k - 1 :: k]])
        return np.diff(q)

    r1 = grid(1).reshape(M, 60)
    r5 = grid(5).reshape(M, 12)
    r15 = grid(15).reshape(M, 4)
    out[:, 0] = (r1**2).sum(1)
    out[:, 1] = (r5**2).sum(1)
    out[:, 2] = (r15**2).sum(1)
    out[:, 3] = np.abs(r5).sum(1)
    out[:, 4] = (np.abs(r5[:, 1:]) * np.abs(r5[:, :-1])).sum(1) * (np.pi / 2) * 12 / 11
    out[:, 5] = np.abs(r1).max(1)
    out[:, 6] = (r1 != 0).sum(1)
    vv = np.zeros(N)
    vv[t - m0] = 2 * tb - vol
    w = np.zeros(N)
    w[t - m0] = vol
    out[:, 7] = vv.reshape(M, 60).sum(1) / np.maximum(w.reshape(M, 60).sum(1), 1e-12)
    out[:, 8] = w.reshape(M, 60).max(1) / np.maximum(w.reshape(M, 60).sum(1), 1e-12)
    return m0 // 60, out


def days_in(folder, pat):
    return sorted(glob.glob(os.path.join(folder, pat)))


def merge(base, folder, out, assets, first):
    """`out` becomes a data folder: everything in `base` before minute `first`, then the zips in `folder`"""
    os.makedirs(f"{out}/px/sec", exist_ok=True)
    os.makedirs(f"{out}/scores", exist_ok=True)
    for k in ("fit", "ext"):
        if not os.path.exists(f"{out}/{k}"):
            os.symlink(f"{base}/{k}", f"{out}/{k}")
    for a in assets:
        d = np.load(f"{base}/px/{a}.npz")
        t0 = int(d["t0"])
        X = d["X"][: first - t0]
        T, V = [], []
        for f in days_in(folder, f"{SYM[a]}-1m-*.zip"):
            t, x = parse_kl(open(f, "rb").read())
            T.append(t // 60)
            V.append(x[["open", "high", "low", "close", "volume", "qvol", "count", "tbv"]].to_numpy())
        t = np.concatenate(T)
        v = np.concatenate(V)
        v = v[t >= first]
        t = t[t >= first]
        n = (int(t.max()) // 1440 + 1) * 1440 - t0
        Y = np.full((n, 8), np.nan)
        Y[: len(X)] = X
        Y[t - t0] = v
        np.savez(f"{out}/px/{a}.npz", t0=t0, X=Y)
        S = days_in(folder, f"{SYM[a]}-1s-*.zip")
        for f in glob.glob(f"{base}/px/sec/{a}-*.npz"):
            g = f"{out}/px/sec/" + os.path.basename(f)
            if int(np.load(f)["t0"]) < first and not os.path.lexists(g):
                os.symlink(f, g)
        if S:
            P = [parse_kl(open(f, "rb").read()) for f in S]
            m0, o = secmin(np.concatenate([p[0] for p in P]), pd.concat([p[1] for p in P]))
            np.savez(f"{out}/px/sec/{a}-zz.npz", t0=m0, X=o.astype("f4"))
    for a in ("BTC", "ETH"):
        d = np.load(f"{base}/px/BVOL_{a}.npz")
        t0 = int(d["t0"])
        X = d["X"][: first - t0]
        T, V = [], []
        for f in days_in(folder, f"{a}BVOLUSDT-BVOLIndex-*.zip"):
            x = csv(open(f, "rb").read())
            t = x.iloc[:, 0].astype("int64").to_numpy()
            t = np.where(t > 10**14, t // 10**6, t // 10**3)
            v = pd.to_numeric(x["index_value"]).to_numpy()
            o = np.argsort(t, kind="stable")
            m = t[o] // 60
            last = np.r_[m[1:] != m[:-1], True]
            T.append(m[last])
            V.append(v[o][last])
        t = np.concatenate(T)
        v = np.concatenate(V)
        k = t >= first
        n = int(t.max()) + 1 - t0
        Y = np.full(n, np.nan)
        Y[: len(X)] = X
        Y[t[k] - t0] = v[k]
        np.savez(f"{out}/px/BVOL_{a}.npz", t0=t0, X=Y)
