"""Offline tests for lane wide-48 (gate W77 `employment-turnover`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide48 as w  # type: ignore[import-not-found]  # noqa: E402


def _emp(rates: list[float], months: int = 100) -> dict[str, dict[int, float]]:
    return {f"S{i}": {m: 100.0 * (1 + r) ** m for m in range(months)} for i, r in enumerate(rates)}


def test_equal_growth_gives_zero_turnover() -> None:
    emp = _emp([0.01, 0.01, 0.01])
    tv = w.turnover(w.shares(emp, ["S0", "S1", "S2"]))
    assert len(tv) == 100 - w.LAG
    assert max(tv.values()) < 1e-9


def test_turnover_is_half_l1_of_share_change() -> None:
    emp = {"A": {0: 50.0, 12: 75.0}, "B": {0: 50.0, 12: 25.0}}
    tv = w.turnover(w.shares(emp, ["A", "B"]))
    assert tv == {12: 25.0}  # 25% of jobs moved from B to A


def test_parse_bls_skips_annual_and_missing() -> None:
    obj = {
        "Results": {
            "series": [
                {
                    "seriesID": "X",
                    "data": [
                        {"year": "2001", "period": "M02", "value": "10.5"},
                        {"year": "2001", "period": "M13", "value": "9"},
                        {"year": "2001", "period": "M03", "value": "-"},
                    ],
                }
            ]
        }
    }
    assert w.parse_bls([obj]) == {"X": {w.mi(2001, 2): 10.5}}


def test_detrend_uses_only_past_window() -> None:
    x = {m: float(m) for m in range(200)}
    d = w.detrend(x)
    assert min(d) == w.WINDOW
    # x(m) minus mean of m-60..m-1 = 30.5 for a linear ramp
    assert all(math.isclose(v, 30.5) for v in d.values())


def test_shifted_doses_are_clean_for_every_shift() -> None:
    for k in w.SHIFTS:
        for m in (w.ROWS[0], w.ROWS[1]):
            assert w.own_outcome_end(m, k) <= m - 12  # placebo outcome ends before the gate's
            lo, hi = w.payroll_span(m, k)
            assert hi <= m - 25 and lo == m - k - 72


def test_emp_growth_constant_rate() -> None:
    emp = _emp([0.01, 0.01])
    g = w.emp_growth(emp, ["S0", "S1"])
    assert np.allclose(list(g.values()), 12 * math.log(1.01))
