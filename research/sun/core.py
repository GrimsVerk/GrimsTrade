"""Rows, folds and the score.  One forecast per farm and quarter hour; error money = |sold - produced| x one euro rate, per MWh produced."""

import glob
import json
import os

import numpy as np

from loc import HOME

FEAT = os.environ.get("SUN_FEAT", HOME + "/feat")
OUT = os.environ.get("SUN_OUT", HOME + "/out")
SEALS = {
    9069: "2022-12-01",
    9068: "2024-05-01",
    2107: "2025-01-01",
    14200: "2021-12-01",
    14201: "2021-12-01",
    1332: "2021-01-18",
    1283: "2021-02-08",
    1199: "2019-07-26",
    1200: "2019-07-26",
    1201: "2019-07-26",
    1202: "2019-07-24",
    1203: "2019-07-26",
    1239: "2019-07-26",
    1278: "2019-07-26",
    1403: "2019-06-03",
    1367: "2019-05-24",
}
FOLDS = [
    np.datetime64(x)
    for x in (
        "2018-12-01",
        "2019-02-01",
        "2019-04-01",
        "2019-06-01",
        "2019-08-01",
        "2019-11-01",
        "2020-02-01",
        "2020-05-01",
        "2020-08-01",
        "2020-11-01",
        "2021-02-01",
        "2021-05-01",
        "2021-08-01",
        "2021-11-01",
        "2022-02-01",
        "2022-06-01",
        "2022-10-01",
        "2023-02-01",
        "2023-06-01",
        "2023-10-01",
        "2024-02-01",
        "2024-06-01",
        "2024-10-01",
        "2025-02-01",
        "2025-06-01",
        "2025-10-01",
        "2026-01-01",
    )
]
CLOUDY = [1199, 1200, 1201, 1202, 1203, 1239, 1403, 9069, 14200, 14201]


def data(kind="da", d=None, shapes=True):
    d = d or FEAT
    P = [np.load(f) for f in sorted(glob.glob(d + "/*.npz")) if os.path.basename(f)[:-4].isdigit()]

    def c(k):
        return np.concatenate([p[k] for p in P])

    R = dict(
        t=c("t"), y=c("y"), G=c("G"), pc=c("pc"), site=c("site"), live=c("live"), flag=c("flag")
    )
    names = list(P[0]["names"])
    assert all(list(p["names"]) == names for p in P), "input lists differ"
    X = np.concatenate([c("X"), R["G"][:, None]], 1)
    names = [*names, "level"]
    if kind == "id":
        nj = sorted({n for p in P for n in p["nj"]})
        Z = []
        for p in P:
            q = list(p["nj"])
            Z.append(
                np.stack(
                    [
                        p["XJ"][:, q.index(n)] if n in q else np.full(len(p["t"]), np.nan, "f4")
                        for n in nj
                    ],
                    1,
                )
            )
        X = np.concatenate([X, np.concatenate(Z)], 1)
        names = names + nj
    if shapes and os.path.isdir(d + "/../virt"):
        import virtual

        v = virtual.columns(R["site"], R["t"])[:, : 3 if kind == "id" else 1]
        X = np.concatenate([X, v], 1)
        names = [*names, *["a_far", "a_near", "a_now"][: v.shape[1]]]
    if shapes:
        X = np.concatenate([X, c("XD")], 1)
        names = names + [f"a_d{i}" for i in range(24)]
    if (
        kind == "id"
    ):  # one mask for every intraday model: the hourly run and the picture are both there
        q = np.isfinite(X[:, names.index("i_k3")]) & np.isfinite(X[:, names.index("s_b1")])
        X = X[q]
        R = {k: v[q] for k, v in R.items()}
    R["X"] = X
    R["names"] = names
    R["ok"] = np.isfinite(R["y"])
    R["fold"] = np.searchsorted(FOLDS, R["t"].astype("M8[D]"), side="right") - 1
    return R


def save(R, kind, name, p):  # a forecast always carries its farm and time
    np.savez(f"{OUT}/{kind}_{name}.npz", p=p, t=R["t"], site=R["site"])


def load(R, kind, name):  # refuses a forecast made on other rows
    z = np.load(f"{OUT}/{kind}_{name}.npz")
    if not (np.array_equal(z["t"], R["t"]) and np.array_equal(z["site"], R["site"])):
        raise ValueError(f"{kind}_{name} was made on other rows: make it again")
    return z["p"]


def splits(R, gap=2):  # refit at each fold start on everything at least `gap` days older
    for f in range(len(FOLDS) - 1):
        te = np.flatnonzero(R["fold"] == f)
        if len(te):
            tr = np.flatnonzero((R["t"] < FOLDS[f] - np.timedelta64(gap, "D")) & R["ok"])
            if len(tr) > 5000:
                yield f, tr, te


def cost(R, p, m=None):  # per farm: sum of misses / sum of output
    m = R["ok"] & np.isfinite(p) if m is None else m
    o = {}
    for s in np.unique(R["site"][m]):
        q = m & (R["site"] == s)
        o[int(s)] = float(np.abs(p[q] - R["y"][q]).sum(dtype="f8") / R["y"][q].sum(dtype="f8"))
    return o


def compare(R, a, b, m=None, n=2000, seed=0, sites=None):
    """gain of a over b: average farm's cost ratio, with a range from resampling whole weeks (all farms together)"""
    m = (
        (R["ok"] & np.isfinite(a) & np.isfinite(b))
        if m is None
        else m & R["ok"] & np.isfinite(a) & np.isfinite(b)
    )
    if sites is not None:
        m &= np.isin(R["site"], sites)
    S = np.unique(R["site"][m])
    si = np.searchsorted(S, R["site"][m])
    w = (R["t"][m].astype("M8[D]") - np.datetime64("2018-01-01")).astype(int) // 7
    W, wi = np.unique(w, return_inverse=True)
    Z = np.zeros((3, len(W), len(S)))
    y = R["y"][m]
    np.add.at(Z[0], (wi, si), np.abs(a[m] - y))
    np.add.at(Z[1], (wi, si), np.abs(b[m] - y))
    np.add.at(Z[2], (wi, si), y)

    def f(Z):
        return ((Z[0].sum(0) / Z[2].sum(0)).mean(), (Z[1].sum(0) / Z[2].sum(0)).mean())

    A, B_ = f(Z)
    r = np.random.default_rng(seed)
    o = []
    for _ in range(n):
        q = r.integers(0, len(W), len(W))
        z = Z[:, q].sum(1)
        k = z[2] > 1
        o.append(1 - (z[0][k] / z[2][k]).mean() / (z[1][k] / z[2][k]).mean())
    return dict(
        cost_a=A,
        cost_b=B_,
        gain=1 - A / B_,
        lo=float(np.quantile(o, 0.025)),
        hi=float(np.quantile(o, 0.975)),
        rows=int(m.sum()),
        weeks=len(W),
        sites={int(s): float(1 - Z[0].sum(0)[j] / Z[1].sum(0)[j]) for j, s in enumerate(S)},
    )


def tried(name, kind, score, note=""):  # every model tried is counted
    with open(os.path.join(OUT, "tries.jsonl"), "a") as f:
        f.write(json.dumps(dict(name=name, kind=kind, score=score, note=note)) + "\n")
