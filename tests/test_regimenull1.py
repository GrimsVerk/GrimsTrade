"""Offline tests for research/lib/regimenull1.py (lane regime-null-1)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
r1: Any = importlib.import_module("regimenull1")
dk_fit: Any = importlib.import_module("gatepower").dk_fit


def test_rotation_stays_in_window_and_is_a_permutation() -> None:
    c = np.arange(100, 300)
    for k in (27, 105, 199):
        ix = r1.idx_rotate(c, k, 100, 299)
        assert ix.min() >= 100 and ix.max() <= 299
        assert sorted(ix.tolist()) == c.tolist()
        assert ix[k] == 100  # row k positions back is the window's first value


def test_blocks_merge_short_block() -> None:
    c = np.arange(0, 900)
    assert r1.blocks(c, 17, 105) == [(0, 899)]  # pre-cut block of 17: merged (W86's case)
    assert r1.blocks(c, 250, 105) == [(0, 249), (250, 899)]
    assert r1.blocks(c, 2000, 105) == [(0, 899)]


def test_block_rotation_keeps_block_values() -> None:
    c = np.arange(0, 600)
    x = np.where(c >= 300, 1.0, 0.0)  # a step at the cut
    ix = r1.family_index(c, "F2", r1.SHIFTS_W, 300)
    for row in ix:
        assert np.array_equal(x[row], x)  # every placebo keeps the step exactly
    ix1 = r1.family_index(c, "F1", r1.SHIFTS_W, 300)
    assert not np.array_equal(x[ix1[0]], x)  # a single-window rotation moves it


def test_fit_cols_matches_dk_fit_with_gaps() -> None:
    rng = np.random.default_rng(3)
    n = 200
    c = np.arange(1000, 1000 + n)
    z = np.column_stack([np.ones(n), rng.standard_normal(n)])
    y = rng.standard_normal(n)
    col = rng.standard_normal(n)
    col[[5, 50, 51]] = np.nan
    t = r1.fit_cols(y, z, c, 4, [col])[0]
    ok = ~np.isnan(col)
    _, tj = dk_fit(np.column_stack([col[ok], z[ok]]), y[ok], c[ok], 4, 0)
    assert abs(t - tj) < 1e-8


def test_real_families_shapes() -> None:
    rng = np.random.default_rng(4)
    c = np.arange(500, 900)
    dose = {
        int(g): float(v) for g, v in zip(range(300, 900), rng.standard_normal(600), strict=True)
    }
    z = np.ones((len(c), 1))
    y = rng.standard_normal(len(c))
    res = r1.real_families(c, y, z, 4, dose, r1.SHIFTS_W, 700)
    for f in r1.FAMS:
        assert res[f].shape == (40,)
        assert not np.isnan(res[f]).any()
