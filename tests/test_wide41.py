"""Offline tests for research/lib/wide41.py (W68 `credit-boom-breadth`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide41 as w  # type: ignore[import-not-found]  # noqa: E402


def _credit(period: float, shift: float, years: range = range(1870, 1960)) -> dict[int, float]:
    return {y: 0.01 * (y - 1870) + 0.2 * math.sin(2 * math.pi * y / period + shift) for y in years}


def test_hp_trend_keeps_a_straight_line_and_smooths_noise() -> None:
    line = np.arange(30, dtype=float) * 0.5 + 2.0
    assert np.allclose(w.hp_trend(line), line)
    rng = np.random.default_rng(0)
    noisy = line + rng.normal(0, 1, 30)
    tr = w.hp_trend(noisy)
    assert np.std(np.diff(tr, 2)) < 0.1 * np.std(np.diff(noisy, 2))


def test_gap_is_one_sided_and_restarts_after_a_missing_year() -> None:
    lv = _credit(14.0, 0.3)
    g = w.one_sided_gap(lv)
    assert min(g) == 1870 + w.MIN_RUN - 1
    later = dict(lv)
    for y in range(1930, 1960):
        later[y] = lv[y] + 5.0  # a future change must not move earlier gaps
    g2 = w.one_sided_gap(later)
    assert all(abs(g[y] - g2[y]) < 1e-12 for y in g if y < 1930)
    holed = {y: v for y, v in lv.items() if y != 1921}  # no bridging
    g3 = w.one_sided_gap(holed)
    assert 1921 not in g3 and all(y not in g3 for y in range(1922, 1922 + w.MIN_RUN - 1))
    assert 1922 + w.MIN_RUN - 1 in g3


def test_flags_use_only_earlier_gaps_and_mark_the_top_tercile() -> None:
    gap = {1900 + i: float(i % 3) for i in range(15)}  # 0, 1, 2, 0, 1, 2, ...
    f = w.boom_flags(gap)
    assert min(f) == 1900 + w.MIN_HIST
    for y in f:
        q = np.quantile([gap[s] for s in gap if s < y], 2 / 3)
        assert f[y] == (1.0 if gap[y] >= q else 0.0)
        if gap[y] in (0.0, 2.0):
            assert f[y] == gap[y] / 2.0  # the lowest never flags, the highest always does
    g2 = dict(gap)
    g2[1914] = 99.0
    assert all(w.boom_flags(g2)[y] == f[y] for y in f if y < 1914)


def test_breadth_needs_min_countries_and_is_the_share() -> None:
    fl = [{2000: 1.0, 2001: 1.0}, {2000: 0.0, 2001: 1.0}, {2000: 1.0}, {2000: 0.0}]
    b, n = w.breadth(fl, min_n=3)
    assert b == {2000: 0.5} and n == {2000: 4.0}


def test_window_mean_needs_all_years() -> None:
    y = {2000: 0.1, 2001: 0.2, 2002: 0.3, 2004: 1.0, 2005: 1.0, 2006: 1.0}
    m = w.window_mean(y, 3)
    assert set(m) == {2000, 2004} and abs(m[2000] - 0.2) < 1e-12


def test_forward_placebo_is_the_true_fit_on_later_outcomes() -> None:
    rng = np.random.default_rng(1)
    yrs = range(1880, 1990)
    world = {y: float(rng.normal(0, 0.1)) for y in yrs}
    dose = {y: float(rng.uniform()) for y in yrs}
    y3 = w.window_mean(world)
    ctrl = w.controls(world, {y: 0.0 for y in yrs})
    gate = list(range(1889, 1935))
    b0, t0, n0 = w.fit_forward(gate, dose, y3, ctrl, 0)
    assert n0 == len(gate)
    # k = 5: dose(t) against y3(t+7), same as shifting the dose 5 years earlier on years t+5
    b5, t5, _ = w.fit_forward(gate, dose, y3, ctrl, 5)
    shifted = {y + 5: v for y, v in dose.items()}
    b5b, t5b, _ = w.fit_forward([t + 5 for t in gate], shifted, y3, ctrl, 0)
    assert abs(b5 - b5b) < 1e-12 and abs(t5 - t5b) < 1e-12


def test_planted_crash_dose_gives_a_negative_t_and_rank_one() -> None:
    rng = np.random.default_rng(2)
    yrs = range(1870, 2000)
    dose = {y: float(rng.uniform()) for y in yrs}
    world = {y: float(rng.normal(0, 0.02)) for y in yrs}
    for y in yrs:  # lower returns two to four years after high breadth
        world[y] -= 0.3 * np.mean([dose.get(y - j, 0.5) - 0.5 for j in (2, 3, 4)])
    y3 = w.window_mean(world)
    ctrl = w.controls(world, {y: 0.0 for y in yrs})
    gate = list(range(1889, 1935))
    b, t, _ = w.fit_forward(gate, dose, y3, ctrl)
    ts = [w.fit_forward(gate, dose, y3, ctrl, k)[1] for k in w.SHIFTS]
    assert b < 0 and t < -2 and w.neg_rank(t, ts) == 1 and w.passes(b, t, [1, 2])
    assert not w.passes(b, t, [1, 3]) and not w.passes(-b, -t, [1])
