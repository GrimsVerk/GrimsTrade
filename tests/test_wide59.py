"""Offline tests of wide-59's doses (research/lib/wide59.py): W97 `shelter-share`, W98
`starts-gap`."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide59 as w  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402


def test_shelter_dose_year_known_from_june_of_next_year() -> None:
    share = {y: math.exp(0.01 * (y - 1990)) for y in range(1990, 2020)}
    d = w.shelter_dose(share)
    assert d[mi(2001, 5)] == pytest.approx(0.09)  # May 2001: year 1999 is the latest known
    assert d[mi(2001, 6)] == pytest.approx(0.10)  # June 2001: year 2000 becomes known
    assert min(d) == mi(1991, 6)
    dt = w.shelter_dose(share, detrend=10)
    # year 2010 (0.20) minus the mean of 2000 .. 2009 (0.145)
    assert dt[mi(2011, 6)] == pytest.approx(0.20 - 0.145)


def test_quarterly_dose_three_months_before_entry() -> None:
    q = {date(1990 + i // 4, 1 + 3 * (i % 4), 1): math.exp(0.01 * i) for i in range(60)}
    d = w.quarterly_dose(q)
    assert d[mi(2001, 5)] == pytest.approx(0.44)  # 2001Q1 ends 2001-03 = m - 2
    assert d[mi(2001, 4)] == pytest.approx(0.43)


def test_vintage_labels() -> None:
    assert w.vintage_month("HSTARTS68M2") == mi(1968, 2)
    assert w.vintage_month("HSTARTS26M11") == mi(2026, 11)
    assert w.vintage_month("DATE") is None
    rows = [
        ["DATE", "HSTARTS99M12", "HSTARTS00M1"],
        ["1999:11", 1.0, 2.0],
        ["1999:12", "#N/A", 3.0],
    ]
    v = w.parse_vintages(rows)
    assert v[mi(1999, 12)] == {mi(1999, 11): 1.0}
    assert v[mi(2000, 1)] == {mi(1999, 11): 2.0, mi(1999, 12): 3.0}


def test_gap_uses_three_month_mean_and_prior_window() -> None:
    r = {j: 100.0 for j in range(200)}
    for j in (197, 198, 199):
        r[j] = 200.0
    assert w.gap_at(r, 199) == pytest.approx(math.log(200.0) - math.log(100.0))
    assert w.gap_at(r, 120) is None  # window reaches before month 0
    assert w.change_at(r, 199) == pytest.approx(math.log(2.0))


def test_asknown_reads_only_the_vintage_of_m_plus_1() -> None:
    base = mi(1980, 1)
    vint: dict[int, dict[int, float]] = {}
    for v in range(base + 130, base + 140):
        vint[v] = {j: 100.0 for j in range(base, v)}  # observations to v - 1
    vint[base + 135][base + 134] = 300.0  # only the vintage of row base + 134 holds this
    d = w.asknown(vint, first=base + 129)
    assert min(d) == base + 129
    assert d[base + 134] == pytest.approx(math.log(500.0 / 3) - math.log(100.0))
    assert d[base + 135] == pytest.approx(0.0)
    stale = {base + 140: {j: 100.0 for j in range(base, base + 136)}}  # last obs m - 3
    assert w.asknown(stale, first=base + 139) == {}
