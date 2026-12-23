"""The forecaster: from what is known at the last bar to 1,000 price paths.
Storm(px, fmt, cut).prepare(starts) -> fn(px, fmt, start) used by board.run. Everything it uses was learned before `cut`."""

import pickle, functools
import numpy as np
from scipy.stats import norm
from feats import *
import paths, shape

W = f"{DATA}/fit"
LV = {"1h": (1, 2, 5, 15, 30), "24h": (1, 6, 36)}  # interval lengths in steps
GAPS = {"1h": tuple(range(5, 61, 5)), "24h": (288,)}  # from the start to k


@functools.lru_cache(4)
def qtable(n=1000, m=27):
    """middle of each of n equal slices of the wide-tailed bell curve, for tail numbers tau on a grid"""
    x, w = np.polynomial.hermite_e.hermegauss(41)
    w = w / w.sum()
    u = (np.arange(n) + 0.5) / n
    T = np.linspace(0, 1.3, m)
    Q = np.empty((m, n))
    y = np.r_[-np.geomspace(1e3, 1e-4, 4000), 0, np.geomspace(1e-4, 1e3, 4000)]
    for i, t in enumerate(T):
        F = (w * norm.cdf(y[:, None] / np.exp(t * x - t * t / 2))).sum(1)
        F, k = np.unique(F, return_index=True)
        Q[i] = np.interp(u, F, y[k])
    Q = (Q - Q[:, ::-1]) / 2
    return T, Q


def quant(s, tau, n=1000):
    """[n, blocks] sorted quantiles for sizes s and tails tau"""
    T, Q = qtable(n)
    t = np.clip(tau, 0, 1.2999) / (T[1] - T[0])
    i = t.astype(int)
    f = t - i
    return ((1 - f) * Q[i].T + f * Q[i + 1].T) * s


def spread(l, fmt):
    """bucket forecasts -> one per step, smooth in log time"""
    B = np.array(BUCK[fmt])
    S = FMT[fmt]["steps"]
    x = np.log1p((B[:, 0] + B[:, 1] - 1) / 2.0)
    q = np.log1p(np.arange(S))
    k = np.clip(np.searchsorted(x, q) - 1, 0, len(x) - 2)
    f = np.clip((q - x[k]) / (x[k + 1] - x[k]), 0, 1)
    return l[:, k] * (1 - f) + l[:, k + 1] * f


class Storm:
    def __init__(self, fmt, cut, tag="", seed=0):
        with open(f"{W}/model_{fmt}_{cut}{tag}.pkl", "rb") as h:
            self.M = pickle.load(h)
        self.fmt, self.cut, self.seed = fmt, cut, seed
        self.sea = {}
        self.gb = None
        if "gbm" in self.M:
            import lightgbm as lgb

            self.gb = lgb.Booster(model_str=self.M["gbm"])
        try:
            with open(f"{W}/calib_{fmt}_{cut}{tag}.pkl", "rb") as h:
                self.C = pickle.load(h)
        except FileNotFoundError:
            one = np.array([0.0, 0.0, 1.0, 0.0])  # no extra calibration: every interval gets the width and tails the steps imply, evenly sampled
            self.C = dict(
                b={(i, k): one for i in range(len(self.M["assets"])) for k in LV[fmt]},
                g={(i, k): one for i in range(len(self.M["assets"])) for k in GAPS[fmt]},
                mix=dict(p=0.45, pg=0.0, b=0.45, half=60.0),
            )

    def season(self, a):
        if a not in self.sea:
            with open(f"{W}/sea_{self.cut}_{a}.pkl", "rb") as h:
                self.sea[a] = pickle.load(h)
        return self.sea[a]

    def level(self, K, A, R, nb, i):
        """log size per prompt and bucket"""
        from fit import lin_x

        M = self.M
        j = [K.index(k) for k in M["K"][:-1]]
        A = np.c_[A[:, j], np.full(len(A), i, "f4")]
        n = len(R)
        l = np.empty((n, nb))
        for b in range(nb):
            w, mu, sd = M["lin"][b]
            X, _, _ = lin_x(M["K"], A[b * n : (b + 1) * n], mu, sd, len(M["assets"]))
            l[:, b] = X @ w.astype("f4") + R
        if self.gb is not None:
            l += self.gb.predict(A, num_threads=1).reshape(nb, n).T
        return l

    def prepare(self, asset, g, sts, bv, px):
        """forecast for start minutes g given filter states; uses only bars up to g - lag"""
        fmt = self.fmt
        F = FMT[fmt]
        st = sts[asset]
        e = g - F["lag"]
        X = st.at(e)
        R = X["a360"].copy()
        X["R"] = R
        S, inc = F["steps"], F["inc"]
        i = g - px.t0
        k = i[:, None] + 1 + np.arange(S * inc)[None]
        sc = st.sea.scale((px.t0 + k).ravel()).reshape(len(g), S, inc)
        V = np.sqrt((sc**2).sum(2))
        now = np.sqrt(np.stack([(st.sea.scale(e - q) ** 2) for q in range(60)]).mean(0))
        K, A = design(asset, X, V, now, fmt, g, st, {b: sts[b] for b in ("BTC", "ETH")}, bv)
        a = self.M["assets"].index(asset)
        l = self.level(K, A, R, len(BUCK[fmt]), a)
        mid = g[:, None] + 1 + inc * np.arange(S)[None] + inc // 2
        ses = st.sea.ses(mid.ravel()).reshape(mid.shape)
        b = np.zeros(S, int)
        [b.__setitem__(slice(*x), q) for q, x in enumerate(BUCK[fmt])]
        return dict(
            g=g, s=V * np.exp(spread(l, fmt)), tau=self.M["tau"][b[None], a, ses], p0=np.exp(st.logc[e - px.t0 - st.i0]), a=a, tick=tick(px.c, e - px.t0)
        )

    def fn(self, P, matched=True, snap=True):
        at = {int(x): i for i, x in enumerate(P["g"])}
        fmt = self.fmt
        inc = FMT[fmt]["inc"]
        C = self.C

        def f(px, fmt_, g):
            i = at[int(g)]
            s, tau = P["s"][i], P["tau"][i]
            rng = np.random.default_rng([self.seed, int(g) % 2**31])
            S = len(s)
            h = np.arange(S) * inc
            v = C["mix"] if C else dict(p=0.45, pg=0.0, b=0.45, half=60.0, cap=0.95)
            fp = np.clip(v["p"] + v["pg"] * np.log1p(h / 60.0), 0, 0.95)
            fb = np.minimum(v["b"], 1 - fp)
            r, sd = paths.simulate(s, rng, tp=tau * np.sqrt(fp), tb=tau * np.sqrt(fb), tw=tau * np.sqrt(np.maximum(1 - fp - fb, 0)), half=v["half"], inc=inc)
            if matched and C:
                r = C_match(r, sd, s, tau, C, P["a"], fmt)
            p = paths.to_prices(P["p0"][i], r)
            if snap and P["tick"][i] > 0:
                p = np.maximum(np.round(p / P["tick"][i]), 1) * P["tick"][i]
            return p

        return f


