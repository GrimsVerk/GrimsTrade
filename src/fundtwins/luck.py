"""Skill or luck: is a fund's yearly edge over its yardstick more than chance, given how many
funds were tested?

Edge = the part of the monthly return that a mix of cheap index funds does not explain, after the
fund's own fees. Standard errors are Newey-West. The correction for many tries is the stepdown of
Romano and Wolf (2005): residual months are redrawn together for all funds, so funds that move
together are not counted as separate proofs.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

F = npt.NDArray[np.float64]


@dataclass(frozen=True)
class Edge:
    months: int
    yearly: float  # percent a year
    se: float
    t: float
    r2: float
    te: float  # yearly wobble around the yardstick, percent
    betas: tuple[float, ...]


def newey_west(x: F, u: F, lags: int) -> F:
    """Covariance of OLS coefficients."""
    n, k = x.shape
    inv = np.linalg.inv(x.T @ x)
    s = x * u[:, None]
    m = s.T @ s
    for lag in range(1, lags + 1):
        g = s[lag:].T @ s[:-lag]
        m += (1 - lag / (lags + 1)) * (g + g.T)
    out: F = inv @ m @ inv * n / max(n - k, 1)
    return out


def edge(y: F, x: F, lags: int = 3) -> Edge:
    """``y`` fund minus cash, ``x`` yardsticks minus cash (one column each), monthly percent."""
    ok = np.isfinite(y) & np.isfinite(x).all(axis=1)
    y, x = y[ok], x[ok]
    n = len(y)
    z = np.column_stack([np.ones(n), x])
    b, *_ = np.linalg.lstsq(z, y, rcond=None)
    u = y - z @ b
    se = float(np.sqrt(newey_west(z, u, lags)[0, 0]))
    dof = max(n - z.shape[1], 1)
    var = float(((y - y.mean()) ** 2).sum())
    return Edge(
        months=n,
        yearly=float(b[0]) * 12,
        se=se * 12,
        t=float(b[0]) / se if se > 0 else 0.0,
        r2=1 - float((u**2).sum()) / var if var > 0 else 0.0,
        te=float(np.sqrt((u**2).sum() / dof * 12)),
        betas=tuple(float(v) for v in b[1:]),
    )


def stepdown(t: F, null: F, level: float = 0.05) -> npt.NDArray[np.bool_]:
    """Two-sided Romano-Wolf: ``null`` is draws x funds of t values under no edge."""
    n = len(t)
    win = np.zeros(n, dtype=bool)
    order = np.argsort(-np.abs(t))
    a = np.abs(null)
    while True:
        left = ~win
        if not left.any():
            return win
        bar = np.quantile(np.nanmax(a[:, left], axis=1), 1 - level)
        new = [i for i in order if left[i] and abs(t[i]) > bar]
        if not new:
            return win
        win[new] = True


def bh(p: F, level: float = 0.10) -> npt.NDArray[np.bool_]:
    """Benjamini-Hochberg: at most ``level`` of the funds named are expected to be flukes."""
    n = len(p)
    order = np.argsort(p)
    ok = p[order] <= level * np.arange(1, n + 1) / n
    out = np.zeros(n, dtype=bool)
    if ok.any():
        out[order[: int(np.max(np.nonzero(ok)[0])) + 1]] = True
    return out


def null_t(resid: F, draws: int, seed: int, block: int = 3, lags: int = 3, used: int = 3) -> F:
    """t values of the intercept when the true edge is zero, months redrawn in blocks.

    ``resid`` is months x funds, NaN where a fund did not exist. Every draw uses the same months
    for every fund, and the same kind of standard error as ``edge``: ``lags`` as there, ``used``
    the typical number of yardsticks plus one.
    """
    rng = np.random.default_rng(seed)
    months, funds = resid.shape
    out = np.zeros((draws, funds))
    have = np.isfinite(resid)
    zero = np.where(have, resid - np.nanmean(np.where(have.any(axis=0), resid, 0.0), axis=0), 0.0)
    for d in range(draws):
        starts = rng.integers(0, months, size=months // block + 1)
        idx = ((starts[:, None] + np.arange(block)) % months).ravel()[:months]
        r, h = zero[idx], have[idx]
        n = h.sum(axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            mean = r.sum(axis=0) / n
            u = np.where(h, r - mean, 0.0)
            v = (u**2).sum(axis=0)
            for lag in range(1, lags + 1):
                v += 2 * (1 - lag / (lags + 1)) * (u[lag:] * u[:-lag]).sum(axis=0)
            v = v / n**2 * n / np.maximum(n - used, 1)
            out[d] = np.where((n >= 12) & (v > 0), mean / np.sqrt(v), 0.0)
    return np.nan_to_num(out)


def years_needed(te: float, skill: float = 1.0, z: float = 1.96 + 0.84) -> float:
    """Years of history needed for an 80% chance to prove ``skill`` percent a year."""
    return (z * te / skill) ** 2
