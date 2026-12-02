"""Offline tests for research/lib/irishdose1.py (lane irish-dose-1)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
idl: Any = importlib.import_module("irishdose1")
hc: Any = importlib.import_module("hhcredit1")


def test_four_quarter_sums_need_all_four() -> None:
    s = {hc.qi(2014, q): float(q) for q in range(1, 5)} | {hc.qi(2015, 1): 10.0}
    g4 = idl.four_q(s)
    assert g4 == {hc.qi(2014, 4): 10.0, hc.qi(2015, 1): 19.0}


def test_annual_spread_hits_the_year_at_q4() -> None:
    a4 = idl.annual_to_4q({2014: 100.0, 2015: 140.0})
    assert a4[hc.qi(2015, 4)] == 140.0
    assert a4[hc.qi(2014, 4)] == 100.0
    assert math.isclose(a4[hc.qi(2015, 2)], 120.0)
    assert hc.qi(2014, 1) not in a4  # needs 2013


def test_splice_factor_removes_a_level_jump_and_leaves_history() -> None:
    # GDP flat at 100 a quarter, jumps 30% in 2015; the index grows 2% a year.
    gdp = {hc.qi(y, q): 100.0 * (1.3 if y >= 2015 else 1.0) for y in range(2004, 2018)
           for q in range(1, 5)}  # fmt: skip
    idx = idl.annual_to_4q({y: 400.0 * 1.02 ** (y - 2014) for y in range(2004, 2018)})
    g4 = idl.four_q(gdp)
    f = idl.factor(g4, idl.den_splice(g4, idx))
    assert all(math.isclose(f[t], 1.0) for t in f if t <= idl.SPLICE)
    # after the jump the denominator is 400 * 1.02^(years since 2014), GDP4 is 520
    assert math.isclose(f[hc.qi(2016, 4)], 520.0 / (400.0 * 1.02**2))
    ratio = {t: 50.0 for t in g4}
    adj = idl.adjust(ratio, f)
    assert math.isclose(adj[hc.qi(2014, 4)], 50.0)
    assert adj[hc.qi(2016, 4)] > 50.0
    # trend variant: flat GDP before the splice -> no growth after it
    ft = idl.factor(g4, idl.den_trend(g4))
    assert math.isclose(ft[hc.qi(2017, 4)], 1.3)


def test_adjust_carries_edge_factors() -> None:
    f = {10: 2.0, 11: 3.0}
    assert idl.adjust({9: 1.0, 10: 1.0, 12: 1.0}, f) == {9: 2.0, 10: 2.0, 12: 3.0}
    assert idl.adjust({5: 1.5}, {}) == {5: 1.5}


def test_vintage_matching_and_reading_rule() -> None:
    gv = {"2016-06-30": {1: 1.0}, "2016-09-30": {1: 2.0}}
    assert idl.nearest_vintage(gv, "2016-09-30") == {1: 2.0}
    assert idl.nearest_vintage(gv, "2016-08-01") == {1: 1.0}
    assert idl.nearest_vintage(gv, "2016-01-01") == {1: 1.0}
    assert idl.label(0.54, 0.20) == "artefact"
    assert idl.label(0.54, 0.30) == "partly"
    assert idl.label(0.54, 0.60) == "not an artefact"


def test_parse_na001() -> None:
    text = (
        '﻿"STATISTIC","Statistic Label","TLIST(A1)","Year","C03399V04176","Item","UNIT",'
        '"VALUE"\n'
        '"NA001C01","x","2014","2014","10","10. Modified gross national income at current '
        'market prices","Euro Million","150496"\n'
        '"NA001C01","x","2014","2014","01","1. Gross domestic product","Euro Million","200398"\n'
    )
    assert idl.parse_na001(text) == {2014: 150496.0}
