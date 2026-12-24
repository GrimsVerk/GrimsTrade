# ruff: noqa
"""Goal 2: yearly return for risk after costs, by gradients through the simulated account. Scored fold by fold inside the fit years.
usage: g2.py NAME  (rule = trading rule on the trees' out-of-fold forecasts; net = small network on the raw inputs)"""

from learn import *


def folds(D):
    e = [
        D.at(x)
        for x in (
            "2020-09-01",
            "2021-07-01",
            "2022-05-01",
            "2023-03-01",
            "2024-01-01",
            "2025-01-01",
        )
    ]
    return list(zip(e[:-1], e[1:]))


def cvrun(D, make, gap=60, seeds=1):
    W = np.zeros((D.G, D.N), "f4")
    F = folds(D)
    eta = []
    for i, (a, b) in enumerate(F):
        segs = [(x, y) for j, (x, y) in enumerate(F) if j != i]
        segs = [(x + (gap if x == b else 0), y - (gap if y == a else 0)) for x, y in segs]
        w = 0
        for sd in range(seeds):
            P = make(sd)
            P.fit(segs)
            w = w + P.weights()
            eta.append(float(1 / (1 + np.exp(-P.p["eta"]))))
        W[a:b] = (w / seeds)[a:b]
    return W, np.mean(eta), P


def z(D, p):
    return np.where(D.ok, p / (p.std(1, keepdims=True) + 1e-9), 0).astype("f4")


if __name__ == "__main__":
    D = Data()
    which = sys.argv[1]
    rows = []
    t = time.time()
    if which == "rule2":
        st = np.array([1, 1, 0.2, 0.2, 0.2, 0, 0], "f4")
        X = np.stack(
            [z(D, np.load(f"out/m_cv_{h}.npy")) for h in (4, 12)]
            + [
                -3 * D.feat("fu7"),
                3 * D.feat("tb1"),
                3 * D.feat("m30"),
                D.feat("liq"),
                D.feat("vol7"),
            ],
            2,
        )
        C = [
            dict(kind="lin", sign=st, wd=1.0, eta0=0.1, steps=400, lr=0.01, beta0=True),
            dict(kind="mlp", hid=8, sign=st, wd=1.0, eta0=0.1, steps=400, lr=0.01, beta0=True),
        ]
    elif which == "rule":
        X = np.stack(
            [z(D, np.load(f"out/gbcv_{h}.npy")) for h in (4, 12, 28)]
            + [
                -3 * D.feat("fu7"),
                3 * D.feat("tb1"),
                3 * D.feat("m30"),
                D.feat("liq"),
                D.feat("vol7"),
            ],
            2,
        )
        st = np.array([1, 1, 0.5, 0.2, 0.2, 0.2, 0, 0], "f4")
        C = [dict(kind="lin", sign=st, wd=w, eta0=0.1, steps=500, lr=0.01) for w in (1.0, 10.0)] + [
            dict(kind="mlp", hid=8, sign=st, wd=1.0, eta0=0.1, steps=500, lr=0.01)
        ]
        ft = None
    else:
        X = None
        C = [
            dict(kind="mlp", hid=32, drop=0.5, steps=n, lr=0.003, wd=1e-2, beta0=b)
            for n, b in ((150, False), (400, False), (150, True))
        ]
    for c in C:
        W, eta, P = cvrun(D, lambda sd: Policy(D, D.names, X=X, seed=sd, **c))
        r = score(D, W, "train")
        q = dict(
            which=which,
            cfg=str({k: v for k, v in c.items() if k != "sign"}),
            cv=r["net"],
            gross=r["gross"],
            turn=r["turn"],
            eta=eta,
            a=score(D, W, "fit21-22")["net"],
            b=score(D, W, "val23-24")["net"],
        )
        rows.append(q)
        register(f"{which} {q['cfg']}", "G2-cv", q, "train-cv")
        print(q, round(time.time() - t), flush=True)
        if P.kind == "lin":
            print(P.p["b"].round(2))
