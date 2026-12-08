"""Offline tests of r99-1's parsers and outcome (research/lib/r99.py): R99, W99 on Canada."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import r99  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402

VALET = (
    '﻿"TERMS AND CONDITIONS"\n"https://example/terms/"\n\n"SERIES"\n'
    '"id","label","description"\n"A","a","x"\n\n"OBSERVATIONS"\n'
    '"date","A","B"\n"1959-01-01","10",""\n"1959-02-01","12","4"\n'
)

FRENCH = """
     Value-Weight Dollar Returns      All 4 Data Items Not Reqd
          Mkt   High
197701  -9.00  1.00
197702  -9.00  1.00

     Value-Weight Local  Returns      All 4 Data Items Not Reqd
          Mkt   High
197701   1.50  1.00
197702 -99.99  1.00
197703   2.00  1.00

     Value-Weight Dollar Returns      All 4 Data Items Required
197701  -7.00  1.00
"""


def test_parse_valet_reads_ids_months_and_blanks() -> None:
    out = r99.parse_valet(VALET)
    assert out["A"] == {mi(1959, 1): 10.0, mi(1959, 2): 12.0}
    assert out["B"] == {mi(1959, 2): 4.0}


def test_parse_local_mkt_takes_the_local_block_only_and_drops_missing() -> None:
    out = r99.parse_local_mkt(FRENCH)
    assert out == {mi(1977, 1): 1.5, mi(1977, 3): 2.0}


def test_bill_splice_and_excess_use_the_month_before() -> None:
    pubb = {mi(2017, 3): 0.6, mi(2017, 4): 1.2}
    boc = {mi(2017, 4): 9.9, mi(2017, 5): 2.4}
    bill = r99.bill_rate(pubb, boc)
    assert bill == {mi(2017, 3): 0.6, mi(2017, 4): 1.2, mi(2017, 5): 2.4}
    e = r99.excess({mi(2017, 4): 1.0, mi(2017, 5): 1.0, mi(2017, 3): 5.0}, bill)
    assert e[mi(2017, 4)] == pytest.approx(1.0 - 0.05)
    assert e[mi(2017, 5)] == pytest.approx(1.0 - 0.1)
    assert mi(2017, 3) not in e  # no bill for 2017-02


def test_shares_and_rv_proxy() -> None:
    assert r99.gov_share({"V37324": 2.0, "V36885": 8.0}) == pytest.approx(0.25)
    assert r99.gov_share({"V37324": 2.0}) is None
    v = {"V37324": 2.0, "V53006710": 3.0, "V36905": 1.0, "V53006714": 4.0}
    assert r99.gov_credit_share(v) == pytest.approx(0.25)
    d = r99.as_daily({1: 2.0, 2: -1.0})
    assert d == {1: [2.0], 2: [-1.0]}
    assert math.log(sum(x * x for k in (1, 2) for x in d[k])) == pytest.approx(math.log(5.0))
