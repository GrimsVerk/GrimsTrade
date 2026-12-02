"""Offline tests for research/lib/annualsize1.py (lane annual-size-1)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import annualsize1 as a  # type: ignore[import-not-found]  # noqa: E402
import wide41 as w41  # type: ignore[import-not-found]  # noqa: E402


def _toy(seed: int = 0) -> tuple[dict[int, float], list[dict[int, float]], dict[int, float]]:
    """Annual outcome with a WWI and WWII gap, two controls, and a dose on 1880-1976."""
    rng = np.random.default_rng(seed)
    years = [y for y in range(1878, 1985) if not (1914 <= y <= 1918 or 1940 <= y <= 1946)]
    world = {y: float(rng.normal(0, 0.1)) for y in years}
    gbar = {y: float(rng.normal(0.02, 0.03)) for y in range(1870, 1990)}
    dose = {y: float(v) for y, v in zip(range(1880, 1977), rng.normal(size=97), strict=True)}
    return w41.window_mean(world), w41.controls(world, gbar), dose


def test_vectorised_t_equals_the_gates_fit_forward_for_true_and_shifted_calendars() -> None:
    y3, ctrl, dose = _toy()
    d = a.build_design("O69", 1, (1880, 1934), 0.02, y3, ctrl)
    x = np.array([dose[y] for y in range(1880, 1977)])[:, None]
    years = list(range(1880, 1935))
    for r in [d.true, *d.fwd[::7]]:
        b, t, n = w41.fit_forward(years, dose, y3, ctrl, r.k)
        assert n == len(r.t)
        assert math.isclose(float(a.t_stats(r, x, 1880)[0]), t, rel_tol=1e-9)
    assert len(d.true.t) < 55  # the gaps remove rows


def test_rank_is_strict_on_the_predicted_side_and_skips_nan() -> None:
    t = np.array([2.0])
    pl = np.array([[1.0, 2.0, 3.0, math.nan]])
    assert a.rank(t, pl, 1)[0] == 2
    assert a.rank(t, pl, -1)[0] == 2
    assert a.rank(np.array([-5.0]), pl, -1)[0] == 1


def test_ar1_step_adds_the_step_from_1914_and_has_the_asked_persistence() -> None:
    rng = np.random.default_rng(1)
    yrs = np.arange(1880, 1977)
    x = a.ar1_step(rng, yrs, 4000, 0.9, 1.5)
    assert abs(x[yrs >= 1914].mean() - x[yrs < 1914].mean() - 1.5) < 0.1
    assert abs(float(np.median(a.acf1_rows(x[yrs < 1914]))) - 0.9) < 0.15


def test_null_cell_rates_are_percentages_and_a_planted_effect_raises_power() -> None:
    y3, ctrl, _ = _toy(2)
    d = a.build_design("O69", 1, (1880, 1934), 0.05, y3, ctrl)
    null = a.run_cell(d, a.Cell("O69", "ar", 0.7, 0.0, 0.0, 40))
    assert all(0 <= null[k] <= 100 for k in ("T_+1", "F_+1", "I_+1", "B_+1", "SQ_+1"))
    assert null["B_+1"] <= min(null["F_+1"], null["I_+1"]) <= null["T_+1"]
    again = a.run_cell(d, a.Cell("O69", "ar", 0.7, 0.0, 0.0, 40))
    assert again == null  # fixed seed
    strong = a.run_cell(d, a.Cell("O69", "ar", 0.7, 0.0, 4.0, 40))
    assert strong["T_+1"] > 80 > null["T_+1"]


def test_real_dose_cell_resamples_the_given_values() -> None:
    y3, ctrl, _ = _toy(3)
    d = a.build_design("O68", -1, (1889, 1934), -0.02, y3, ctrl)
    real = np.linspace(0.1, 0.9, 46) ** 2
    o = a.run_cell(d, a.Cell("O68", "real", sims=20), real, batch=10)
    assert o["n"] == 20 and 0 <= o["SQ_-1"] <= 100


def test_alignment_flags_a_rotation_of_the_reference_and_not_noise() -> None:
    rng = np.random.default_rng(4)
    ref = np.cumsum(rng.normal(size=46))
    xs = np.column_stack([ref, np.roll(ref, 1), rng.normal(size=46)])
    r0, near = a.alignment(xs, ref)
    assert math.isclose(float(r0[0]), 1.0) and bool(near[0]) and bool(near[1])
    assert abs(float(r0[2])) < 0.6 and not bool(near[2])
