"""The standard rivals. Each gives every step's expected size and tail number; all but the contest's sample entry then use exactly our own path maker
(storm.fan), so they can lose only on what they know about wildness."""

import ast, os
import numpy as np
from scipy.optimize import minimize
from base import *
import shape
from feats import BUCK
from storm import fan, spread, tick

NAME = {"SPY": "SP500", "NVDA": "NVDAX", "TSLA": "TSLAX", "AAPL": "AAPLX", "GOOGL": "GOOGLX", "CL": "WTIOIL", "PAXG": "XAU", "QQQ": "SP500"}


def sample_table():
    """the width table of the contest's sample entry, read from its source"""
    t = open(f"{os.environ.get('SYNTH_SUBNET', DATA + '/ext/synth-subnet')}/synth/miner/simulations.py").read()
    for n in ast.parse(t).body:
        if isinstance(n, ast.Assign) and n.targets[0].id == "SIGMA_MAP":
            return ast.literal_eval(n.value)


def sample_entry(asset):
    s0 = sample_table().get(NAME.get(asset, asset), 0.005)
    rng = np.random.default_rng(1)

    def fn(px, fmt, g):
        F = FMT[fmt]
        s = s0 * np.sqrt(F["inc"] / 60)
        return px.c[g - F["lag"] - px.t0] * np.concatenate([np.ones((1000, 1)), np.cumprod(1 + rng.normal(0, s, (1000, F["steps"])), 1)], 1)

    return fn


def flat_season(px, cut):
    """time of day only: hour-of-week shape, no news and no single-minute habits (the usual textbook version)"""
    s = Season(px, cut)
    P = np.concatenate([s.P[d] for d in range(7)])
    h = np.convolve(np.r_[P[-30:], P, P[:30]], np.ones(61) / 61, "valid")
    s.P = h.reshape(7, 1440) / h.mean()
    s.E = {k: (e, np.ones(len(v))) for k, (e, v) in s.E.items()}
    return s


