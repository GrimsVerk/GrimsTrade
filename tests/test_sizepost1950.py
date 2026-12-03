"""Offline tests for research/lib/sizepost1950.py (lane size-post1950-1)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import sizepost1950 as sp  # type: ignore[import-not-found]  # noqa: E402
import wide36 as w36  # type: ignore[import-not-found]  # noqa: E402
import wide41 as w41  # type: ignore[import-not-found]  # noqa: E402


def _toy(seed: int = 0) -> tuple[dict[int, float], list[dict[int, float]], dict[int, float]]:
    """Annual outcome 1940-2021, two controls (Y(t+1), Y(t)) plus world growth, dose 1909-2016."""
    rng = np.random.default_rng(seed)
    world = {y: float(rng.normal(0, 0.15)) for y in range(1940, 2022)}
    gbar = {y: float(rng.normal(0.02, 0.03)) for y in range(1900, 2022)}
    dose = {y: float(v) for y, v in zip(range(1909, 2017), rng.normal(size=108), strict=True)}
    return w41.window_mean(world), w41.controls(world, gbar), dose


def _design(seed: int = 0, est: float = 0.03) -> tuple[sp.Design, dict[int, float]]:
    y3, ctrl, dose = _toy(seed)
    d = sp.build_design("O71", 71, (1951, 2016), est, 3, (1951, 2016),
                        ((1951, 1983), (1984, 2016)), y3, ctrl)  # fmt: skip
    return d, dose


def test_vectorised_t_equals_the_gates_fit_for_true_and_earlier_dose_calendars() -> None:
    d, dose = _design()
    x = np.array([dose[y] for y in range(1909, 2017)])[:, None]
    years = list(range(1951, 2017))
    y3, ctrl, _ = _toy()
    assert len(d.true.t) == 66
    for r in [d.true, *d.cal[::7], d.cal[-1]]:
        _, t, n = w36.fit(years, dose, y3, ctrl, h=2, shift=r.k, lags=3)
        assert n == len(r.t)
        assert math.isclose(float(sp.t_stats(r, x, 1909, 3)[0]), t, rel_tol=1e-9)
    for r, (lo, hi) in zip(d.halves, d.half_years, strict=True):
        _, t, n = w36.fit(list(range(lo, hi + 1)), dose, y3, ctrl, h=2, lags=3)
        assert n == len(r.t)
        assert math.isclose(float(sp.t_stats(r, x, 1909, 3)[0]), t, rel_tol=1e-9)


def test_half_pattern_needs_one_half_past_two_and_the_other_negative() -> None:
    th = np.array([[2.5, 2.5, -0.5, 2.5, -2.5, math.nan], [-0.1, 0.3, 3.0, -2.1, 0.4, 3.0]])
    hp, h2 = sp.half_pattern(th, 1)
    assert hp.tolist() == [True, False, True, True, False, False]
    assert h2.tolist() == [True, False, True, True, True, False]
    hm, _ = sp.half_pattern(th, -1)
    assert hm.tolist() == [False, False, False, True, True, False]


def test_ar1_step_adds_the_step_from_1984() -> None:
    rng = np.random.default_rng(1)
    yrs = np.arange(1909, 2017)
    x = sp.ar1_step(rng, yrs, 4000, 0.5, 1.5)
    assert abs(x[yrs >= 1984].mean() - x[yrs < 1984].mean() - 1.5) < 0.05
    assert abs(x[yrs < 1984].std() - 1.0) < 0.05


def test_null_rates_are_percentages_and_a_planted_effect_raises_power() -> None:
    d, _ = _design(2, est=0.08)
    null = sp.run_cell(d, sp.Cell("O71", 0.5, 0.0, 0.0, 60), batch=30)
    for k in ("T_+1", "F_+1", "I_+1", "B_+1", "SQ_+1", "Hp_+1", "H2"):
        assert 0 <= null[k] <= 100
    assert null["B_+1"] <= min(null["F_+1"], null["I_+1"]) <= null["T_+1"]
    power = sp.run_cell(d, sp.Cell("O71", 0.5, 0.0, 2.0, 60), batch=30)
    assert power["T_+1"] > null["T_+1"] + 20


def test_era_dummy_t_is_the_gates_fit_of_a_1984_dummy_dose() -> None:
    d, _ = _design(3)
    y3, ctrl, _ = _toy(3)
    dummy = {y: float(y >= 1984) for y in range(1909, 2017)}
    _, t, _ = w36.fit(list(range(1951, 2017)), dummy, y3, ctrl, h=2, lags=3)
    assert math.isclose(sp.era_dummy_t(d), t, rel_tol=1e-9)
