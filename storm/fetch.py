"""Downloads from data.binance.vision, checked against the published checksums. Its licence allows private research and automatic downloads; neither the data nor
numbers fitted on it belong in this repository.
usage: fetch.py practice ASSET...      minutes up to November 2026, into STORM_DATA/px
       fetch.py index BTC ETH          volatility index, June 2024 to November 2026
       fetch.py locked FOLDER [LAST]   raw files from December 2026 on, saved without opening them; run again later to add days"""

import datetime as dt, hashlib, os, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
from base import DATA
from bars import SYM, csv, parse_kl

U = "https://data.binance.vision/data/"
COLS = ["open", "high", "low", "close", "volume", "qvol", "count", "tbv"]


def get(key):
    """file content, None if it is not published"""
    for _ in range(5):
        try:
            b = urllib.request.urlopen(U + key, timeout=60).read()
            if hashlib.sha256(b).hexdigest() == urllib.request.urlopen(U + key + ".CHECKSUM", timeout=60).read().decode().split()[0]:
                return b
            err = "checksum"
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except OSError as e:
            err = e
    raise SystemExit(f"{key}: {err}")


def key(a, span, when):
    s = SYM[a].removeprefix("fut-")
    return f"{'futures/um' if SYM[a].startswith('fut-') else 'spot'}/{span}/klines/{s}/1m/{s}-1m-{when}.zip"


def practice(a):
    T, V = [], []
    for m in pd.period_range("2021-01", "2026-11", freq="M"):
        b = get(key(a, "monthly", m))
        if b is not None:
            t, d = parse_kl(b)
            T.append(t // 60)
            V.append(d[COLS].to_numpy())
    t, v = np.concatenate(T), np.concatenate(V)
    t0 = t[0] // 1440 * 1440
    X = np.full(((t[-1] // 1440 + 1) * 1440 - t0, 8), np.nan)
    X[t - t0] = v
    np.savez(f"{DATA}/px/{a}.npz", t0=t0, X=X)
    print(a, len(X) // 1440, "days, missing minutes", int(np.isnan(X[:, 3]).sum()))


def index(a, start="2024-06-01", end="2026-11-30"):
    days = pd.date_range(start, end)
    s = f"{a}BVOLUSDT"
    with ThreadPoolExecutor(4) as ex:
        R = list(ex.map(lambda d: get(f"option/daily/BVOLIndex/{s}/{s}-BVOLIndex-{d.date()}.zip"), days))
    t0 = int(days[0].timestamp() // 60)
    X = np.full(len(days) * 1440, np.nan)
    for b in R:
        if b is None:
            continue
        x = csv(b)
        t = x.iloc[:, 0].astype("int64").to_numpy()
        t = np.where(t > 10**14, t // 10**6, t // 10**3)
        o = np.argsort(t, kind="stable")
        m = t[o] // 60 - t0
        keep = np.r_[m[1:] != m[:-1], True] & (m >= 0) & (m < len(X))
        X[m[keep]] = pd.to_numeric(x["index_value"]).to_numpy()[o][keep]
    np.savez(f"{DATA}/px/BVOL_{a}.npz", t0=t0, X=X)
    print(a, "index, days without a file", sum(b is None for b in R))


def locked(folder, last=None):
    os.makedirs(folder, exist_ok=True)
    last = last or str((dt.datetime.now(dt.UTC) - dt.timedelta(1)).date())
    n = {"saved": 0, "already there": 0, "not published": 0}
    for d in pd.date_range("2026-12-01", last):
        day = str(d.date())
        todo = {f"{SYM[a]}-1m-{day}.zip": key(a, "daily", day) for a in SYM}
        todo.update({f"{a}BVOLUSDT-BVOLIndex-{day}.zip": f"option/daily/BVOLIndex/{a}BVOLUSDT/{a}BVOLUSDT-BVOLIndex-{day}.zip" for a in ("BTC", "ETH")})
        for name, k in todo.items():
            f = os.path.join(folder, name)
            if os.path.exists(f):
                n["already there"] += 1
                continue
            b = get(k)
            if b is None:
                n["not published"] += 1
                continue
            with open(f + ".part", "wb") as h:
                h.write(b)
            os.replace(f + ".part", f)
            n["saved"] += 1
    print(n)


if __name__ == "__main__":
    if sys.argv[1] == "locked":
        locked(*sys.argv[2:4])
    else:
        for x in sys.argv[2:]:
            dict(practice=practice, index=index)[sys.argv[1]](x)
