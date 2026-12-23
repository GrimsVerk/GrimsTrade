"""Learn how wild each stretch ahead will be, directly on the contest's score: a linear forecast per stretch, then small trees for what it misses.
usage: fit.py build CUT TRAIN_FROM TEST_TO ASSETS   then   fit.py fit FMT CUT [name=value ...]"""

import sys, os, time, json, pickle, zlib
import numpy as np
from scipy.optimize import minimize
from feats import *
import shape

W = f"{DATA}/fit"
EV = {k: v * int(os.environ.get("STORM_THIN", 1)) for k, v in {"1h": 20, "24h": 40}.items()}  # minutes between learning examples


def build(cut, train_from, test_to, assets, fmts=("1h", "24h")):
    """one file per asset and format: everything before `cut` for learning, from `cut` to `test_to` for practice scoring; the season never sees past `cut`"""
    os.makedirs(W, exist_ok=True)
    c = minute(cut)
    lo = minute(train_from) - 60 * 1440
    end = min(minute(test_to), minute("2026-12-01"))

    def state(a):
        px = Px(a, end=end)
        sea = Season(px, c)
        sec = sec_load(a, px.t0, px.n)
        with open(f"{W}/sea_{cut}_{a}.pkl", "wb") as h:
            pickle.dump(sea, h)
        return State(px, sea, sec if np.isfinite(sec[-1000:, 0]).any() else None, max(0, px.cols(lo)))

    cs = {a: state(a) for a in ("BTC", "ETH")}  # both leaders first: every table uses both
    for a in assets:
        t = time.time()
        st = cs[a] if a in cs else state(a)
        px = st.px
        bv = {b: bvol_state(b, px.t0, px.n) for b in ("BTC", "ETH")}
        for fmt in fmts:
            B = BUCK[fmt]
            g = prompts(px, fmt, max(minute(train_from), px.t0 + 45 * 1440), minute(test_to), EV[fmt], zlib.crc32(a.encode()) % 1000)
            f = FMT[fmt]
            g = g[(g + f["steps"] * f["inc"] + 5 < c) | (g >= c)]  # no path straddles the cut
            X, y, V, now = table(a, st, fmt, g)
            K, A = design(a, X, V, now, fmt, g, st, cs, bv)
            n = len(g)
            rng = np.random.default_rng(4)
            Z = np.zeros((len(B) * n, ND), "f4")
            U = Z.copy()
            for j, (p, q) in enumerate(B):
                ix = np.arange(p, q) if q - p <= ND else p + ((np.arange(ND) + rng.random((n, 1))) * (q - p) / ND).astype(int)
                yy = y[:, ix] if ix.ndim == 1 else np.take_along_axis(y, ix, 1)
                vv = V[:, ix] if ix.ndim == 1 else np.take_along_axis(V, ix, 1)
                k = yy.shape[1]
                Z[j * n : (j + 1) * n, :k] = np.abs(yy) / vv
                U[j * n : (j + 1) * n, :k] = vv * (q - p) / k
            np.savez(
                f"{W}/{fmt}_{cut}_{a}.npz", K=np.array(K), A=A, Z=Z, U=U, g=np.tile(g, len(B)), b=np.repeat(np.arange(len(B)), n), R=np.tile(X["R"], len(B))
            )
            print(fmt, cut, a, A.shape, f"{time.time() - t:.0f}s", flush=True)


def group(k):
    if k.startswith(("BTC_iv", "ETH_iv", "BTC_bv", "ETH_bv")):
        return "implied"
    if k.startswith(("BTC_", "ETH_")):
        return "cross"
    if k[0] in "efbo" and k[1:].isdigit() or k in ("j15", "act15", "tox15", "bst15"):
        return "sec"
    if k[0] in "nv" and k[1:].isdigit() or k == "im15":
        return "volume"
    return "price"


