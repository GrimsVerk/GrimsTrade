"""Offline tests of survey-mfg-1's dose builder (research/lib/surveymfg1.py, gate `survey-mfg`).

Synthetic data only: no cached file, no network."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import surveymfg1 as sm  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402


def test_parse_month_two_digit_years() -> None:
    assert sm.parse_month("May-68") == mi(1968, 5)
    assert sm.parse_month("Dec-99") == mi(1999, 12)
    assert sm.parse_month("Jan-00") == mi(2000, 1)
    assert sm.parse_month("Nov-26") == mi(2026, 11)
    assert sm.parse_month("Foo-26") is None
    assert sm.parse_month("1968-05") is None


def test_parse_survey_by_column_skips_blanks_and_later_months() -> None:
    text = (
        "﻿DATE,gafdfna,gafdfsa\n"
        "May-68,10.5,11\n"
        "Jun-68,,12\n"  # blank cell
        "Jul-68,x,13\n"  # not a number
        "Aug-68,-3,14\n"
        "Oct-25,7,15\n"  # after the last survey month
    )
    out = sm.parse_survey(text, "gafdfna", last=mi(2025, 9))
    assert out == {mi(1968, 5): 10.5, mi(1968, 8): -3.0}
    assert sm.parse_survey(text, "gafdfsa", last=mi(2025, 9))[mi(1968, 6)] == 12.0


def test_same_month_gap_uses_the_same_calendar_month_of_five_past_years() -> None:
    # g = a seasonal pattern by calendar month plus a slow trend
    g = {m: 10.0 * (m % 12) + 0.5 * m for m in range(mi(1968, 5), mi(1990, 1))}
    d = sm.same_month_gap(g, years=5)
    assert min(d) == mi(1973, 5)  # five full years of the same month needed
    m = mi(1980, 3)
    # the seasonal term cancels; the trend leaves 0.5 * mean(12, 24, ..., 60) = 18
    assert d[m] == pytest.approx(18.0)
    assert all(d[k] == pytest.approx(18.0) for k in d)


def test_same_month_gap_missing_year_drops_the_dose() -> None:
    g = {m: 1.0 for m in range(mi(1968, 5), mi(1980, 1))}
    del g[mi(1972, 6)]
    d = sm.same_month_gap(g, years=5)
    for k in range(1, 6):  # every month whose norm holds 1972-06 is undefined
        assert mi(1972 + k, 6) not in d
    assert mi(1978, 6) in d  # 1972-06 is six years back: outside the norm


def test_dose_uses_no_later_month() -> None:
    """Scrambling every month after M leaves D(M) unchanged (no look-ahead)."""
    g = {m: float((7 * m) % 13) for m in range(mi(1968, 5), mi(2000, 1))}
    d = sm.same_month_gap(g)
    cut = mi(1985, 7)
    g2 = {m: (v if m <= cut else -99.0 * v + 5.0) for m, v in g.items()}
    d2 = sm.same_month_gap(g2)
    assert all(d2[m] == d[m] for m in d if m <= cut)
    assert any(d2[m] != d[m] for m in d if m > cut)  # the scramble does bite later
    c1, c2 = sm.change12(g), sm.change12(g2)
    assert all(c2[m] == c1[m] for m in c1 if m <= cut)


def test_change12() -> None:
    g = {mi(2000, 1): 5.0, mi(2001, 1): 8.0, mi(2001, 2): 1.0}
    assert sm.change12(g) == {mi(2001, 1): 3.0}


def test_row_timing_survey_month_is_the_release_month() -> None:
    """Row m enters at the end of m+1 (wide-28's frame) and reads survey m+1, released on its
    third Thursday inside m+1; the outcome is Mkt-RF of m+2, the month after the release."""
    d = {mi(2000, 5): 1.0, mi(2000, 6): 2.0}
    x = sm.to_rows(d)
    assert x == {mi(2000, 4): 1.0, mi(2000, 5): 2.0}
    # shown cell 4: survey M before Mkt-RF of M+2
    assert sm.to_rows(d, lag=0) == d
    assert sm.survey_cut(mi(1973, 5), mi(2003, 2)) == (mi(1973, 4), mi(2003, 1))


def test_frozen_design() -> None:
    assert sm.SERIES == "gafdfna"
    assert sm.SIGN == -1
    assert tuple(range(25, 104, 2)) == sm.SHIFTS and len(sm.SHIFTS) == 40
    assert all(k % 12 for k in sm.SHIFTS)  # no shift is a whole number of years
    assert (mi(1973, 4), mi(2025, 8)) == sm.ROWS
    assert mi(2025, 9) == sm.LAST_SURVEY
