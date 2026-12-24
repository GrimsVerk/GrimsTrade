# ruff: noqa
"""Real best quotes plus real trades: what a small order pays. usage: quotes.py N OUT.parquet
taker: crosses one second after the hour at the quote then standing. rest: joins the best bid behind the size shown; filled when trades
at that price eat the queue or print through it; moves with the bid every 5 minutes (back of the queue); crosses at minute 55."""

import io, json, sys, zipfile, time, numpy as np, pandas as pd
from net import get, WEB
from numba import njit

D = "out/diag/"
sym = json.load(open(D + "sym.json"))
U = np.load(D + "U.npy", mmap_mode="r")
v30 = np.load(D + "v30.npy", mmap_mode="r")


def rd(k, cols):
    b = get(WEB + k)
    if b is None or len(b) > 9e7:
        return None
    z = zipfile.ZipFile(io.BytesIO(b))
    f = z.open(z.namelist()[0])
    h = 0 if f.peek(1)[:1].isalpha() else None
    x = pd.read_csv(f, header=h, usecols=cols)
    x.columns = range(len(cols))
    return x


@njit
def rest(qt, bid, bq, ask, aq, tt, px, q, bm, h0, side):
    i = np.searchsorted(qt, h0 + 1000, "right") - 1
    k = np.searchsorted(tt, h0 + 1000)
    end = h0 + 3300000
    nxt = h0 + 301000
    lim = bid[i] if side > 0 else ask[i]
    queue = bq[i] if side > 0 else aq[i]
    while k < len(tt) and tt[k] < end:
        if tt[k] >= nxt:
            i = np.searchsorted(qt, tt[k], "right") - 1
            new = bid[i] if side > 0 else ask[i]
            nxt += 300000 * (1 + (tt[k] - nxt) // 300000)
            if new != lim:
                lim = new
                queue = bq[i] if side > 0 else aq[i]
        if side > 0:
            if px[k] < lim:
                return lim, 1.0, (tt[k] - h0) / 6e4
            if px[k] == lim and bm[k]:
                queue -= q[k]
        else:
            if px[k] > lim:
                return lim, 1.0, (tt[k] - h0) / 6e4
            if px[k] == lim and not bm[k]:
                queue -= q[k]
        if queue < 0:
            return lim, 1.0, (tt[k] - h0) / 6e4
        k += 1
    i = min(np.searchsorted(qt, end, "right") - 1, len(qt) - 1)
    return (ask[i] if side > 0 else bid[i]), 0.0, 55.0


rng = np.random.default_rng(11)
base = pd.Timestamp("2019-12-01")
d0, d1 = (pd.Timestamp("2023-05-20") - base).days, (pd.Timestamp("2024-03-29") - base).days
rows = []
T0 = time.time()
n = 0
while n < int(sys.argv[1]) and time.time() - T0 < 1000:
    d = int(rng.integers(d0, d1))
    u = np.flatnonzero(U[d * 24 + 2])
    o = u[np.argsort(-v30[d * 24, u])]
    r = int(rng.integers(5, len(o)))
    s = sym[o[r]]
    ds = str((base + pd.Timedelta(days=d)).date())
    p = "data/futures/um/daily/"
    a = rd(f"{p}bookTicker/{s}/{s}-bookTicker-{ds}.zip", [1, 2, 3, 4, 5])
    b = rd(f"{p}aggTrades/{s}/{s}-aggTrades-{ds}.zip", [1, 2, 5, 6]) if a is not None else None
    if b is None:
        continue
    a = a.sort_values(4, kind="stable")
    b = b.sort_values(2, kind="stable")
    qt = a[4].to_numpy("i8")
    Q = [a[i].to_numpy("f8") for i in range(4)]
    tt = b[2].to_numpy("i8")
    px = b[0].to_numpy("f8")
    q = b[1].to_numpy("f8")
    bm = b[3].astype(str).str.lower().eq("true").to_numpy()
    h00 = tt[0] // 86400000 * 86400000
    tick = np.min(np.diff(np.unique(px))) if len(np.unique(px)) > 1 else np.nan
    f = np.flatnonzero((bm[1:] != bm[:-1]) & (np.diff(tt) < 1000))
    sg = (
        np.where(bm[f], -1, 1) * (px[f] - px[f + 1]) / px[f] * 1e4 / 2
    )  # half spread as seen in trades alone
    for h in range(1, 23):
        h0 = h00 + h * 3600000
        i = np.searchsorted(qt, h0 + 1000, "right") - 1
        if i < 0 or qt[i] < h0 - 600000:
            continue
        m = (Q[0][i] + Q[2][i]) / 2
        j = np.searchsorted(tt, h0 + 3600000) - 1
        e = np.searchsorted(qt, h0 + 3600000, "right") - 1
        for side in (1, -1):
            pr, fl, mi = rest(qt, Q[0], Q[1], Q[2], Q[3], tt, px, q, bm, h0, side)
            rows.append(
                (
                    s,
                    ds,
                    h,
                    r,
                    v30[d * 24, o[r]] / 30,
                    side,
                    (Q[2][i] - Q[0][i]) / 2 / m * 1e4,
                    1e4 * side * (pr / m - 1),
                    fl,
                    mi,
                    tick / m * 1e4,
                    sg.mean(),
                    1e4 * side * ((Q[0][e] + Q[2][e]) / 2 / m - 1),
                    Q[0][i] * Q[1][i],
                )
            )
    n += 1
    pd.DataFrame(
        rows,
        columns="sym day hour rank adv side hs rest filled minute tick hs_trades end bidusd".split(),
    ).to_parquet(sys.argv[2])
    print(n, s, ds, round(time.time() - T0), flush=True)
