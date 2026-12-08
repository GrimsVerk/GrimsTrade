"""Offline tests of news-uncertainty-1's dose and gate helpers (research/lib/newsunc1.py, W111)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import newsunc1 as nu  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402


def test_parse_monthly_skips_notes_and_later_months() -> None:
    rows: list[list[object]] = [
        ["Year", "Month", "News_Based_Policy_Uncert_Index"],
        [1900, 1, 80.0],
        [1900.0, "2", "90.5"],
        ["Source: a note row"],
        [2025, 9, 100.0],  # after the last dose month
        [1900, 13, 1.0],  # not a month
    ]
    out = nu.parse_monthly(rows, "News_Based_Policy_Uncert_Index", last=mi(2025, 8))
    assert out == {mi(1900, 1): 80.0, mi(1900, 2): 90.5}


def test_parse_monthly_finds_column_by_name() -> None:
    rows: list[list[object]] = [["Year", "Month", "A", "B"], [2000, 1, 1.0, 2.0]]
    assert nu.parse_monthly(rows, "B") == {mi(2000, 1): 2.0}


def test_monthly_mean_of_daily_rows() -> None:
    rows: list[list[object]] = [
        ["date", "News Sentiment"],
        ["2020-01-01", 1.0],
        ["2020-01-31", 3.0],
        ["2020-02-03", -1.0],
        ["bad", 5.0],
    ]
    out = nu.monthly_mean(rows)
    assert out == {mi(2020, 1): 2.0, mi(2020, 2): -1.0}


def test_trailing_gap_needs_full_window_and_is_scale_free() -> None:
    x = {m: math.exp(0.01 * m) for m in range(100, 200)}
    d = nu.trailing_gap(x, win=60)
    assert min(d) == 160 and max(d) == 199
    # ln x rises 0.01 a month: x(m) minus the mean of the 60 months before = 0.01 * 30.5
    assert d[170] == pytest.approx(0.01 * 30.5)
    # a common re-scaling (EPU's re-normalisation) leaves the dose unchanged
    d2 = nu.trailing_gap({m: 7.3 * v for m, v in x.items()}, win=60)
    assert all(d2[m] == pytest.approx(d[m]) for m in d)


def test_trailing_gap_gap_in_window_and_no_log() -> None:
    x = {m: float(m) for m in range(0, 30) if m != 10}
    d = nu.trailing_gap(x, win=5, log=False)
    assert 12 not in d and 15 not in d and 16 in d
    assert d[16] == pytest.approx(16 - 13.0)


def test_keep_and_ranks_and_verdict() -> None:
    rows: dict[int, tuple[float, dict[str, float]]] = {m: (0.0, {}) for m in range(10)}
    assert sorted(nu.keep(rows, 2, 7, (4, 5))) == [2, 3, 6, 7]
    assert nu.pos_rank(2.0, [1.0, 3.0, math.nan]) == 2
    assert nu.neg_rank(-2.0, [-3.0, 1.0]) == 2
    assert nu.verdict(+1, 0.1, 2.1, 1, 2, True)
    assert not nu.verdict(+1, 0.1, 2.1, 1, 3, True)
    assert nu.verdict(+1, 0.1, 2.1, 2, 30, False)
    assert not nu.verdict(+1, -0.1, -2.1, 1, 1, True)


def test_end_gap_and_acf() -> None:
    d = {m: float(m % 2) for m in range(20)}
    assert nu.acf1_of(d) == pytest.approx(-1.0)
    assert nu.end_gap(d) == pytest.approx(1 / float(np.std(list(d.values()), ddof=1)))


def test_source_check_identical_series() -> None:
    a = {m: 50.0 + m for m in range(12)}
    txt = nu.source_check(a, dict(a), 0, 11)
    assert "12 common months" in txt and "corr(ln main, ln legacy) 1.0000" in txt
    assert "log ratio mean +0.0000" in txt