def load(fmt, cut, assets, drop=()):
    P = []
    for i, a in enumerate(assets):
        d = np.load(f"{W}/{fmt}_{cut}_{a}.npz")
        K = list(d["K"])
        keep = [j for j, k in enumerate(K) if group(k) not in drop]
        P.append((np.c_[d["A"][:, keep], np.full(len(d["g"]), i, "f4")], d["Z"], d["U"], d["g"], d["b"], d["R"], np.full(len(d["g"]), i)))
    return [K[j] for j in keep] + ["asset"], [np.concatenate([p[j] for p in P]) for j in range(7)]


NOLIN = ("b", "hr", "dw", "sN", "sT", "asset")


def lin_x(K, A, mu=None, sd=None, na=1):
    """linear inputs: standardised numbers, session and asset flags"""
    j = [i for i, k in enumerate(K) if k not in NOLIN]
    X = A[:, j].astype("f4")
    if mu is None:
        ok = np.isfinite(X)
        n0 = np.maximum(ok.sum(0), 1)
        mu = np.where(ok, X, 0).sum(0, dtype=float) / n0  # a missing input counts as an average one
        sd = np.sqrt(np.where(ok, X - mu, 0).astype(float).__pow__(2).sum(0) / n0) + 1e-6
        mu, sd = mu.astype("f4"), sd.astype("f4")
    X = np.nan_to_num(np.clip((X - mu) / sd, -6, 6))
    s = A[:, K.index("sT")]
    n = A[:, K.index("sN")]
    a = A[:, K.index("asset")]
    D = (
        [np.ones(len(X), "f4")]
        + [(s == v).astype("f4") for v in (1, 2, 3)]
        + [(n == v).astype("f4") for v in (1, 2, 3)]
        + [(a == v).astype("f4") for v in range(1, na)]
    )
    return np.c_[X, np.stack(D, 1)], mu, sd


