"""Offline tests for lane wide-55 (gates W90 `hoard-cost`, W91 `duration-sink`)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide55 as w  # type: ignore[import-not-found]  # noqa: E402


def test_month_ends() -> None:
    assert w.m_end(w.mi(2024, 2)) == date(2024, 2, 29)
    assert w.m_end(w.mi(2025, 12)) == date(2025, 12, 31)
    assert w.m_label(w.mi(1975, 1)) == "1975-01"


def test_gold_rows_outcome_lies_after_the_decision() -> None:
    g = {m: 100.0 * math.exp(0.01 * (m % 7)) for m in range(w.mi(2000, 1), w.mi(2003, 1))}
    rows = w.gold_rows(g, w.mi(2001, 1), w.mi(2002, 11))
    m = w.mi(2001, 6)
    y, c = rows[m]
    assert math.isclose(y, math.log(g[m + 2] / g[m + 1]))
    assert math.isclose(c["c1"], math.log(g[m] / g[m - 1]))
    assert math.isclose(c["c12"], math.log(g[m] / g[m - 12]))
    assert w.mi(2002, 10) in rows
    assert w.mi(2002, 11) not in rows  # G(m+2) missing


def test_share_dose_uses_only_published_month_ends() -> None:
    mspd = {date(2020, 1, 31): 1000.0, date(2020, 2, 29): 2000.0}
    fed = {date(2020, 3, 4): 100.0, date(2020, 3, 11): 100.0, date(2020, 2, 5): 100.0}
    d = w.share_dose(fed, mspd)
    assert d[date(2020, 3, 4)] == 10.0  # Feb end + 10 days = Mar 10 > Mar 4: January's
    assert d[date(2020, 3, 11)] == 5.0
    assert date(2020, 2, 5) not in d  # Jan 31 + 10 days = Feb 10 > Feb 5


def test_ranks() -> None:
    assert w.neg_rank(-3.0, [-2.0, 0.0, 1.0]) == 1
    assert w.pos_rank(-3.0, [-2.0, 0.0, 1.0]) == 4
    assert w.wed_key(date(2020, 3, 11)) - w.wed_key(date(2020, 3, 4)) == 1
