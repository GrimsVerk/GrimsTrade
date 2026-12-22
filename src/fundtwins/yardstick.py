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
    y = y[ok]
    x = x[ok]
    usable = [j for j in range(x.shape[1]) if np.isfinite(x[:, j]).all()]
    y = y - y.mean()
    z = x - np.where(np.isfinite(x), x, 0).mean(axis=0)
    n = len(y)
    picked: list[int] = []
    score = n * np.log(max(float(y @ y), 1e-12) / n)
    while len(picked) < most:
        best: tuple[float, int] | None = None
        for j in usable:
            if j in picked:
                continue
            a = z[:, [*picked, j]]
            b, *_ = np.linalg.lstsq(a, y, rcond=None)
            u = y - a @ b
            s = n * np.log(max(float(u @ u), 1e-12) / n) + np.log(n) * (len(picked) + 1)
            if best is None or s < best[0]:
                best = (float(s), j)
        if best is None or best[0] >= score - 2 * np.log(max(len(usable), 2)):
            break
        score = best[0]
        picked.append(best[1])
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