def fit(fmt, cut, assets, kappa=0.5, ridge=3e-4, tau0=0.5, drop=(), trees=250, leaves=24, lr=0.04, minleaf=1500, seed=0, half=400.0, save=True, tag=""):
    import lightgbm as lgb

    t = time.time()
    K, (A, Z, U, g, b, R, aid) = load(fmt, cut, assets, drop)
    c = minute(cut)
    tr = g < c
    te = ~tr
    age = (c - g) / 1440.0
    wt = np.exp(-kappa * R) * 0.5 ** (np.maximum(age, 0) / half)
    wt /= (wt * np.exp(R) * U.sum(1))[tr].mean()
    nb = b.max() + 1
    na = len(assets)
    tau = np.full(len(g), tau0)
    l = np.zeros(len(g))
    M = dict(K=K, fmt=fmt, cut=cut, assets=assets, lin=[], tau=np.full((nb, na, 4), tau0), kw=dict(kappa=kappa, ridge=ridge, half=half))
    C = (shape.G, shape.DG, shape.YG)
    sT = A[:, K.index("sT")].astype(int)
    for rnd in range(2):  # widths, tails, widths again
        M["lin"] = []
        for j in range(nb):
            s = b == j
            X, mu, sd = lin_x(K, A[s & tr], na=na)
            ZZ, UU, ww, tt, RR = Z[s & tr], U[s & tr], wt[s & tr], tau[s & tr], R[s & tr].astype(float)
            pen = np.r_[np.full(X.shape[1] - 6 - na, ridge), np.full(6 + na, ridge * 0.1)]
            pen[X.shape[1] - 6 - na] = 0

            def f(w):
                q = X @ w.astype("f4") + RR
                L, G1, _ = shape.loss_grad(q.astype(float), tt, ZZ, UU, ww, *C)
                n = len(q)
                return L.mean() + (pen * w * w).sum(), (X.T @ G1.astype("f4")).astype(float) / n + 2 * pen * w

            w0 = np.zeros(X.shape[1])
            r = minimize(f, w0, jac=True, method="L-BFGS-B", options=dict(maxiter=60))
            M["lin"].append((r.x, mu, sd))
            Xa, _, _ = lin_x(K, A[s], mu, sd, na)
            l[s] = Xa @ r.x.astype("f4") + R[s]
        for j in range(nb):
            for i in range(na):
                for q in range(4):
                    s = tr & (b == j) & (aid == i) & (sT == q)
                    if s.sum() < 500:
                        s = tr & (b == j) & (aid == i)
                    T = np.linspace(0, 1.2, 13)
                    v = [shape.loss_grad(l[s], np.full(s.sum(), x), Z[s], U[s], wt[s], *C)[0].mean() for x in T]
                    o = np.polyfit(T[max(0, np.argmin(v) - 1) :][:3], v[max(0, np.argmin(v) - 1) :][:3], 2)
                    M["tau"][j, i, q] = np.clip(-o[1] / (2 * o[0]) if o[0] > 0 else T[np.argmin(v)], 0, 1.2)
        tau = M["tau"][b, aid, sT]
    rep = lambda q, s: shape.loss_grad(q[s], tau[s], Z[s], U[s], np.ones(s.sum()), *C)[0]
    lin = l.copy()
    out = {"lin": rep(lin, te)}
    if trees:
        cat = [K.index("sT"), K.index("sN")]
        ds = lgb.Dataset(A[tr], init_score=l[tr], feature_name=K, free_raw_data=True, params=dict(max_bin=127, verbose=-1))
        tt, ZZ, UU, ww = tau[tr], Z[tr], U[tr], wt[tr]

        def obj(p, d):
            _, G1, H = shape.loss_grad(p, tt, ZZ, UU, ww, *C)
            return G1, H

        m = lgb.train(
            dict(
                objective=obj,
                learning_rate=lr,
                num_leaves=leaves,
                min_data_in_leaf=minleaf,
                min_sum_hessian_in_leaf=0,
                feature_fraction=0.25,
                bagging_fraction=0.5,
                bagging_freq=1,
                lambda_l2=20.0,
                verbose=-1,
                seed=seed,
                num_threads=1,
                max_bin=127,
            ),
            ds,
            trees,
        )
        l = lin + m.predict(A, num_threads=1)
        M["gbm"] = m.model_to_string()
        for k in (trees // 4, trees // 2):
            out[f"gbm{k}"] = rep(lin + m.predict(A, num_iteration=k, num_threads=1), te)
        out["gbm"] = rep(l, te)
    if save:
        with open(f"{W}/model_{fmt}_{cut}{tag}.pkl", "wb") as h:
            pickle.dump(M, h)
        np.savez(
            f"{W}/pred_{fmt}_{cut}{tag}.npz", g=g[te], b=b[te], a=aid[te], l=l[te], lin=lin[te], tau=tau[te], L=out.get("gbm", out["lin"]), Llin=out["lin"]
        )
    print(
        json.dumps(
            dict(
                fmt=fmt,
                cut=cut,
                drop=list(drop),
                kappa=kappa,
                half=half,
                trees=trees,
                leaves=leaves,
                sec=round(time.time() - t),
                all={k: round(float(v.mean() * 1e4 * nb), 3) for k, v in out.items()},
                by={a: {k: round(float(v[aid[te] == i].mean() * 1e4 * nb), 3) for k, v in out.items()} for i, a in enumerate(assets)},
            )
        ),
        flush=True,
    )
    return M


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(*sys.argv[2:5], sys.argv[5].split(","), sys.argv[6].split(",") if len(sys.argv) > 6 else ("1h", "24h"))
    else:
        kw = dict(x.split("=") for x in sys.argv[4:])
        a = kw.pop("assets", "BTC,ETH").split(",")
        d = tuple(x for x in kw.pop("drop", "").split(",") if x)
        tag = kw.pop("tag", "")
        fit(sys.argv[2], sys.argv[3], a, drop=d, tag=tag, **{k: float(v) if "." in v or "e" in v else int(v) for k, v in kw.items()})
