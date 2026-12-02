"""Offline tests for research/lib/wide38.py (W65 `fincycle-sync`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide38 as w  # type: ignore[import-not-found]  # noqa: E402


def _credit(period: float, shift: float, years: range = range(1870, 2021)) -> dict[int, float]:
    """ln credit/GDP: secular deepening plus a medium-term cycle."""
    return {y: 0.01 * (y - 1870) + 0.2 * math.sin(2 * math.pi * y / period + shift) for y in years}


def test_bridge_fills_short_gaps_only() -> None:
    s = {2000: 1.0, 2004: 5.0, 2020: 0.0}
    b = w.bridge(s, max_gap=6)
    assert [b[y] for y in range(2000, 2005)] == [1.0, 2.0, 3.0, 4.0, 5.0]
    assert 2010 not in b  # a 15-year gap stays open


def test_in_phase_cycles_give_r_one_spread_give_low_r_and_dose_starts_after_burn_in() -> None:
    same = {c: _credit(14.0, 0.0) for c in "ABCDE"}
    r, re, cbar = w.build_dose(same, list(same))
    assert min(r) == 1870 + w.CHANGE + w.TREND + w.SCALE
    assert all(abs(v - 1.0) < 1e-9 for v in r.values())
    assert set(re) == set(r) and set(cbar) == set(r)
    spread = {str(k): _credit(14.0, 2 * math.pi * k / 6) for k in range(6)}
    r2, _, _ = w.build_dose(spread, list(spread))
    assert np.mean(list(r2.values())) < 0.2


def test_dose_is_causal_a_future_change_does_not_move_past_values() -> None:
    lv = {c: _credit(12.0, 0.4 * i) for i, c in enumerate("ABCD")}
    r, _, _ = w.build_dose(lv, list(lv))
    lv2 = {c: dict(s) for c, s in lv.items()}
    for y in range(1990, 2021):
        lv2["A"][y] += 0.05 * (y - 1989)
    r2, _, _ = w.build_dose(lv2, list(lv2))
    assert all(r[y] == r2[y] for y in r if y < 1990)
    assert any(r[y] != r2[y] for y in r if y >= 1990)


def test_crisis_ahead_counts_countries_with_a_start_in_the_window() -> None:
    crisis = {"A": {2001: 1.0}, "B": {2004: 1.0}, "C": {2003: 0.0}}
    out = w.crisis_ahead(crisis, ["A", "B", "C"], [2000, 2001])
    assert out == {2000: 1.0, 2001: 1.0}


def test_controls_index_last_year_outcome_and_dividend_yield_by_dose_year() -> None:
    world = {2002: 0.1, 2003: 0.2}
    dp = {2003: 0.04}
    c1, g, cb, dpt = w.controls(world, {2001: 0.02}, {2001: 0.3}, dp)
    assert c1[2001] == 0.1 and c1[2002] == 0.2  # Y(t+1)
    assert g == {2001: 0.02} and cb == {2001: 0.3}
    assert dpt[2002] == 0.04  # dp(t+1)
