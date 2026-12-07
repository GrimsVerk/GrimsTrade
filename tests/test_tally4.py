"""Offline tests of research/lib/tally4.py (pure pieces of the IR yardstick)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t4: Any = importlib.import_module("tally4")

GRID = (0.0, 0.0025, 0.005, 0.01, 0.02, 0.04)


def test_delta_is_paired_mean_shift() -> None:
    t0 = np.array([0.5, -1.0, 2.0])
    t = np.vstack([t0, t0 - 1.0, t0 - 3.0])
    assert np.allclose(t4.delta(t), [0.0, 1.0, 3.0])


def test_kappa_exact_on_sqrt_line() -> None:
    d = [7.0 * math.sqrt(r / (1 - r)) for r in GRID]
    k, gap = t4.kappa(d, GRID)
    assert abs(k - 7.0) < 1e-12 and gap < 1e-12


def test_ir_map_inverts_grid_points_and_caps() -> None:
    d = [10.0 * math.sqrt(r) for r in GRID]  # delta linear in sqrt(r)
    years = 4.0
    ir = [10.0 * math.sqrt(r) / 2.0 for r in GRID] + [5.0]
    mp = t4.ir_map(d, GRID, years, ir)
    assert np.allclose(mp.r[:-1], GRID)
    assert mp.capped[-1] and not mp.capped[:-2].any()
    assert mp.lo[-1] == len(GRID) - 2 and mp.w[-1] == 1.0
    # halfway in sqrt(r) between 1% and 2%
    mid = t4.ir_map(d, GRID, years, [10.0 * (0.1 + math.sqrt(0.02)) / 2 / 2.0])
    assert mid.lo[0] == 3 and abs(mid.w[0] - 0.5) < 1e-12


def test_ir_map_running_max_when_not_increasing() -> None:
    d = [0.0, 1.0, 0.8, 2.0]
    mp = t4.ir_map(d, (0.0, 0.01, 0.02, 0.04), 1.0, [0.9, 1.5])
    assert mp.lo[0] == 0 and abs(mp.r[0] - 0.09**2) < 1e-12  # below the dip: first segment
    assert mp.lo[1] == 2 and abs(mp.w[1] - 0.5) < 1e-12  # the flat step is skipped


def test_mixed_single_gate_equals_marginal_interpolation() -> None:
    rng = np.random.default_rng(0)
    passes = np.sort(rng.random((len(GRID), 500)) < np.array(GRID)[:, None] * 20, axis=0)
    d = [10.0 * math.sqrt(r) for r in GRID]
    ir = np.linspace(0, 1.2, 50)
    mp = t4.ir_map(d, GRID, 1.0, ir)
    via_draws = t4.mixed(passes, mp).mean(axis=1)
    rates = passes.mean(axis=1)
    direct = np.interp(np.sqrt(mp.r), np.sqrt(GRID), rates)
    assert np.allclose(via_draws, direct)


def test_fail_joint_independent_limit_and_identical_gates() -> None:
    a = np.array([[0.0, 1.0, 1.0, 0.0]])
    assert np.allclose(t4.fail_joint([a, a]).mean(axis=1), [0.5])  # identical: no product
    b = np.array([[1.0, 0.0, 1.0, 0.0]])
    assert np.allclose(t4.fail_joint([a, b]).mean(axis=1), [0.25])


def test_first_below_and_first_at() -> None:
    f = np.array([1.0, 0.2, 0.04, 0.01])
    grid = (0.0, 0.1, 0.2, 0.3)
    assert t4.first_below(f, 0.05, grid) == 0.2
    assert math.isinf(t4.first_below(f, 0.001, grid))
    assert t4.first_at(1 - f, 0.95, grid) == 0.2


def test_calibrate_matches_tally2() -> None:
    t2: Any = importlib.import_module("tally2")
    f5 = np.array([0.9, 0.5, 0.1, 0.0])
    f5i = np.array([0.9, 0.4, 0.2, 0.0])
    base = np.array([0.95, 0.6, 0.3, 0.1])
    p = [1 - base]
    assert np.allclose(t4.calibrate(f5, f5i, base), t2.calibrate(f5, f5i, p))