def tick(c, i):
    """smallest price step seen in the last 3,000 closes"""
    o = np.zeros(len(i))
    last = {}
    for k, j in enumerate(i):
        d = j // 10080
        if d not in last:
            x = c[max(0, j - 3000) : j + 1]
            x = x[np.isfinite(x)]
            last[d] = next((10.0**-q for q in range(9) if np.all(np.abs(x * 10.0**q - np.round(x * 10.0**q)) < 1e-6 * np.maximum(1, x * 10.0**q))), 0.0)
        o[k] = last[d]
    return o


def part(C, a, k, n, kind):
    """extra width and tail number of block j of length k"""
    return C[kind][(a, k)]


def C_match(r, sd, s, tau, C, a, fmt):
    S = len(s)
    v2 = s * s
    cs = np.r_[0, np.cumsum(v2)]
    t2 = np.r_[0, np.cumsum(v2 * tau)]
    done = [(k, "b") for k in LV[fmt]] + [(k, "g") for k in GAPS[fmt] if k not in LV[fmt]]
    n = len(r)
    for k, kind in done:
        if kind == "b":
            nb = S // k
            e = np.arange(nb + 1) * k
            ss = np.sqrt(np.diff(cs[e]))
            tt = np.diff(t2[e]) / np.diff(cs[e])
            c0, c1, t0, t1 = C["b"][(a, k)]
            x = np.log1p((e[:-1] + k / 2) / 12.0)
            q = quant(ss * np.exp(c0 + c1 * x), np.clip(tt * t0 + t1, 0, 1.25), n)
            cur = r[:, : nb * k].reshape(n, nb, k).sum(2)
        else:
            nb = 1
            ss = np.sqrt(cs[k])
            tt = t2[k] / cs[k]
            c0, _, t0, t1 = C["g"][(a, k)]
            q = quant(np.array([ss * np.exp(c0)]), np.array([np.clip(tt * t0 + t1, 0, 1.25)]), n)
            cur = r[:, :k].sum(1)[:, None]
        o = np.argsort(cur, 0, kind="stable")
        d = np.empty_like(cur)
        np.put_along_axis(d, o, q, 0)
        d -= cur
        w = sd[:, : nb * k].reshape(n, nb, k) ** 2
        w = w / w.sum(2, keepdims=True)
        r[:, : nb * k] += (d[:, :, None] * w).reshape(n, nb * k)
    return r
