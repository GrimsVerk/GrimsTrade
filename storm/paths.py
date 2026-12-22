"""1,000 price paths from a forecast of each step's size, with tails, bursts and evenly spread samples."""

import numpy as np
from scipy.special import ndtri
from numba import njit

_S = {}


def strat(n, cols, rng):
    """bell-curve draws spread evenly over 1,000 equal slices, shuffled per column"""
    if n not in _S:
        b = ndtri((np.arange(n) + 0.5) / n)
        _S[n] = b / np.sqrt((b * b).mean())
    return rng.permuted(np.repeat(_S[n][:, None], cols, 1), axis=0)


def simulate(sc, rng, n=1000, tp=0.25, tb=0.2, half=60.0, tw=0.2, inc=1, theta=0.0):
    """sc: average |move| / sqrt(2/pi) of each step (log price). log-width = path part tp (may vary by step) + bursts tb with half-life `half` minutes + noise tw."""
    S = len(sc)
    tp, tb, tw = [np.broadcast_to(np.asarray(x, float), S) for x in (tp, tb, tw)]
    g = tp[None] * strat(n, 1, rng)
    rho = 0.5 ** (inc / half)
    e = strat(n, S, rng)
    w = np.empty((n, S))
    w[:, 0] = e[:, 0]
    for k in range(1, S):
        w[:, k] = rho * w[:, k - 1] + np.sqrt(1 - rho * rho) * e[:, k]
    g = g + tb[None] * w + tw[None] * strat(n, S, rng)
    v = tp**2 + tb**2 + tw**2
    s = sc[None] * np.exp(g - v[None] / 2)
    z = strat(n, S, rng)
    r = s * z
    if theta:
        r[:, 1:] += theta * r[:, :-1]
    return r, s


def match(r, s, levels, target):
    """move each block's moves rank by rank onto target(k) -> [n, blocks] sorted quantiles; fine blocks first"""
    n, S = r.shape
    r = r.copy()
    for k in levels:
        nb = S // k
        q = target(k)
        if q is None:
            continue
        cur = r[:, : nb * k].reshape(n, nb, k).sum(2)
        o = np.argsort(cur, 0, kind="stable")
        d = np.empty_like(cur)
        np.put_along_axis(d, o, q, 0)
        d -= cur
        w = s[:, : nb * k].reshape(n, nb, k) ** 2
        w = w / w.sum(2, keepdims=True)
        r[:, : nb * k] += (d[:, :, None] * w).reshape(n, nb * k)
    return r


def to_prices(p0, r):
    c = np.cumsum(r, 1)
    c = np.clip(c, -2, 2)
    return p0 * np.exp(np.concatenate([np.zeros((len(r), 1)), c], 1))
