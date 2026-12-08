"""Offline tests of maturity-wall-1's dating and dose (research/lib/maturitywall1.py)."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import maturitywall1 as mw  # type: ignore[import-not-found]  # noqa: E402
import maturitywall1_fetch as mwf  # type: ignore[import-not-found]  # noqa: E402

PAGE = (
    '<a href="/releases/z1/19960912/z1.pdf">x</a>'
    '<a href="/releases/z1/19961211/z1.pdf">x</a>'
    '<a href="/releases/z1/20040115/accessible/default.htm">x</a>'
    '<a href="/releases/z1/20040304/z1.pdf">x</a>'
    '<a href="/releases/z1/20160916/z1_csv_files.zip">x</a>'
    '<a href="/releases/z1/20160916/z1.pdf">x</a>'
    '<a href="/releases/z1/default.htm">x</a>'
)


def test_release_days_and_zip_days() -> None:
    days = mw.release_days(PAGE)
    assert days == [date(1996, 9, 12), date(1996, 12, 11), date(2004, 1, 15),
                    date(2004, 3, 4), date(2016, 9, 16)]  # fmt: skip
    assert mwf.zip_days(PAGE) == ["20160916"]


def test_first_release_skips_releases_too_soon_after_the_quarter() -> None:
    days = mw.release_days(PAGE)
    # Q3 2003 (no December release): the January release; Q4 2003: March, not January
    assert mw.first_release(date(2003, 9, 30), days) == date(2004, 1, 15)
    assert mw.first_release(date(2003, 12, 31), days) == date(2004, 3, 4)


def test_known_days_lists_only_quarters_near_or_after_the_list() -> None:
    days = mw.release_days(PAGE)
    qs = [date(1996, 3, 31), date(1996, 6, 30), date(1996, 9, 30)]
    known, lmax, n = mw.known_days(qs, days)
    assert known[date(1996, 6, 30)] == date(1996, 9, 12)
    assert known[date(1996, 9, 30)] == date(1996, 12, 11)
    assert n == 2
    assert lmax == (date(1996, 9, 12) - date(1996, 6, 30)).days
    # the quarter before the list gets the L_max rule, not the September release
    assert known[date(1996, 3, 31)] == date(1996, 3, 31) + (date(1996, 9, 12) - date(1996, 6, 30))
    only, _, n0 = mw.known_days(qs, days, lmax_only=True)
    assert n0 == 0 and only[date(1996, 9, 30)] == date(1996, 9, 30) + (
        date(1996, 9, 12) - date(1996, 6, 30)
    )


def _quarters(first: int, n: int) -> list[date]:
    out = []
    y, q = first, 1
    for _ in range(n):
        out.append(mw.q_end(y, q))
        y, q = (y + 1, 1) if q == 4 else (y, q + 1)
    return out


def test_continuous_drops_year_end_only_years() -> None:
    s = {date(1950, 12, 31): 1.0, date(1951, 12, 31): 2.0, date(1952, 3, 31): 3.0,
         date(1952, 6, 30): 4.0}  # fmt: skip
    assert sorted(mw.continuous(s)) == [date(1951, 12, 31), date(1952, 3, 31), date(1952, 6, 30)]


def test_demeaned_uses_the_twenty_quarters_before() -> None:
    qs = _quarters(1960, 25)
    s = {q: float(i) for i, q in enumerate(qs)}
    d = mw.demeaned(s)
    assert min(d) == qs[20]
    assert d[qs[20]] == pytest.approx(20 - 9.5)  # mean of 0..19
    assert len(d) == 5


def test_step_dose_uses_only_quarters_known_by_the_end_of_the_next_month() -> None:
    q1, q2 = date(2000, 3, 31), date(2000, 6, 30)
    d = {q1: 1.0, q2: 2.0}
    known = {q1: date(2000, 6, 8), q2: date(2000, 9, 14)}
    x = mw.step_dose(d, known, mw.mi(2000, 4), mw.mi(2000, 9))
    # row m enters at the end of m+1: April's row (end of May) has nothing yet
    assert mw.mi(2000, 4) not in x
    assert x[mw.mi(2000, 5)] == 1.0  # end of June: Q1 known
    assert x[mw.mi(2000, 7)] == 1.0  # end of August: Q2 not yet
    assert x[mw.mi(2000, 8)] == 2.0  # end of September


def test_parse_l103_series_or_parts() -> None:
    one = "date,FL1.Q,FL104140006.Q\n2016:Q1,5,30.5\n2016:Q2,5,31.0\n1945:Q4,ND,ND\n"
    assert mw.parse_l103(one) == {date(2016, 3, 31): 30.5, date(2016, 6, 30): 31.0}
    two = "date,FL104104005.Q,FL104140005.Q\n2016:Q1,200,50\n"
    assert mw.parse_l103(two) == {date(2016, 3, 31): 25.0}


def test_release_dose_and_rt_dose() -> None:
    qs = _quarters(1990, 21)
    s = {q: float(i) for i, q in enumerate(qs)}
    q, sv, dv = mw.release_dose(s)
    assert q == qs[-1] and sv == 20.0 and dv == pytest.approx(10.5)
    x = mw.rt_dose({date(2016, 9, 16): 1.0, date(2016, 12, 8): 2.0}, mw.mi(2016, 7),
                   mw.mi(2016, 12))  # fmt: skip
    assert mw.mi(2016, 7) not in x  # end of August: no release yet
    assert x[mw.mi(2016, 8)] == 1.0 and x[mw.mi(2016, 10)] == 1.0
    assert x[mw.mi(2016, 11)] == 2.0


def test_add_controls_timing() -> None:
    m = mw.mi(2000, 6)
    rows = {m: (1.0, {"c12": 0.0})}
    ten, bill = {m + 1: 6.0}, {m + 1: 5.5}
    ip = {m: 110.0, m - 12: 100.0}
    out = mw.add_controls(rows, ten, bill, ip)
    assert out[m][1]["ts"] == pytest.approx(0.5)
    assert out[m][1]["ip"] == pytest.approx(100 * 0.0953101798)
    assert mw.add_controls(rows, {m: 6.0}, bill, ip) == {}
