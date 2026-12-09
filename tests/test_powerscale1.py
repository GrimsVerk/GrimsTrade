"""Offline tests of power-scale-recompute-1's pure pieces (synthetic numbers only)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
ps: Any = importlib.import_module("powerscale1")


def test_bar_is_the_one_sided_z_of_the_family_bar() -> None:
    from statistics import NormalDist

    assert abs(NormalDist().inv_cdf(1 - ps.ALPHA) - ps.Z_BAR) < 5e-4


def test_held_and_withdrawn_rows_are_out() -> None:
    for gid in ("W48", "R73", "W102", "R99", "R36", "W53"):
        assert gid in ps.OUT
    for gid in ("W101", "W95", "W99", "W58", "R106"):
        assert gid not in ps.OUT


def test_own_crit_is_the_upper_quantile_and_ignores_nan() -> None:
    v = np.arange(10_000, dtype=float)
    v[0] = np.nan
    c = ps.own_crit(v, alpha=0.01)
    assert 9_898 < c < 9_901
    assert math.isnan(ps.own_crit(np.array([np.nan])))


def test_pooled_ir_divides_the_mean_shift_by_sqrt_years() -> None:
    rng = np.random.default_rng(1)
    null = rng.standard_normal(4000)
    tp = np.vstack([null, null + 1.0, null + 3.0])  # planted shifts 1 and 3 on 25 years
    ir = ps.pooled_ir(tp, 25.0)
    assert np.allclose(ir, [0.0, 0.2, 0.6])


def test_rates_and_power_at_ir() -> None:
    tp = np.array([[0.0, 1.0, 2.0, 4.0], [3.0, 4.0, 5.0, np.nan]])
    assert ps.pass_rates(tp, 3.209) == [0.25, 0.5]
    assert ps.at_ir([0.1, 0.5, 0.9], [0.0, 0.2, 0.4], 0.3) == 0.7
    assert math.isnan(ps.at_ir([0.1, 0.5], [0.0, 0.2], 0.3))  # not reached


def test_row_figures_own_crit_above_bar_lowers_power() -> None:
    rng = np.random.default_rng(2)
    null = 1.4 * rng.standard_normal(20_000)  # an oversized DK t
    tp = np.vstack([null + s for s in (0.0, 1.0, 2.0, 4.0, 8.0)])
    f = ps.row_figures(tp, 16.0)
    assert f["c_own"] > ps.Z_BAR
    assert f["size_a"] > ps.ALPHA * 5
    assert f["b"]["0.3"] < f["a"]["0.3"]
    agg = ps.aggregate([f["a"]["0.3"], math.nan, 0.6])
    assert agg["reaching"] == 2 and agg["ge50"] == 1


def test_direct_sharpe_equal_weight_per_period_and_single_series() -> None:
    # two periods, period 0 has 3 rows, period 1 has 1 row; one draw
    xt = np.array([[1.0], [-1.0], [2.0], [1.0]])
    y = np.array([0.1, -0.1, 0.0, 0.3])
    w = np.zeros((4, 1))
    p0 = np.array([0, 0, 0, 1])
    betas = np.zeros((1, 1))
    sh = ps.direct_sharpe(xt, y, w, p0, 3, betas, True, 1.0)  # period 2 empty: skipped
    p_0, p_1 = (0.1 + 0.1 + 0.0) / 4.0, 0.3 / 1.0
    want = np.mean([p_0, p_1]) / np.std([p_0, p_1], ddof=1)
    assert abs(sh[0, 0] - want) < 1e-12
    single = ps.direct_sharpe(xt, y, w, np.arange(4), 4, betas, False, 4.0)
    q = xt[:, 0] * y
    assert abs(single[0, 0] - q.mean() / q.std(ddof=1) * 2.0) < 1e-12


def test_direct_ir_and_lower() -> None:
    sh = np.array([[0.1, -0.1], [0.4, 0.2], [0.9, 0.7]])
    assert np.allclose(ps.direct_ir(sh), [0.0, 0.3, 0.8])
    assert ps.lower(0.4, 0.2) == 0.2
    assert ps.lower(0.4, math.nan) == 0.4
    assert math.isnan(ps.lower(math.nan, math.nan))
