"""Offline tests of wide-61's doses (research/lib/wide61.py): W101 `invest-rate`, W102
`public-capital`."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide61 as w  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402


def test_vintage_labels_and_dating() -> None:
    assert w.vintage_q("rinvbf65Q4") == w.qi(1965, 4)
    assert w.vintage_q("ROUTPUT26Q1") == w.qi(2026, 1)
    assert w.vintage_q("DATE") is None
    assert w.vintage_mid_month(w.qi(1990, 1)) == mi(1990, 2)
    assert w.q_last_month(w.qi(1990, 2)) == mi(1990, 6)
    v = [w.qi(1990, 1), w.qi(1990, 2)]
    # row m enters at the end of m+1; the vintage must be dated by the middle of m+1
    assert w.vintage_for_row(v, mi(1990, 1)) == w.qi(1990, 1)  # Feb 1990 vintage
    assert w.vintage_for_row(v, mi(1989, 12)) is None
    assert w.vintage_for_row(v, mi(1990, 4)) == w.qi(1990, 2)  # May 1990 vintage


def test_parse_vintages() -> None:
    rows = [["DATE", "rinvbf99Q4", "rinvbf00Q1"], ["1999:Q3", 1.0, 2.0], ["1999:Q4", "#N/A", 3.0]]
    v = w.parse_vintages(rows)
    assert v[w.qi(1999, 4)] == {w.qi(1999, 3): 1.0}
    assert v[w.qi(2000, 1)] == {w.qi(1999, 3): 2.0, w.qi(1999, 4): 3.0}


def _vints(first_v: int, last_v: int, bump_at: int) -> tuple[w.Vintages, w.Vintages]:
    inv: w.Vintages = {}
    out: w.Vintages = {}
    for v in range(first_v, last_v + 1):
        inv[v] = {j: (2.0 if j == bump_at else 1.0) for j in range(w.qi(1947, 1), v)}
        out[v] = {j: 10.0 for j in range(w.qi(1947, 1), v)}
    return inv, out


def test_invest_asknown_reads_the_vintage_and_the_prior_ten_years() -> None:
    bump = w.qi(1970, 1)
    inv, out = _vints(w.qi(1965, 4), w.qi(1975, 4), bump)
    d = w.invest_asknown(inv, out, last_dose=mi(1975, 6))
    assert min(d) == mi(1965, 10)  # vintage 1965Q4, dated mid-November
    # vintage 1970Q2 (mid-May) is the first holding 1970Q1: rows from April 1970
    assert d[mi(1970, 3)] == pytest.approx(0.0)
    assert d[mi(1970, 4)] == pytest.approx(math.log(2.0))
    # once 1970Q1 is inside the window, the newest quarter sits below the mean
    assert d[mi(1970, 7)] == pytest.approx(-math.log(2.0) / 40)
    g = w.invest_asknown(inv, out, growth=True, last_dose=mi(1975, 6))
    assert g[mi(1970, 4)] == pytest.approx(math.log(2.0))


def test_public_rate_waits_for_the_quarter_and_the_stock() -> None:
    flow = {w.qi(y, q): float(y) for y in range(1990, 2000) for q in (1, 2, 3, 4)}
    stock = {y: 1.0 for y in range(1989, 2000)}
    s = w.rate_over_stock(flow, stock)
    d = w.quarter_dose(s, stock=True, last_dose=mi(1999, 12))
    # 1995Q1 needs the 1994 stock, used from October 1995; before that 1994Q4 (stock 1993)
    assert d[mi(1995, 9)] == pytest.approx(math.log(1994.0))
    assert d[mi(1995, 10)] == pytest.approx(math.log(1995.0))  # 1995Q3 (ends Sep <= m-1)
    assert d[mi(1996, 1)] == pytest.approx(math.log(1995.0))  # 1995Q4
    nd = w.quarter_dose(s, stock=False, last_dose=mi(1999, 12))
    assert nd[mi(1995, 4)] == pytest.approx(math.log(1995.0))  # 1995Q1 ends March <= m-1


def test_gap_q_needs_the_full_window() -> None:
    r = {j: 0.0 for j in range(100)}
    r[99] = 1.0
    assert w.gap_q(r, 99) == pytest.approx(1.0)
    assert w.gap_q(r, 39) is None
