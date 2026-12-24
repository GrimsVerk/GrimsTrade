# ruff: noqa
"""The paper module against the research code, on dates already seen."""

import sys

sys.path[:0] = ["code", "../wt-crypto/research/lib"]
from ev import *
from perpmix1 import *
from tradfi import is_tradfi

D = Data()
M = np.load("out/W_mix_ties.npy")
al = json.load(open("panel/sym.json"))
k = [al.index(s) for s in D.sym]
g = np.load("feat2/g.npy")
L = lambda n: np.load(f"panel/{n}.npy", mmap_mode="r")
t = np.load("panel/t.npy")
wk = pd.to_datetime(t, unit="s").dayofweek.to_numpy() >= 5
V = np.asarray(L("v")[k])
for ds in ("2024-02-11", "2025-06-20", "2026-03-05", "2026-11-29"):
    i = D.at(ds)
    e = g[i]
    s = slice(e - NEED, e + 1)
    lv = V[:, : e + 1] > 0
    w = wk[: e + 1]
    f = lambda n: L(n)[k, s].T.astype("f8")
    b = Bars(
        f("c"),
        f("v"),
        f("tb"),
        f("fu"),
        lv.sum(1).astype("f8"),
        (V[:, : e + 1] * w).sum(1) / np.maximum((lv & w).sum(1), 1),
        (V[:, : e + 1] * ~w).sum(1) / np.maximum((lv & ~w).sum(1), 1),
        np.array([is_tradfi(x) for x in D.sym]),
    )
    x = targets(b)
    print(
        ds,
        D.dt[i],
        "contracts",
        int((x != 0).sum()),
        int((M[i] != 0).sum()),
        "corr",
        round(np.corrcoef(x, M[i])[0, 1], 5),
        "sum abs diff",
        round(float(np.abs(x - M[i]).sum()), 4),
        "gross",
        round(float(np.abs(x).sum()), 3),
    )
if len(sys.argv) > 1:
    i = D.at("2024-02-11")
    e = g[i]
    s = slice(e - NEED, e + 1)
    lv = V[:, : e + 1] > 0
    w = wk[: e + 1]
    b = Bars(
        f("c"),
        f("v"),
        f("tb"),
        f("fu"),
        lv.sum(1).astype("f8"),
        (V[:, : e + 1] * w).sum(1) / np.maximum((lv & w).sum(1), 1),
        (V[:, : e + 1] * ~w).sum(1) / np.maximum((lv & ~w).sum(1), 1),
        np.array([is_tradfi(x) for x in D.sym]),
    )
    x = targets(b)
    d = x - M[i]
    o = np.argsort(-np.abs(d))[:8]
    print([(D.sym[j], round(x[j], 4), round(float(M[i][j]), 4)) for j in o])
    B = mix(D, True)
    print({q: [(D.sym[j], round(float(B[q][i][j]), 4)) for j in o[:3]] for q in B})
    j = o[0]
    print(
        "vol now",
        [round(float(D.vol[i - q, j]), 5) for q in (0, 4, 12, 27)],
        "close tail",
        np.round(L("c")[k[j], e - 200 : e + 1 : 20], 5),
        "live",
        lv[j, e - 200 :].sum(),
    )
