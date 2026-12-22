"""The fair comparison for a fund: up to four cheap index funds that together moved most like it.

Chosen on ups and downs only (months are centred first), so a fund's edge plays no part in the
choice. The candidates are fixed beforehand and are funds anyone could buy.
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

from fundtwins.luck import Edge, F, edge


def choose(y: F, x: F, most: int = 4) -> list[int]:
    """Columns of ``x`` picked forward while the Bayesian criterion still improves,
    by enough that the length of the shelf (every fund on it is a try) is paid for."""
    ok = np.isfinite(y)
    y, x = y[ok], x[ok]
    usable = np.nonzero(np.isfinite(x).all(axis=0))[0]
    n = len(y)
    left = y - y.mean()
    q = x[:, usable] - x[:, usable].mean(axis=0)
    size = (q**2).sum(axis=0)
    fee = np.log(n) + 2 * np.log(max(len(usable), 2))
    picked: list[int] = []
    rss = max(float(left @ left), 1e-12)
    while len(picked) < min(most, len(usable)):
        # q holds what each candidate adds beyond the picked ones
        own = (q**2).sum(axis=0)
        fresh = own > 1e-9 * size
        gain = np.where(fresh, (q.T @ left) ** 2 / np.where(fresh, own, 1.0), 0.0)
        k = int(np.argmax(gain))
        new = max(rss - float(gain[k]), 1e-12)
        if n * np.log(rss / new) <= fee:
            break
        d = q[:, k] / np.sqrt(own[k])
        left = left - d * (d @ left)
        q = q - np.outer(d, d @ q)
        rss = new
        picked.append(int(usable[k]))
    return picked


def rate(y: F, x: F, cash: F, most: int = 4) -> tuple[Edge, list[int], F]:
    """Edge of ``y`` over its chosen mix, the mix, and the unexplained part of every month."""
    ex = x - cash[:, None]
    ey = y - cash
    cols = choose(ey, ex, most)
    e = edge(ey, ex[:, cols])
    fit = np.full(len(y), e.yearly / 12)
    if cols:
        fit = fit + ex[:, cols] @ np.array(e.betas)
    resid: npt.NDArray[np.float64] = ey - fit
    return e, cols, resid
