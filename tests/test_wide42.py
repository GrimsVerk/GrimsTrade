"""Offline tests for research/lib/wide42.py (W69 `debt-breadth`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide42 as w  # type: ignore[import-not-found]  # noqa: E402


def _debt(shift: float, years: range = range(1870, 1960)) -> dict[int, float]:
    return {y: 50 + 20 * math.sin(2 * math.pi * y / 17 + shift) for y in years}


def test_flags_are_past_only_and_need_ten_earlier_values() -> None:
    x = _debt(0.4)
    f = w.level_flags(x)
    assert min(f) == 1870 + w.MIN_HIST
    later = dict(x)
    for y in range(1930, 1960):
        later[y] = x[y] + 100.0  # a future change must not move earlier flags
    f2 = w.level_flags(later)
    assert all(f[y] == f2[y] for y in f if y < 1930)
    assert all(f2[y] == 1.0 for y in range(1930, 1960))


def test_flag_is_one_at_or_above_the_two_thirds_quantile() -> None:
    x = {1900 + i: float(i % 10) for i in range(10)}  # 0..9
    x[1910] = float(np.quantile(list(range(10)), 2 / 3))
    x[1911] = 0.0
    f = w.level_flags(x)
    assert f[1910] == 1.0 and f[1911] == 0.0


def test_missing_years_get_no_flag_and_are_not_bridged() -> None:
    x = {y: v for y, v in _debt(0.1).items() if y not in (1921, 1922)}
    f = w.level_flags(x)
    assert 1921 not in f and 1922 not in f and 1923 in f


def test_rolling_window_forgets_the_old_past() -> None:
    x = {1800 + i: 100.0 for i in range(40)}  # an old high plateau
    x.update({1840 + i: float(i) for i in range(40)})  # then a slow rise from a low level
    exp = w.level_flags(x)
    roll = w.level_flags(x, window=w.ROLL)
    assert exp[1879] == 0.0  # still below the old plateau's tercile
    assert roll[1879] == 1.0  # top of the last 30 years


def test_breadth_needs_min_countries() -> None:
    levels = {c: _debt(i * 0.5) for i, c in enumerate(w.COUNTRIES[:9])}
    b, n = w.build_dose(levels, tuple(levels), min_n=9)
    assert min(b) == 1880 and all(v == 9 for v in n.values())
    assert all(0.0 <= v <= 1.0 for v in b.values())
    b2, _ = w.build_dose(levels, tuple(levels), min_n=10)
    assert b2 == {}


def test_market_mean_drops_flagged_years_and_needs_min_markets() -> None:
    p = {f"M{i}": {1900: float(i), 1901: 1.0} for i in range(8)}
    keep = {"M0": frozenset({1900})}
    m = w.market_mean(p, keep, sorted(p), min_n=8)
    assert 1900 not in m and m[1901] == 1.0
    m7 = w.market_mean(p, keep, sorted(p), min_n=7)
    assert math.isclose(m7[1900], np.mean(range(1, 8)))


def test_lead1_and_spread() -> None:
    assert w.lead1({1901: 2.0}) == {1900: 2.0}
    sp = w.spread_panel({"A": {1900: 5.0, 1901: 6.0}}, {"A": {1900: 3.0}})
    assert sp == {"A": {1900: 2.0}}


def test_echo_is_one_for_a_constant_trend() -> None:
    d = {y: float(y) for y in range(1880, 1990)}
    assert math.isclose(w.echo(d, list(range(1880, 1935)), 10), 1.0)


def test_passes_needs_positive_sign_t_and_ranks() -> None:
    assert w.passes(0.1, 2.1, [1, 2])
    assert not w.passes(0.1, 2.1, [1, 3])
    assert not w.passes(-0.1, 2.1, [1])
    assert not w.passes(0.1, 1.9, [1])


def test_forward_placebo_never_overlaps_its_own_outcome_window() -> None:
    for k in w.SHIFTS:
        real = set(range(w.HORIZON, w.HORIZON + w.WINDOW))
        placebo = set(range(k + w.HORIZON, k + w.HORIZON + w.WINDOW))
        assert not real & placebo
