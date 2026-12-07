"""Offline tests for research/lib/reversal3rd1.py (R64, skip-year country reversal)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import reversal3rd1 as rv  # type: ignore[import-not-found]  # noqa: E402


def test_splice_rescales_earlier_levels_at_a_rebase() -> None:
    days = [date(2000, 1, d) for d in (3, 4, 5, 6)]
    close, notes = rv.splice(days, [1000.0, 1010.0, 101.5, 102.0])
    assert close[2:] == [101.5, 102.0]
    assert math.isclose(close[0], 100.0) and math.isclose(close[1], 101.0)
    assert notes == ["rebase 2000-01-05 x0.1"]


def test_splice_lists_but_keeps_large_jumps() -> None:
    days = [date(2000, 1, d) for d in (3, 4)]
    close, notes = rv.splice(days, [100.0, 140.0])
    assert close == [100.0, 140.0]
    assert notes and notes[0].startswith("jump 2000-01-04")


def test_year_end_needs_a_december_close() -> None:
    days = [date(1997, 7, 1), date(1997, 11, 28), date(1998, 6, 1), date(1998, 12, 30)]
    lv = rv.year_end(days, [1.0, 2.0, 3.0, 4.0])
    assert lv == {1998: 4.0}  # 1997's last close is in November


def test_hyper_years_rule() -> None:
    assert rv.hyper_years({1997: 100.0, 1998: 178.0, 1999: 181.0}) == frozenset({1998})


def test_first_year_with_enough_markets() -> None:
    p = {f"m{i}": {y: 0.0 for y in range(1990 + i, 2000)} for i in range(8)}
    assert rv.first_year(p) == 1995  # m0..m5 present from 1995


def test_rows_skip_dose_and_year_floor() -> None:
    years = np.arange(1997, 2025)
    e = np.zeros((len(years), 8))
    e[:, 7] = np.nan  # one market absent: 7 per year
    rw = rv.build(e, years)
    assert rw.year.min() == 2002  # first year with r(s-5) defined
    assert len(rw.y) == 7 * len(range(2002, 2025))
    e[:, 6] = np.nan
    e[:, 5] = np.nan  # 5 markets: no relative return, no rows
    assert len(rv.build(e, years).y) == 0


def test_skip_dose_ignores_the_most_recent_year() -> None:
    years = np.arange(1997, 2025)
    rng = np.random.default_rng(0)
    e = rng.normal(0, 0.2, (len(years), 8))
    a = rv.build(e, years)
    e2 = e.copy()
    i = int(np.nonzero(years == 2010)[0][0])
    e2[i] = rng.normal(0, 0.2, 8)  # change year 2010
    b = rv.build(e2, years)
    k = a.year == 2011  # dose s-5..s-2 of 2011 = 2006..2009
    assert np.allclose(a.d[k], b.d[b.year == 2011])


def test_planted_signal_shows_up_in_the_fit() -> None:
    years = np.arange(1900, 2025)  # long panel so the planted slope dominates the bias
    mask = np.ones((len(years), 8), dtype=bool)
    e = rv.plant(mask, -0.2, 0.3, np.random.default_rng(3))
    b, t = rv.w.fit(rv.build(e, years))
    assert b < -0.1 and t < -2


def test_gate_flags() -> None:
    years = np.arange(1900, 2025)
    mask = np.ones((len(years), 8), dtype=bool)
    e = rv.plant(mask, -0.2, 0.3, np.random.default_rng(3))
    g = rv.gate(rv.build(e, years), np.zeros(100))
    assert g["g1"] and g["g2"]
