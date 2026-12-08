"""The news-pessimism-day-1 functions compute what research/cards/news-pessimism-day-1.md says."""

from __future__ import annotations

import importlib
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _ev() -> Any:
    sys.path.insert(0, str(LIB))
    try:
        return importlib.import_module("newspess1_events")
    finally:
        sys.path.remove(str(LIB))


def test_negative_words_strip_sense_and_skip_blank() -> None:
    ev = _ev()
    rows = [
        {"Entry": "ABANDON", "Negativ": "Negativ"},
        {"Entry": "FALL#1", "Negativ": "Negativ"},
        {"Entry": "FALL#2", "Negativ": "Negativ"},
        {"Entry": "GAIN", "Negativ": ""},
    ]
    assert ev.negative_words(rows) == frozenset({"abandon", "fall"})


def test_scan_day_prefers_edition_then_file_name() -> None:
    ev = _ev()
    assert ev.scan_day({"edition": {"date": "1930-05-16"}}, "x/1931-01-01_a.json") == date(
        1930, 5, 16
    )
    assert ev.scan_day({}, "dir/1931-01-02_b.json") == date(1931, 1, 2)
    assert ev.scan_day({"edition": {"date": "1930-13-40"}}, "dir/nodate.json") is None


def test_count_scan_financial_filter_and_negatives() -> None:
    ev = _ev()
    neg = frozenset({"fall", "loss"})
    obj = {
        "full articles": [
            {"headline": "Wall\nStreet", "article": "Stocks fall on loss, fall again"},
            {"headline": "", "article": "A loss at the fair"},
            {"headline": "x", "article": "   "},
        ]
    }
    # article 1: tokens wall street stocks fall on loss fall again = 8, negatives 3
    # article 2: tokens a loss at the fair = 5, negatives 1, not financial
    assert ev.count_scan(obj, neg) == [1, 8, 3, 2, 13, 4]


def test_fin_regex_needs_the_phrase() -> None:
    ev = _ev()
    assert ev.FIN_RE.search("the stock  market rose")
    assert ev.FIN_RE.search("dow-jones average")
    assert not ev.FIN_RE.search("the market for livestock")


def test_to_sessions_folds_weekend_into_next_session() -> None:
    ev = _ev()
    fri, mon = date(1930, 5, 16), date(1930, 5, 19)
    sessions = [fri, mon]
    days = {fri: [1, 1], date(1930, 5, 17): [2, 0], date(1930, 5, 18): [3, 0], mon: [4, 0]}
    assert ev.to_sessions(days, sessions) == {fri: [1, 1], mon: [9, 0]}


def test_raw_share_floors() -> None:
    ev = _ev()
    s1, s2 = date(1930, 1, 2), date(1930, 1, 3)
    pooled = {s1: [20, 2000, 100, 50, 10000, 300], s2: [19, 5000, 100, 50, 10000, 300]}
    assert ev.raw_share(pooled) == {s1: 0.05}
    assert ev.raw_share(pooled, fin=False) == {s1: 0.03, s2: 0.03}


def test_standardise_uses_only_past_sessions() -> None:
    ev = _ev()
    sessions = [date(1927, 1, 1) + timedelta(days=i) for i in range(ev.WINDOW + 2)]
    x = {s: float(i % 2) for i, s in enumerate(sessions)}
    z = ev.standardise(x, sessions)
    assert set(z) == set(sessions[ev.WINDOW :])
    # changing a future value leaves earlier z unchanged
    x2 = dict(x)
    x2[sessions[-1]] = 99.0
    z2 = ev.standardise(x2, sessions)
    assert z2[sessions[ev.WINDOW]] == z[sessions[ev.WINDOW]]
    m, sd = 0.5, math.sqrt(0.25 * ev.WINDOW / (ev.WINDOW - 1))
    assert math.isclose(z[sessions[ev.WINDOW]], (x[sessions[ev.WINDOW]] - m) / sd)


def test_standardise_needs_enough_valid_sessions() -> None:
    ev = _ev()
    sessions = [date(1927, 1, 1) + timedelta(days=i) for i in range(ev.WINDOW + 1)]
    x = {s: float(i % 3) for i, s in enumerate(sessions) if i >= ev.WINDOW - ev.MIN_VALID + 1}
    assert ev.standardise(x, sessions) == {}


def test_recession_months_and_shift_grid() -> None:
    ev = _ev()
    assert ev.in_recession(date(1929, 8, 1)) and ev.in_recession(date(1933, 3, 31))
    assert not ev.in_recession(date(1933, 4, 1))
    assert len(ev.SHIFTS) == 40 and ev.SHIFTS[0] == 25 and ev.SHIFTS[-1] == 103
