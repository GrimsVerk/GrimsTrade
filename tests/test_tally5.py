"""Offline tests of research/lib/tally5.py (pure pieces of the robust IR map)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t5: Any = importlib.import_module("tally5")
pp: Any = importlib.import_module("panelpower1")
t4: Any = importlib.import_module("tally4")


def test_bartlett_equals_the_fitters_cross() -> None:
    g = np.random.default_rng(0).standard_normal((40, 3))
    for lags in (0, 1, 6, 18):
        assert np.allclose(t5.bartlett(g, lags), pp._cross(g, g, lags))


def test_block_lengths() -> None:
    assert t5.block_len("A2", 18, 12) == 12
    assert t5.block_len("A3", 18, 12) == 24
    assert t5.block_len("A3", 6, 12) == 12
    assert t5.block_len("A3", 4, 4) == 8
    assert t5.block_len("A3", 2, 1) == 3
    assert t5.block_len("A3", 1, 1) == 2
    assert t5.block_len("A2", 2, 1) == 1


def test_block_var_sums_blocks_and_counts_partial() -> None:
    g = np.arange(1.0, 8.0)[:, None]  # 1..7
    v, nb = t5.block_var(g, 3)  # blocks 1+2+3, 4+5+6, 7
    assert nb == 3 and np.allclose(v, [6.0**2 + 15.0**2 + 7.0**2])
    v1, nb1 = t5.block_var(g, 1)
    assert nb1 == 7 and np.allclose(v1, t5.bartlett(g, 0))


def test_scores_reproduce_dk_t() -> None:
    rng = np.random.default_rng(1)
    n, n_p = 60, 20
    p0 = np.repeat(np.arange(n_p), 3)
    z = np.column_stack([np.ones(n), rng.standard_normal(n)])
    q, _ = np.linalg.qr(z)
    y = rng.standard_normal(n)
    x = rng.standard_normal((n, 4))
    by, sxx, g = t5.scores(q, y, x, p0, n_p)
    xt = x - q @ (q.T @ x)
    yt = y - q @ (q.T @ y)
    b_ols = np.linalg.lstsq(np.column_stack([z, x[:, 0]]), y, rcond=None)[0][-1]
    assert abs(by[0] - b_ols) < 1e-10
    assert np.allclose(sxx, (xt * xt).sum(axis=0))
    assert np.allclose(g.sum(axis=0), 0.0, atol=1e-10)  # normal equations
    assert np.allclose(by, (xt * yt[:, None]).sum(axis=0) / sxx)


def test_delta_scaled() -> None:
    t0 = np.array([0.5, -1.0])
    t = np.vstack([t0, t0 - np.array([1.0, 3.0])])
    assert np.allclose(t5.delta_scaled(t, np.ones(2)), t4.delta(t))
    assert np.allclose(t5.delta_scaled(t, np.array([0.5, 1.0])), [0.0, 1.75])


def test_redemean_equals_demeaning_the_raw() -> None:
    rng = np.random.default_rng(2)
    raw = rng.standard_normal((10, 7, 3))
    seven = raw - raw.mean(axis=1, keepdims=True)
    cols = [0, 2, 3, 6]
    four = raw[:, cols] - raw[:, cols].mean(axis=1, keepdims=True)
    assert np.allclose(t5.redemean(seven, cols), four)
