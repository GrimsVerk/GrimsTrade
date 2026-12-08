"""Offline tests of cfo-survey-1's date parsers (research/lib/cfosurvey1_dates.py)."""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import cfosurvey1_dates as cd  # type: ignore[import-not-found]  # noqa: E402


def test_release_date_both_header_styles() -> None:
    a = "------FOR IMMEDIATE RELEASE: Thursday, Dec. 9, 2004\nCONTACT: x"
    b = "------HOLD FOR RELEASE: 4:45 p.m. EDT Wednesday, Aug. 31, 2005\nNote"
    c = "FOR IMMEDIATE RELEASE: Wednesday, June 11, 2014"
    d = "HOLD FOR RELEASE: 4:40 p.m. EST Wednesday, Dec. 5, 2007"
    assert cd.release_date(a) == date(2004, 12, 9)
    assert cd.release_date(b) == date(2005, 8, 31)
    assert cd.release_date(c) == date(2014, 6, 11)
    assert cd.release_date(d) == date(2007, 12, 5)
    assert cd.release_date("no header here, Jan. 15, 2004") is None


def test_close_date_takes_year_from_release_and_wraps() -> None:
    rel = date(2004, 12, 9)
    assert cd.close_date("The December survey was concluded Dec. 5 and", rel) == date(2004, 12, 5)
    # a close in December before a January release belongs to the year before
    assert cd.close_date("which concluded Dec. 28, asked", date(2005, 1, 6)) == date(2004, 12, 28)
    assert cd.close_date("The survey, which concluded Sept. 12, 2014, asked", rel) == date(
        2014, 9, 12
    )
    assert cd.close_date("no close day", rel) is None


def test_yield_quote_date() -> None:
    t = "4. On November 29, 2004 the annual yield on 10-yr treasury bonds was 4.3%."
    assert cd.yield_quote_date(t) == date(2004, 11, 29)
    assert cd.yield_quote_date("On the next page") is None


def test_quarter_and_fallback() -> None:
    assert cd.quarter(date(2005, 5, 30)) == (2005, 2)
    assert cd.fallback_known(2003, 4) == date(2004, 1, 31)
    assert cd.fallback_known(2002, 3) == date(2002, 10, 31)
    assert cd.fallback_known(2002, 1) == date(2002, 4, 30)


def test_page_docs_us_first_and_skips_navigation() -> None:
    page = (
        '<a href="../../05q2/PressRelease.pdf">p</a>'
        '<a href="../../05q2/PressRelease_Asia.pdf">a</a>'
        '<a href="../../05q2/Duke-2-05.htm">q</a>'
        '<a href="../june-2005/index.html">n</a>'
        '<a href="../../wp-content/themes/cfosurvey/x.css">c</a>'
    )
    assert cd.page_docs(page) == [
        "05q2/Duke-2-05.htm",
        "05q2/PressRelease.pdf",
        "05q2/PressRelease_Asia.pdf",
    ]


def test_richmond_releases_and_matching() -> None:
    page = (
        '<a href="/research/x/2020/20201007_data_and_results">a</a>'
        '<a href="/research/x/2020/20200708_data_and_results">b</a>'
        '<a href="/research/x/2020/20201007_data_and_results">dup</a>'
    )
    days = cd.richmond_releases(page)
    assert days == [date(2020, 7, 8), date(2020, 10, 7)]
    assert cd.first_on_or_after(days, date(2020, 9, 18)) == date(2020, 10, 7)
    assert cd.first_on_or_after(days, date(2020, 10, 8)) is None


def test_page_quarter_and_year_fix() -> None:
    assert cd.page_quarter("march-2005") == (2005, 1)
    assert cd.page_quarter("august-2005") == (2005, 3)
    assert cd.page_quarter("november-2005") == (2005, 4)
    assert cd.page_quarter("april-2019") == (2019, 1)
    assert cd.page_quarter("january-2004") is None
    assert cd.fix_year(date(2007, 3, 12), "march-2008") == date(2008, 3, 12)
    assert cd.fix_year(date(2006, 11, 29), "december-2006") == date(2006, 11, 29)
    assert cd.month_after_end(2017, 6) == date(2017, 7, 31)
    assert cd.month_after_end(2019, 12) == date(2020, 1, 31)
    assert cd.month_after_end(2018, 11) == date(2018, 12, 31)
