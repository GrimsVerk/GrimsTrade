"""The contest's score (CRPS) of a move, in closed form, for a bell curve whose width is itself uncertain (log-width sd = tau).
Used only to fit; every reported score comes from the contest's own unchanged code."""

import numpy as np
from numba import njit
from scipy.stats import norm

TAU = np.linspace(0, 1.3, 27)
YG = np.r_[np.linspace(0, 8, 321), np.geomspace(8.1, 400, 120)]


def _tab():
    x, w = np.polynomial.hermite_e.hermegauss(41)
    w = w / w.sum()
    G = np.empty((len(TAU), len(YG)))
    D = G.copy()
    for i, t in enumerate(TAU):
        s = np.exp(t * x - t * t / 2)
        y = YG[:, None] / s
        exy = (w * (YG[:, None] * (2 * norm.cdf(y) - 1) + 2 * s * norm.pdf(y))).sum(1)
        exx = (w[:, None] * w[None] * np.sqrt(s[:, None] ** 2 + s[None] ** 2)).sum() * np.sqrt(2 / np.pi)
        G[i] = exy - 0.5 * exx
        D[i] = (w * (2 * norm.cdf(y) - 1)).sum(1)
    return G, D


G, DG = _tab()


@njit(cache=True)
def look(y, i, f, G, YG):
    n = len(YG)
    if y >= YG[-1]:
        return (1 - f) * G[i, -1] + f * G[i + 1, -1] + (y - YG[-1])
    lo, hi = (min(int(y / 0.025), 319), 0) if y < 8 else (np.searchsorted(YG, y) - 1, 0)
    lo = min(max(lo, 0), n - 2)
    u = (y - YG[lo]) / (YG[lo + 1] - YG[lo])
    return (1 - f) * ((1 - u) * G[i, lo] + u * G[i, lo + 1]) + f * ((1 - u) * G[i + 1, lo] + u * G[i + 1, lo + 1])


@njit(cache=True)
def loss_grad(l, tau, Z, U, wt, G, DG, YG):
    """row loss = sum_j U_j e^l g(|Z_j| e^-l); returns loss, d/dl and a positive curvature. Z = |move|/usual scale, U = usual scale weight"""
    n, J = Z.shape
    L = np.zeros(n)
    g = np.zeros(n)
    h = np.zeros(n)
    for r in range(n):
        s = np.exp(l[r])
        t = min(max(tau[r] / 0.05, 0.0), 25.999)
        i = int(t)
        f = t - i
        for j in range(J):
            if U[r, j] <= 0:
                continue
            y = Z[r, j] / s
            a = look(y, i, f, G, YG)
            d = look(y, i, f, DG, YG) if y < YG[-1] else 1.0
            c = s * U[r, j] * wt[r]
            L[r] += c * a
            g[r] += c * (a - y * d)
            h[r] += c * 0.30
    return L, g, h


def crps(y, s, tau):
    """closed-form score of moves y for scale s (arrays)"""
    y = np.abs(np.asarray(y, float))
    s, tau = np.broadcast_arrays(np.asarray(s, float), np.asarray(tau, float))
    s = np.broadcast_to(s, y.shape)
    tau = np.broadcast_to(tau, y.shape)
    return _crps(y.ravel(), s.ravel(), tau.ravel(), G, YG).reshape(y.shape)


@njit(cache=True)
def _crps(y, s, tau, G, YG):
    o = np.empty(len(y))
    for k in range(len(y)):
        t = min(max(tau[k] / 0.05, 0.0), 25.999)
        i = int(t)
        o[k] = s[k] * look(y[k] / s[k], i, t - i, G, YG)
    return o


def best_tail(l, Z, U, w):
    """tail number with the lowest score for given log sizes: a grid, then a parabola through its lowest point"""
    T = np.linspace(0, 1.2, 13)
    v = [loss_grad(l, np.full(len(l), x), Z, U, w, G, DG, YG)[0].mean() for x in T]
    i = min(max(0, int(np.argmin(v)) - 1), len(T) - 3)
    o = np.polyfit(T[i:][:3], v[i:][:3], 2)
    return float(np.clip(-o[1] / (2 * o[0]) if o[0] > 0 else T[int(np.argmin(v))], 0, 1.2))
