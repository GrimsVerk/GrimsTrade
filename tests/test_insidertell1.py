"""Offline tests of insider-tell-1's dose (research/lib/insidertell1.py), W107 `insider-tell`:
filings dated by filing date, original Form 4s only, filings (not rows) counted, the three-month
net purchase ratio. Synthetic tables only."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import insidertell1 as w  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402

SUB = ["ACCESSION_NUMBER\tFILING_DATE\tPERIOD_OF_REPORT\tDOCUMENT_TYPE"]
TR = ["ACCESSION_NUMBER\tTRANS_DATE\tTRANS_CODE\tTRANS_SHARES\tTRANS_PRICEPERSHARE"]


def _tables() -> tuple[list[str], list[str]]:
    sub = SUB + [
        "a1\t02-FEB-2010\t28-JAN-2010\t4",  # purchase filed in Feb (traded in Jan)
        "a2\t15-FEB-2010\t12-FEB-2010\t4",  # two sale rows: one filing
        "a3\t20-FEB-2010\t18-FEB-2010\t4/A",  # amendment: excluded
        "a4\t03-MAR-2010\t01-MAR-2010\t5",  # Form 5: excluded
        "a5\t09-MAR-2010\t05-MAR-2010\t4",  # purchase and sale in one filing
        "a6\t01-SEP-2025\t29-AUG-2025\t4",  # after the last dose month: not read
        "bad\tline",  # malformed: skipped
    ]
    tr = TR + [
        "a1\t28-JAN-2010\tP\t100\t10",
        "a2\t12-FEB-2010\tS\t50\t20",
        "a2\t12-FEB-2010\tS\t50\t20",
        "a2\t12-FEB-2010\tM\t500\t1",  # option exercise: ignored
        "a3\t18-FEB-2010\tP\t1000\t10",
        "a4\t01-MAR-2010\tP\t1000\t10",
        "a5\t05-MAR-2010\tP\t10\t\t",  # no price: counted, no value  (extra cell: skipped)
        "a5\t05-MAR-2010\tP\t10\t",
        "a5\t05-MAR-2010\tS\t5\t4",
        "a6\t29-AUG-2025\tP\t1\t1",
    ]
    return sub, tr


def test_month_of() -> None:
    assert w.month_of("15-JAN-2006") == mi(2006, 1)
    assert w.month_of("2006-01-15") is None


def test_quarter_counts_by_filing_month_original_form4_filings() -> None:
    c, n, bad = w.quarter_counts(*_tables())
    assert n == 3  # a1, a2, a5 (a6 filed after 2025-08)
    assert bad == 2  # "bad\tline" and the a5 row with an extra cell
    assert c[mi(2010, 2)] == [1.0, 1.0, 1000.0, 2000.0]  # a1 in Feb, not Jan
    assert c[mi(2010, 3)] == [1.0, 1.0, 0.0, 20.0]
    assert mi(2010, 1) not in c and mi(2025, 9) not in c


def test_npr_three_months_and_value() -> None:
    c = {mi(2010, 1): [3.0, 1.0, 1.0, 1.0], mi(2010, 2): [0.0, 2.0, 0.0, 4.0],
         mi(2010, 3): [1.0, 1.0, 6.0, 0.0], mi(2010, 5): [1.0, 0.0, 1.0, 0.0]}  # fmt: skip
    d = w.npr(c)
    assert d == {mi(2010, 3): pytest.approx((4 - 4) / 8)}  # April missing: no May value
    v = w.npr(c, value=True)
    assert v[mi(2010, 3)] == pytest.approx((7 - 5) / 12)
    assert w.npr(c, window=1)[mi(2010, 2)] == pytest.approx(-1.0)


def test_trailing_window() -> None:
    d1 = {m: 0.1 for m in range(100, 130)}
    d3 = {129: 0.5, 110: 0.5}
    out = w.trailing(d3, d1)
    assert out == {129: pytest.approx(0.4)}  # 110 lacks months 84 .. 99


def test_merge_sums_split_months() -> None:
    a = {1: [1.0, 0.0, 2.0, 0.0]}
    b = {1: [0.0, 1.0, 0.0, 3.0], 2: [1.0, 1.0, 1.0, 1.0]}
    assert w.merge([a, b]) == {1: [1.0, 1.0, 2.0, 3.0], 2: [1.0, 1.0, 1.0, 1.0]}
