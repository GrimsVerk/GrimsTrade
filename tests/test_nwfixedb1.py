"""Offline tests for research/lib/nwfixedb1.py (lane nw-fixedb-1)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import gatenull4  # type: ignore[import-not-found]  # noqa: E402
import nwfixedb1 as nf  # type: ignore[import-not-found]  # noqa: E402


def test_critical_values_match_dk_smallt_1() -> None:
    # dk-smallt-1: FB 2.243 / 2.050 at T 30 / 88 with 2 lags; KV cubic 2.261 / 2.062.
    assert abs(nf.cv_fb(30, 2) - 2.243) < 1e-3
    assert abs(nf.cv_fb(88, 2) - 2.050) < 1e-3
    assert abs(nf.cv_kv(30, 2) - 2.261) < 1e-3
    assert abs(nf.cv_kv(88, 2) - 2.062) < 1e-3
    assert nf.cv_fb(37, 3) > nf.cv_fb(69, 2) > 1.96


def test_block_multipliers_are_rademacher_and_constant_within_blocks() -> None:
    w = nf.multipliers(np.random.default_rng(1), 37, 500, 8)
    assert w.shape == (37, 500)
    assert set(np.unique(w)) == {-1.0, 1.0}
    for start in range(0, 37, 8):
        blk = w[start : start + 8]
        assert (blk == blk[0]).all()
    assert abs(w[0].mean()) < 0.15  # balanced signs


def _toy(n: int = 40, s: int = 3, seed: int = 0) -> tuple[np.ndarray, ...]:
    rng = np.random.default_rng(seed)
    z = np.column_stack([rng.normal(size=n), np.ones(n)])
    y = rng.normal(size=(n, s))
    x = rng.normal(size=(n, s))
    period = np.arange(1900, 1900 + n)
    return z, y, x, period


def test_boot_t_equals_direct_fit_on_null_residuals() -> None:
    z, y, x, period = _toy()
    tb = nf.boot_t(y, z, x, period, 3, np.random.default_rng(5), 4, nb=7)
    w = nf.multipliers(np.random.default_rng(5), 40, 3 * 7, 4)
    beta = np.linalg.lstsq(z, y, rcond=None)[0]
    e = y - z @ beta
    for j in range(3):
        for b in range(7):
            ys = z @ beta[:, j] + e[:, j] * w[:, j * 7 + b]  # null imposed, z's part kept
            _, t = gatenull4.nw_t_cols(ys, z, x[:, [j]], period, 3)
            assert abs(t[0] - tb[j, b]) < 1e-9


def test_boot_reject_rule() -> None:
    tb = np.tile(np.linspace(-3, 3, 199), (2, 1))
    rej = nf.boot_reject(np.array([2.99, 0.5]), tb)
    assert rej.tolist() == [True, False]


def test_wild_bootstrap_size_on_iid_outcome() -> None:
    # iid outcome, iid dose: the row-wise wild bootstrap rejects near 5% (deterministic seed).
    rng = np.random.default_rng(11)
    n, s = 60, 400
    z = np.ones((n, 1))
    y = rng.normal(size=(n, s))
    x = rng.normal(size=(n, s))
    period = np.arange(n)
    _, t0 = gatenull4.nw_t_cols(y, z, x, period, 2)
    rej = nf.boot_reject(t0, nf.boot_t(y, z, x, period, 2, rng, 1, nb=99))
    assert 0.01 < rej.mean() < 0.10
