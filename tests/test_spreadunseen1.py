"""Offline tests for research/lib/spreadunseen1.py (gate W79's outcome, NW fit and ranks)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import spreadunseen1 as s  # type: ignore[import-not-found]  # noqa: E402


def test_flat_curve_has_zero_spread_and_zero_excess() -> None:
    c = {m: {10.0: 5.0, 10.0 - s.ONE: 5.0, 1.0: 5.0, s.ONE: 5.0} for m in range(30)}
    assert all(v == 0.0 for v in s.spread(c).values())
    e = s.excess(c, s.ONE)
    assert sorted(e) == list(range(1, 30))
    assert all(abs(v) < 1e-12 for v in e.values())


def test_outcome_windows_and_clean_shifts() -> None:
    e = {t: 0.01 for t in range(40)}
    assert s.outcome(e, 0) == 100.0 * 0.01 * 12  # months 2 .. 13
    assert s.outcome(e, 27) is None  # needs month 40
    assert s.past(e, 11) is not None and s.past(e, 10) is None
    assert all(s.clean_shift(k) for k in s.SHIFTS)
    assert not s.clean_shift(11)


def test_fit_recovers_a_planted_slope_and_ranks() -> None:
    rng = np.random.default_rng(0)
    dose = {m: float(v) for m, v in enumerate(rng.normal(size=300))}
    y = {m: 2.0 * dose[m] + float(rng.normal()) * 0.1 for m in range(300)}
    b, t, n = s.fit(dose, y, list(range(300)), lags=0)
    assert abs(b - 2.0) < 0.05 and t > 50 and n == 300
    assert s.rank_high(3.0, [1.0, 4.0, math.nan]) == 2
    assert s.country_pass(0.1, 2.5, 1, 3, surr_gating=False)
    assert not s.country_pass(0.1, 2.5, 1, 3, surr_gating=True)
