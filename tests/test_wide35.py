"""Offline tests for research/lib/wide35.py (W60 `inflation-memory`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide35 as w  # type: ignore[import-not-found]  # noqa: E402
from wide28 import Spec  # type: ignore[import-not-found]  # noqa: E402


def test_dfa_separates_white_noise_from_a_random_walk() -> None:
    rng = np.random.default_rng(1)
    a_white = np.mean([w.dfa_alpha(rng.standard_normal(120)) for _ in range(30)])
    a_walk = np.mean([w.dfa_alpha(np.cumsum(rng.standard_normal(120))) for _ in range(30)])
    assert 0.3 < a_white < 0.7
    assert 1.2 < a_walk < 1.7


def test_seasonal_adjust_removes_a_fixed_calendar_pattern_using_past_months_only() -> None:
    p = {m: 0.002 + (0.001 if m % 12 == 0 else 0.0) for m in range(300)}
    ps = w.seasonal_adjust(p)
    assert min(ps) == 96
    assert all(abs(v - 0.002 - 0.001 / 12) < 1e-12 for v in ps.values())
    p2 = dict(p)
    p2[299] = 1.0  # a shock at the last month changes only that month
    assert all(abs(w.seasonal_adjust(p2)[m] - ps[m]) < 1e-12 for m in range(96, 299))


def test_ar_persistence_recovers_an_ar1_coefficient() -> None:
    rng = np.random.default_rng(2)
    x = np.zeros(5000)
    for i in range(1, len(x)):
        x[i] = 0.7 * x[i - 1] + rng.standard_normal()
    assert abs(w.ar_persistence(x) - 0.7) < 0.05


def test_rolling_needs_a_full_window() -> None:
    ps = {m: math.sin(m) for m in range(130)}
    out = w.rolling(ps, "dfa")
    assert min(out) == 119 and max(out) == 129


def test_build_windows_match_the_card() -> None:
    ex = {m: float(m) for m in range(0, 60)}
    dy = {m: [0.1, -0.1] for m in range(0, 60)}
    rows = w.build(ex, dy, Spec(h=12, lags=12, first=20, last=20))
    y, c = rows[20]
    assert y == sum(range(22, 34))  # m+2 .. m+13
    assert c["c12"] == sum(range(10, 22))  # m-10 .. m+1
    assert c["c1"] == 21.0
    assert math.isclose(c["rv"], math.log(6 * 0.01))


def test_window_stats_ignore_a_linear_trend() -> None:
    rng = np.random.default_rng(3)
    e = rng.standard_normal(52)
    a1, s1 = w.window_stats(e)
    a2, s2 = w.window_stats(e + 5.0 + 0.3 * np.arange(52))
    assert math.isclose(a1, a2, abs_tol=1e-9) and math.isclose(s1, s2, abs_tol=1e-9)
    alt = np.array([(-1.0) ** i for i in range(52)])
    assert w.window_stats(alt)[0] < -0.9


def test_claims_window_uses_weeks_released_by_the_end_of_m_plus_1() -> None:
    from datetime import date, timedelta

    start = date(2000, 1, 1)  # a Saturday
    weekly = [(start + timedelta(weeks=i), 100.0 + (i % 7)) for i in range(120)]
    ac, sd = w.claims_indicators(weekly, w.mi(2001, 12))
    # week ending 2000-12-23 is released Thursday 2000-12-28: the first full 52-week window
    # (weeks 0..51) is released in 2000-12, so the first row is m = 2000-11
    assert min(ac) == w.mi(2000, 11)
    assert set(ac) == set(sd)
