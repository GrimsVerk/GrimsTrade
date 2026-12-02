"""Offline tests for research/lib/wide40.py (carry/capital split and outcome rows)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide40 as w  # type: ignore[import-not-found]  # noqa: E402


def test_carry_plus_capital_is_the_excess_return() -> None:
    ex = {"A": {1: 0.5, 2: -0.3, 3: 0.1}}
    ly = {"A": {0: 6.0, 1: 5.0, 2: 4.0}}
    sr = {"A": {0: 3.0, 1: 2.0}}
    car, cap = w.carry_capital(ex, ly, sr)
    assert car["A"] == {1: 0.25, 2: 0.25}  # (6 - 3) / 12, (5 - 2) / 12; month 3 lacks sr(2)
    assert all(abs(car["A"][t] + cap["A"][t] - ex["A"][t]) < 1e-12 for t in car["A"])


def test_outcome_rows_sum_the_window_and_keep_controls() -> None:
    rows = [("A", 10, 99.0, 1.0, 2.0), ("A", 20, 99.0, 3.0, 4.0)]
    s = {"A": {t: float(t) for t in range(13, 25)}}
    out = w.with_outcome(rows, s, 3, 14)
    assert out == [("A", 10, float(sum(range(13, 25))), 1.0, 2.0)]  # row 20 lacks months


def test_spread_level_and_change_use_the_right_months() -> None:
    ly = {"A": {t: 5.0 + t for t in range(30)}}
    sr = {"A": {t: 1.0 for t in range(30)}}
    s = w.spread_at(ly, sr, 2)
    assert s["A"][3] == 5.0 + 5 - 1.0  # row 3 reads month 5
    rows = [("A", 3, 0.0, 0.0, 0.0)]
    assert w.with_level(rows, s) == [("A", 3, 9.0, 0.0, 0.0)]
    assert w.with_change(rows, s, 12) == [("A", 3, 12.0, 0.0, 0.0)]
    assert math.isclose(w.with_change(rows, s, 12)[0][2], s["A"][15] - s["A"][3])
