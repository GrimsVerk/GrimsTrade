# ruff: noqa
"""Scoring on the 6-hour grid, the three-signal mix as the rival, the count of tries, and the plain numpy account rules."""

import json, os, time, numpy as np, pandas as pd


class Data:
    def __init__(s, d="feat2"):
        L = lambda k: np.load(f"{d}/{k}.npy")
        s.d = d
        s.S = L("S").astype("i4")
        s.ok = s.S >= 0
        s.r = np.nan_to_num(L("r6"))
        s.f = np.nan_to_num(L("f6"))
        s.tg = L("tg")
        s.vol = np.nan_to_num(L("vol"), nan=0.02)
        s.beta = np.nan_to_num(L("beta"), nan=1.0)
        s.adv = np.nan_to_num(L("adv"))
        s.trd = L("tradable")
        s.names = json.load(open(d + "/names.json"))
        s.sym = json.load(open(d + "/sym.json"))
        s.G, s.K = s.S.shape
        s.N = len(s.sym)
        s.idx = np.where(s.ok, s.S, 0)
        s.row = np.arange(s.G)[:, None]
        s.dt = pd.to_datetime(s.tg, unit="s")
        s.c = np.full((s.G, s.N), 1e-3, "f4")
        if os.path.exists(d + "/cost.npy"):
            s.creal = np.load(d + "/cost.npy")

    def feat(s, k):
        return np.load(f"{s.d}/f/{k}.npy").astype("f4")

    def at(s, x):
        return int(np.searchsorted(s.dt, pd.Timestamp(x)))

    def slot(s, x):
        return np.where(s.ok, x[s.row, s.idx], 0)

    def full(s, x):
        w = np.zeros((s.G, s.N), "f4")
        g, k = np.nonzero(s.ok)
        w[g, s.S[g, k]] = x[g, k]
        return w


def sides(a):
    p = np.maximum(a, 0)
    m = np.maximum(-a, 0)
    sp = p.sum(1, keepdims=True)
    sm = m.sum(1, keepdims=True)
    return np.where(
        (sp > 0) & (sm > 0), 0.5 * p / np.maximum(sp, 1e-12) - 0.5 * m / np.maximum(sm, 1e-12), 0
    ).astype("f4")


def smooth(W, n):
    c = np.cumsum(W, 0, dtype="f8")
    c[n:] -= c[:-n].copy()
    return (c / n).astype("f4")


def mix(D, parts=False):
    iv = 1 / np.maximum(D.slot(D.vol), 0.002)
    B = {
        k: smooth(D.full(sides(D.feat(k) * sg * iv)), n)
        for k, sg, n in (("fu7", -1, 4), ("tb7", 0, 0), ("tb1", 1, 28), ("m30", 1, 28))
        if n
    }
    return B if parts else sum(B.values()) / 3


def pnl(D, W, a, b, c=None):
    """W[g]: target set at decision g (weights of capital). Returns price, funding, cost per 6-hour step and the turnover."""
    c = D.c if c is None else c
    w = W[a:b]
    prev = np.vstack([np.zeros((1, W.shape[1]), "f4") if a == 0 else W[a - 1 : a], w[:-1]])
    rp = np.vstack([np.zeros((1, W.shape[1]), "f4") if a == 0 else D.r[a - 1 : a], D.r[a : b - 1]])
    tr = np.abs(w - prev * (1 + rp))
    return (w * D.r[a:b]).sum(1), -(w * D.f[a:b]).sum(1), (tr * c[a:b]).sum(1), tr.sum(1)


def daily(x):
    n = len(x) // 4 * 4
    return x[:n].reshape(-1, 4).sum(1)


def sharpe(x):
    return float(x.mean() / max(x.std(), 1e-12) * 365**0.5)


def se(x):  # Lo (2002) with skew and kurtosis, yearly units
    z = (x - x.mean()) / x.std()
    s = x.mean() / x.std()
    return float(
        np.sqrt((1 - s * (z**3).mean() + s * s * ((z**4).mean() - 1) / 4) / len(x)) * 365**0.5
    )


PER = {
    "fit21-22": ("2020-09-01", "2023-01-01"),
    "val23-24": ("2023-01-01", "2025-01-01"),
    "train": ("2020-09-01", "2025-01-01"),
    "practice": ("2025-01-01", "2026-12-01"),
    "p-10m": ("2025-01-01", "2025-11-01"),
    "p-13m": ("2025-11-01", "2026-12-01"),
}


def score(D, W, per, c=None):
    a, b = D.at(PER[per][0]), min(D.at(PER[per][1]), D.G)
    g, f, k, tr = pnl(D, W, a, b, c)
    n = daily(g + f - k)
    eq = np.cumsum(n)
    return dict(
        net=sharpe(n),
        se=se(n),
        gross=sharpe(daily(g + f)),
        yr=n.mean() * 365,
        vol=n.std() * 365**0.5,
        px=daily(g).mean() * 365,
        fund=daily(f).mean() * 365,
        cost=-daily(k).mean() * 365,
        turn=daily(tr).mean(),
        dd=float((np.maximum.accumulate(eq) - eq).max()),
    )


def register(name, goal, res, kind="variant", path="out/tries.jsonl"):
    """Every model and setting whose result was looked at gets a line here, good or bad."""
    open(path, "a").write(
        json.dumps(
            dict(
                time=time.strftime("%Y-%m-%d %H:%M", time.gmtime()),
                goal=goal,
                name=name,
                kind=kind,
                res=res,
            ),
            default=float,
        )
        + "\n"
    )


def show(rows):
    pd.set_option("display.width", 220)
    print(pd.DataFrame(rows).round(3).to_string(), flush=True)
