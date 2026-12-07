"""Offline tests for research/lib/regimenull2.py (lane regime-null-2)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
r2: Any = importlib.import_module("regimenull2")
nw_t_cols: Any = importlib.import_module("gatenull4").nw_t_cols


def test_block_permutation_uses_each_row_once_inside_its_regime() -> None:
    c = np.arange(1000, 1400)
    regs = r2.regime_rows(c, 1017)  # a 17-row first regime, as D86
    rng = np.random.default_rng(1)
    for L in (13, 24):
        ix = r2.bp_index(rng, regs, len(c), L)
        assert sorted(ix.tolist()) == list(range(len(c)))
        assert (c[ix] < 1017).tolist() == (c < 1017).tolist()


def test_block_permutation_keeps_runs_of_consecutive_rows() -> None:
    c = np.arange(0, 240)
    ix = r2.bp_index(np.random.default_rng(2), r2.regime_rows(c, 120), 240, 24)
    steps = np.diff(ix[:120])
    # within a regime of 120 rows cut into 5 blocks, at most 4 block joins plus 1 wrap per block
    assert (steps != 1).sum() <= 9


def test_stationary_bootstrap_stays_in_regime() -> None:
    c = np.arange(0, 300)
    regs = r2.regime_rows(c, 100)
    ix = r2.sb_index(np.random.default_rng(3), regs, 300, 13)
    assert (ix[:100] < 100).all() and (ix[100:] >= 100).all()


def test_identity_map_gives_true_t_and_null_keeps_regime_means() -> None:
    rng = np.random.default_rng(4)
    n = 200
    c = np.arange(n)
    z = np.column_stack([np.ones(n), rng.standard_normal(n)])
    x = rng.standard_normal((n, 3))
    y = rng.standard_normal(n) + 0.5 * (c >= 100)
    t0 = nw_t_cols(y, z, x, c, 4)[1]
    regs = r2.regime_rows(c, 100)
    ix = r2.bp_index(rng, regs, n, 13)
    assert np.isclose(y[ix][:100].mean(), y[:100].mean())
    assert np.isclose(y[ix][100:].mean(), y[100:].mean())
    nl = r2.tnull(y, z, x, c, 4, 100, 13, np.random.default_rng(5), draws=20)
    assert nl.shape == (3, 20)
    cnt = r2.tn_count(t0, nl, 1)
    assert ((cnt >= 0) & (cnt <= 20)).all()


def test_flat_design_removes_the_regime_step() -> None:
    n = 120
    c = np.arange(n)
    y = np.where(c >= 60, 1.0, 0.0) + np.linspace(0, 0.1, n)
    d = r2.Design("D0", c, y, np.ones((n, 1)), 1, (3,), 60, 80, 0.9, 0.01, 1, -10, 12)
    f = r2.flat(d)
    assert f.name == "D0f" and f.seed_name == "D0"
    assert np.isclose(f.y[:60].mean(), f.y[60:].mean())
