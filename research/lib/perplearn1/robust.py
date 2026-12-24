# ruff: noqa
"""The mix under paper-record conditions: later decisions, one decision a day, other list sizes of cost. All count as checks, not picks."""

from rule import *

D = Data()
M = mix(D)
rows = []


def sh(W, k):
    X = np.zeros_like(W)
    X[k:] = W[:-k] if k else W
    return X


def once(
    W, k
):  # one decision a day at 00:00 data, acted on k steps later, held a day (drift ignored in the held weights)
    X = np.zeros_like(W)
    hr = D.dt.hour.to_numpy()
    last = None
    for g in range(D.G):
        if g >= k and hr[g - k] == 0:
            last = W[g - k]
        if last is not None:
            X[g] = last
    X[~np.isin(np.arange(D.G), np.arange(D.G))] = 0
    return X


V = {
    "as built, every 6 h": M,
    "6 h late": sh(M, 1),
    "12 h late": sh(M, 2),
    "24 h late": sh(M, 4),
    "once a day, 12 h late": once(M, 2),
    "market-hedged": sides(D.full(hedge(D, D.slot(M)).astype("f4"))),
}
for n, W in V.items():
    r = {p: score(D, W, p) for p in ("train", "practice", "p-10m", "p-13m")}
    q = dict(
        v=n,
        train=r["train"]["net"],
        practice=r["practice"]["net"],
        first10=r["p-10m"]["net"],
        last13=r["p-13m"]["net"],
        practice_real=score(D, W, "practice", D.creal)["net"],
        yr=r["practice"]["yr"],
        vol=r["practice"]["vol"],
        dd=r["practice"]["dd"],
        turn=r["practice"]["turn"],
    )
    rows.append(q)
    register("mix " + n, "mix-check", q, "robustness")
show(rows)
