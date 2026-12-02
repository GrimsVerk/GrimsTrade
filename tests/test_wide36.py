"""Offline tests for research/lib/wide36.py (W62 `cycle-sync`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide36 as w  # type: ignore[import-not-found]  # noqa: E402


def _levels(g: dict[int, float]) -> dict[int, float]:
    out, lv = {1870: 100.0}, 100.0
    for y in sorted(g):
        lv *= math.exp(g[y])
        out[y] = lv
    return out


def _sine_gdp(period: float, shift: float, years: range = range(1871, 2021)) -> dict[int, float]:
    return _levels({y: 0.02 + 0.03 * math.sin(2 * math.pi * y / period + shift) for y in years})


def test_in_phase_cycles_give_r_one_and_spread_phases_give_r_near_zero() -> None:
    same = [w.phase(w.cycle(w.growth(_sine_gdp(7.0, 0.0)))) for _ in range(5)]
    r = w.order_parameter(same)
    assert min(r) == 1901
    assert all(abs(v - 1.0) < 1e-9 for v in r.values())
    spread = [w.phase(w.cycle(w.growth(_sine_gdp(7.0, 2 * math.pi * k / 6)))) for k in range(6)]
    r2 = w.order_parameter(spread)
    assert np.mean(list(r2.values())) < 0.2


def test_phase_is_causal_a_future_change_does_not_move_past_phases() -> None:
    gdp = _sine_gdp(6.0, 0.3)
    th = w.phase(w.cycle(w.growth(gdp)))
    gdp2 = dict(gdp)
    for y in range(1990, 2021):
        gdp2[y] *= 1.5 ** (y - 1989)
    th2 = w.phase(w.cycle(w.growth(gdp2)))
    assert all(th[y] == th2[y] for y in th if y < 1990)
    assert any(th[y] != th2[y] for y in th if y >= 1990)


def test_world_mean_drops_flagged_years_and_needs_enough_markets() -> None:
    num = {f"M{i}": {2000: 0.10, 2001: 0.05} for i in range(9)}
    bill = {f"M{i}": {2000: 0.0, 2001: 0.0} for i in range(9)}
    keep = {"M0": frozenset({2000}), "M1": frozenset({2001}), "M2": frozenset({2001})}
    y = w.world_mean(num, bill, keep, min_n=8)
    assert abs(y[2000] - math.log1p(0.10)) < 1e-12
    assert 2001 not in y  # only 7 markets left


def test_fit_pairs_dose_of_t_with_outcome_of_t_plus_two_and_shift_moves_the_dose_back() -> None:
    rng = np.random.default_rng(3)
    years = list(range(1900, 2000))
    dose = {y: float(rng.standard_normal()) for y in range(1850, 2000)}
    out = {y + 2: 0.5 * dose[y] + 0.01 * float(rng.standard_normal()) for y in dose}
    b, t, n = w.fit(years, dose, out, [])
    assert abs(b - 0.5) < 0.01 and t > 20 and n == 100
    b5, t5, _ = w.fit(years, dose, out, [], shift=5)
    assert abs(t5) < 3
    assert w.pos_rank(t, [t5, 1.0]) == 1
    assert w.passes(b, t, 1, None) and not w.passes(b, t, 3, None)


def test_analytic_phase_recovers_a_sine_inside_the_band() -> None:
    n = 150
    yrs = np.arange(n)
    g2 = np.cos(2 * np.pi * yrs * 25 / n)  # period 6 years: inside the band
    ph = w.analytic_phase(g2)
    expect = np.angle(np.exp(1j * 2 * np.pi * yrs * 25 / n))
    assert np.allclose(np.exp(1j * ph), np.exp(1j * expect), atol=1e-9)
