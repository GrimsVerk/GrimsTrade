"""Offline tests of wide-62's doses (research/lib/wide62.py): W103 `profit-disagreement`, W104
`anxious-index`."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide62 as w  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402


def _surveys(first: int = 1985, years: int = 20) -> dict[tuple[int, int], float]:
    return {(y, q): float(10 * y + q) for y in range(first, first + years) for q in (1, 2, 3, 4)}


def test_entry_month_one_month_after_the_quarter_and_1990q2() -> None:
    assert w.entry_month((2001, 1)) == mi(2001, 4)
    assert w.entry_month((2001, 4)) == mi(2002, 1)
    assert w.entry_month((1990, 2)) == mi(1990, 8)  # released 1990-08-31
    assert w.entry_month((1990, 3)) == mi(1990, 10)


def test_step_dose_uses_only_entered_surveys() -> None:
    d = w.step_dose(_surveys(), last=mi(2004, 12))
    # row m enters at the end of m+1: 2001Q1 (entry 2001-04) first serves row 2001-03
    assert d[mi(2001, 2)] == 10 * 2000 + 4
    assert d[mi(2001, 3)] == 10 * 2001 + 1
    assert d[mi(2001, 5)] == 10 * 2001 + 1
    assert d[mi(2001, 6)] == 10 * 2001 + 2
    assert min(d) == w.entry_month((1985, 1)) - 1
    for m, v in d.items():  # never a survey whose entry is after the row's entry
        y, q = divmod(int(v), 10)
        assert w.entry_month((y, q)) <= m + 1


def test_step_dose_1990q2_delay() -> None:
    d = w.step_dose(_surveys(1988, 4), last=mi(1990, 12))
    assert d[mi(1990, 6)] == 10 * 1990 + 1  # 1990Q2 not yet known at the end of July
    assert d[mi(1990, 7)] == 10 * 1990 + 2
    assert d[mi(1990, 9)] == 10 * 1990 + 3


def test_detrend_minus_previous_n() -> None:
    s = {(2000 + i // 4, 1 + i % 4): float(i) for i in range(50)}
    dt = w.detrend(s, 40)
    assert min(dt) == (2010, 1)
    assert dt[(2010, 1)] == pytest.approx(40 - 19.5)


def test_parsers() -> None:
    disp = [["title"], [" "], ["Survey_Date(T)", "X_D2(T)", "X_D2(T+1)"],
            ["1968Q4", 1.0, 2.0], ["1969Q1", 3.0, "#N/A"]]  # fmt: skip
    p = w.parse_dispersion(disp)
    assert p["X_D2(T+1)"] == {(1968, 4): 2.0}
    assert p["X_D2(T)"][(1969, 1)] == 3.0
    prob = [["YEAR", "QUARTER", "RECESS1", "RECESS2"], [1968.0, 4.0, 10.0, 20.0]]
    assert w.parse_prob(prob)["RECESS2"] == {(1968, 4): 20.0}
    assert w.logit_pct(50.0) == pytest.approx(0.0)
