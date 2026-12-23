"""Reads the zip files of data.binance.vision (1-minute bars, implied volatility index) and builds a data folder that is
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


def day_list(first, last):
    return [str(d.date()) for d in pd.date_range(first, last)]


def missing(folder, assets, first, last):
    """price files that are not there; the test must not start while this list has anything in it"""
    return [f for a in assets for d in day_list(first, last) if not os.path.exists(os.path.join(folder, f := f"{SYM[a]}-1m-{d}.zip"))]


def merge(base, folder, out, assets, first, last):
    """`out` becomes a data folder: everything in `base` before `first`, then the days first..last from the zips in `folder`"""
    os.makedirs(f"{out}/px", exist_ok=True)
    os.makedirs(f"{out}/scores", exist_ok=True)
    for k in ("fit", "ext"):
        if not os.path.exists(f"{out}/{k}"):
            os.symlink(f"{base}/{k}", f"{out}/{k}")
    m0, m1 = (int(pd.Timestamp(d).timestamp() // 60) for d in (first, last))
    m1 += 1440
    for a in assets:
        d = np.load(f"{base}/px/{a}.npz")
        t0 = int(d["t0"])
        X = d["X"][: m0 - t0]
        if t0 + len(X) != m0:
            raise SystemExit(f"{a}: earlier prices end before {first}")
        Y = np.full((m1 - t0, 8), np.nan)
        Y[: len(X)] = X
        for day in day_list(first, last):
            with open(f"{folder}/{SYM[a]}-1m-{day}.zip", "rb") as h:
                t, x = parse_kl(h.read())
            m = t // 60
            if m.min() < m0 or m.max() >= m1:
                raise SystemExit(f"{a} {day}: minutes outside the test")
            Y[m - t0] = x[["open", "high", "low", "close", "volume", "qvol", "count", "tbv"]].to_numpy()
        np.savez(f"{out}/px/{a}.npz", t0=t0, X=Y)
        print(a, "missing minutes in the test", int(np.isnan(Y[m0 - t0 :, 3]).sum()))
    for a in ("BTC", "ETH"):
        d = np.load(f"{base}/px/BVOL_{a}.npz")
        t0 = int(d["t0"])
        X = d["X"][: m0 - t0]
        Y = np.full(m1 - t0, np.nan)
        Y[: len(X)] = X
        none = 0
        for day in day_list(first, last):
            f = f"{folder}/{a}BVOLUSDT-BVOLIndex-{day}.zip"
            if not os.path.exists(f):
                none += 1  # the publisher skips days now and then, in practice too; the input then counts as average
                continue
            with open(f, "rb") as h:
                x = csv(h.read())
            t = x.iloc[:, 0].astype("int64").to_numpy()
            t = np.where(t > 10**14, t // 10**6, t // 10**3)
            v = pd.to_numeric(x["index_value"]).to_numpy()
            o = np.argsort(t, kind="stable")
            m = t[o] // 60
            keep = np.r_[m[1:] != m[:-1], True] & (m >= m0) & (m < m1)  # last value inside each minute: known at its close
            Y[m[keep] - t0] = v[o][keep]
        np.savez(f"{out}/px/BVOL_{a}.npz", t0=t0, X=Y)
        print(a, "volatility index: days without a file", none)
