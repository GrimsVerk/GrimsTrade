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

    def fn(self, P):
        at = {int(x): i for i, x in enumerate(P["g"])}

        def f(px, fmt, g):
            i = at[int(g)]
            return fan(P["p0"][i], P["s"][i], P["tau"][i], P["tick"][i], fmt, int(g), self.seed)

        return f


def fan(p0, s, tau, step, fmt, g, seed=0):
    """1,000 price paths from each step's expected size and tail number. The rivals use exactly this too, so they can only lose on what they know about wildness.
    Part of the uncertainty about size is shared by a whole path (45%), part comes in bursts of about an hour (45%), the rest is noise; then the moves of every
    interval length the contest scores are set to evenly spread quantiles, and prices are rounded to the market's price step."""
    rng = np.random.default_rng([seed, int(g) % 2**31])
    r, sd = paths.simulate(s, rng, tp=tau * np.sqrt(0.45), tb=tau * np.sqrt(0.45), tw=tau * np.sqrt(0.1), half=60.0, inc=FMT[fmt]["inc"])
    p = paths.to_prices(p0, even(r, sd, s, tau, fmt))
    return np.maximum(np.round(p / step), 1) * step if step > 0 else p


def tick(c, i):
    """price step at each bar i: the smallest power of ten that fits all of the last 3,000 closes"""
    o = np.zeros(len(i))
    for k, j in enumerate(i):
        x = c[max(0, j - 3000) : j + 1]
        x = x[np.isfinite(x)]
        for q in range(9):
            y = x * 10.0**q
            if np.all(np.abs(y - np.round(y)) < 1e-6 * np.maximum(1, y)):
                o[k] = 10.0**-q
                break
    return o


def even(r, sd, s, tau, fmt):
    """rank by rank, move each interval's moves onto evenly spread quantiles of the width and tails its steps imply; short intervals first"""
    n = len(r)
    cs, ct = np.r_[0, np.cumsum(s * s)], np.r_[0, np.cumsum(s * s * tau)]
    for k, whole in [(k, False) for k in LV[fmt]] + [(k, True) for k in GAPS[fmt] if k not in LV[fmt]]:
        nb = 1 if whole else len(s) // k
        e = np.arange(nb + 1) * k
        v = np.diff(cs[e])
        q = quant(np.sqrt(v), np.clip(np.diff(ct[e]) / v, 0, 1.25), n)
        cur = r[:, : nb * k].reshape(n, nb, k).sum(2)
        o = np.argsort(cur, 0, kind="stable")
        d = np.empty_like(cur)
        np.put_along_axis(d, o, q, 0)
        d -= cur
        w = sd[:, : nb * k].reshape(n, nb, k) ** 2
        r[:, : nb * k] += (d[:, :, None] * (w / w.sum(2, keepdims=True))).reshape(n, nb * k)
    return r