class Standard:
    """kind: 'fixed' (one trailing window), 'ewma' (moving average), 'har' (hour, day, week, month volatilities + time of day),
    'har2' (the recipe the contest's toolkit entries describe, rebuilt here: moving averages of move sizes and ranges over seven memories, minute habits, scheduled news).
    Fitted like our own model: a separate level for every stretch of the window and a separate tail number for every stretch and session, on the contest's score
    of data before `cut`; the best of several memory settings is kept. Differences that remain: fewer inputs, and one coin at a time."""

    def __init__(self, kind, px, fmt, cut, train_from, every=None, seed=5):
        from feats import prompts
        from fit import pieces

        F, B = FMT[fmt], BUCK[fmt]
        self.kind, self.fmt, self.asset = kind, fmt, px.asset
        self.sea = flat_season(px, cut) if kind == "har" else Season(px, cut) if kind == "har2" else None
        old = slice(0, px.cols(cut))
        self.cap = float(60 * np.nanmean(np.abs(px.r[old]) / (self.sea.scale(px.m[old]) if self.sea is not None else 1.0)))
        self.st = _Roll(px, self.sea, self.cap)
        g = prompts(px, fmt, minute(train_from), cut, every or (45 if fmt == "1h" else 120), seed)
        n = len(g)
        k = (g - px.t0)[:, None] + F["inc"] * np.arange(F["steps"] + 1)[None]
        Z, U = pieces(np.diff(np.log(px.c[k]), axis=1), self.st.steps(k), B)
        U = U * (1e4 / F["steps"])
        w1 = np.ones(n)
        ses = [ses_of(px.asset, g + F["inc"] * (p + q) // 2) for p, q in B]
        self.best = None
        for spec in self.st.specs(kind):
            X = self.st.x(spec, g - F["lag"])
            mu, sd = X.mean(0), X.std(0)
            mu[-1], sd[-1] = 0.0, 1.0
            Xs = (X - mu) / sd  # well-scaled inputs, so the search ends at the optimum and not where it started
            total, W, T = 0.0, [], np.empty((len(B), 4))
            for j in range(len(B)):
                z, u = Z[j * n : (j + 1) * n], U[j * n : (j + 1) * n]
                tau = np.full(n, 0.5)
                w = np.r_[sd[:-1] / max(1, X.shape[1] - 1), (mu[:-1] / max(1, X.shape[1] - 1)).sum()]

                def f(w):
                    L, G1, _ = shape.loss_grad(np.clip(Xs @ w, -14, 0), tau, z, u, w1, shape.G, shape.DG, shape.YG)
                    return L.mean(), Xs.T @ G1 / n

                for _ in range(2):  # widths, tails, widths again
                    w = minimize(f, w, jac=True, method="L-BFGS-B", options=dict(maxiter=500, ftol=1e-11, gtol=1e-7)).x
                    l = np.clip(Xs @ w, -14, 0)
                    for q in range(4):
                        s = ses[j] == q
                        s = s if s.sum() >= 500 else np.ones(n, bool)
                        T[j, q] = shape.best_tail(l[s], z[s], u[s], w1[s])
                    tau = T[j][ses[j]]
                total += shape.loss_grad(l, tau, z, u, w1, shape.G, shape.DG, shape.YG)[0].mean()
                p = w / sd
                p[-1] = w[-1] - (w[:-1] * mu[:-1] / sd[:-1]).sum()
                W.append(p)
            if self.best is None or total < self.best[0]:
                self.best = (float(total), spec, np.array(W), T.copy())
        self.tried = len(self.st.specs(kind))

    def __getstate__(self):
        return {k: v for k, v in self.__dict__.items() if k != "st"}

    def attach(self, px):
        self.st = _Roll(px, self.sea, self.cap)
        return self

    def sizes(self, px, g):
        """each step's expected size and tail number"""
        F = FMT[self.fmt]
        _, spec, W, T = self.best
        i, S, inc = g - px.t0, F["steps"], F["inc"]
        l = np.clip(self.st.x(spec, np.array([g - F["lag"]])) @ W.T, -14, 0)
        b = np.zeros(S, int)
        for j, (p, q) in enumerate(BUCK[self.fmt]):
            b[p:q] = j
        ses = ses_of(px.asset, g + 1 + inc * np.arange(S) + inc // 2)
        return self.st.steps(i + inc * np.arange(S + 1)[None])[0] * np.exp(spread(l, self.fmt)[0]), T[b, ses]

    def __call__(self, px, fmt, g):
        s, tau = self.sizes(px, g)
        e = g - FMT[fmt]["lag"] - px.t0
        return fan(px.c[e], s, tau, tick(px.c, np.array([e]))[0], fmt, g)


class _Roll:
    """trailing volatilities of 5-minute moves (1-minute for moving averages), optionally with time of day taken out"""

    def __init__(self, px, sea, cap):
        self.px = px
        s = sea.scale(px.m) if sea is not None else np.ones(px.n)
        self.cs2 = np.r_[0, np.cumsum(s * s)]
        r = np.where(np.isfinite(px.r), px.r, 0.0) / s
        self.r = np.clip(r, -cap, cap)
        self.c2 = np.r_[0, np.cumsum(self.r**2)]
        self.ew = {}
        self.a = np.minimum(np.abs(px.r) / s, cap)
        self.pk = np.minimum(px.pk / s**2, cap**2)

    def steps(self, k):
        return np.sqrt(np.diff(self.cs2[k + 1], axis=1))

    def specs(self, kind):
        if kind == "fixed":
            return [(d * 1440,) for d in (7, 14, 30, 60, 90, 180, 365)]
        if kind == "ewma":
            return [15, 30, 60, 120, 240, 480, 960, 1440, 2880, 5760, 10080]
        if kind == "har2":
            return [("a5", "a15", "a60", "a360", "a1440", "a10080", "a43200", "p15", "p360"), ("a15", "a120", "a1080", "a10080", "a43200", "p60")]
        return [(60, 1440, 10080, 43200), (60, 360, 1440, 10080, 43200), (1440, 10080, 43200)]

    def win(self, w, m):
        i = m - self.px.t0 + 1
        return 0.5 * np.log((self.c2[i] - self.c2[np.maximum(i - w, 0)]) / np.minimum(w, i) + 1e-14)

    def x(self, spec, m):
        if isinstance(spec, tuple) and isinstance(spec[0], str):
            for w in spec:
                if w not in self.ew:
                    self.ew[w] = (
                        np.log(ewma(self.a, float(w[1:])) * np.sqrt(np.pi / 2) + 1e-7) if w[0] == "a" else 0.5 * np.log(ewma(self.pk, float(w[1:])) + 1e-14)
                    )
            return np.stack([self.ew[w][m - self.px.t0] for w in spec] + [np.ones(len(m))], 1)
        if isinstance(spec, tuple):
            return np.stack([self.win(w, m) for w in spec] + [np.ones(len(m))], 1)
        if spec not in self.ew:
            self.ew[spec] = 0.5 * np.log(ewma(self.r**2, float(spec)) + 1e-14)
        return np.stack([self.ew[spec][m - self.px.t0], np.ones(len(m))], 1)
