"""Offline tests for research/lib/wide46.py (W75 `rule-intensity`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide46 as w  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402
from wide28 import build, dose_series  # type: ignore[import-not-found]  # noqa: E402


def test_parse_facet_keeps_window_and_counts() -> None:
    obj = {
        "1994-12-01": {"count": 26, "name": "Dec 1994"},
        "1995-01-01": {"count": 340, "name": "Jan 1995"},
        "2026-12-01": {"count": 5, "name": "Dec 2026"},
    }
    n = w.parse_facet(obj, w.FIRST_COUNT, w.LAST_COUNT)
    assert n == {mi(1995, 1): 340.0}


def test_dose_is_yoy_growth_of_three_months() -> None:
    n = {m: 100.0 for m in range(mi(1995, 1), mi(1997, 1))}
    for m in (mi(1996, 1), mi(1996, 2), mi(1996, 3)):
        n[m] = 200.0
    d = dose_series(n, 3)
    assert min(d) == mi(1996, 3)
    assert abs(d[mi(1996, 3)] - math.log(2.0)) < 1e-12
    assert abs(d[mi(1996, 4)] - math.log(500.0 / 300.0)) < 1e-12
    assert abs(d[mi(1996, 6)]) < 1e-12


def test_transition_rows_cover_current_and_year_ago_windows() -> None:
    r = w.transition_rows((2016,))
    assert mi(2016, 10) not in r and mi(2016, 11) in r and mi(2017, 3) in r
    assert mi(2017, 4) not in r and mi(2017, 11) in r and mi(2018, 3) in r
    assert len(r) == 10


def test_build_entry_lag_and_drop() -> None:
    mkt = {m: float(m % 5) for m in range(100, 140)}
    daily = {m: [0.1, -0.2] for m in range(100, 140)}
    sp = w.Spec(h=3, lags=3, ctrl=("c12", "c1", "rv"), first=115, last=130)
    rows = build(mkt, daily, sp)
    y, c = rows[120]
    assert y == mkt[122] + mkt[123] + mkt[124]
    assert c["c1"] == mkt[121]
    kept = w.drop_rows(rows, {120})
    assert 120 not in kept and 121 in kept


def test_pass_rule_is_positive_and_kill_only() -> None:
    assert w.pos_rank(2.5, [1.0, 3.0, 0.0]) == 2
    assert w.passes_pos(1.0, 2.1, 2, None)
    assert not w.passes_pos(1.0, 2.1, 3, None)
    assert not w.passes_pos(1.0, 2.1, 1, 3)
    assert not w.passes_pos(-1.0, -2.5, 1, 1)
    assert not w.passes_pos(1.0, 1.9, 1, 1)
