"""Offline tests for research/lib/sentimenteurep1.py (R114, sentiment-eu-rep-1). Synthetic only."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import sentimenteu1 as s1  # type: ignore[import-not-found]  # noqa: E402
import sentimenteurep1 as r  # type: ignore[import-not-found]  # noqa: E402
from sentimenteu1 import mi  # noqa: E402

HEAD = "location,name,freq,weighting,direction,n_stocks,n_stocks_min,date,ret"


def test_parse_jkp_percent_and_stock_floor() -> None:
    lines = [
        HEAD,
        "prt,market,monthly,vw_cap,na,40,5,2010-01-31,0.012",
        "prt,market,monthly,vw_cap,na,3,5,2010-02-28,0.5",
        "prt,market,monthly,vw_cap,na,40,5,2010-03-31,",
        "svk,market,monthly,vw_cap,na,6,5,2010-01-31,-0.02",
    ]
    out = r.parse_jkp(lines, 5)
    assert out["prt"] == {mi(2010, 1): pytest.approx(1.2)}
    assert out["svk"] == {mi(2010, 1): pytest.approx(-2.0)}
    assert mi(2010, 2) in r.parse_jkp(lines, 0)["prt"]


def test_splice_rate_own_before_entry_ea_after() -> None:
    own = {mi(2008, 11): 4.0, mi(2008, 12): 3.9, mi(2009, 1): 3.8}
    ea = {mi(1998, 12): 9.0, mi(2008, 12): 3.0, mi(2009, 1): 2.5, mi(2009, 2): 2.0}
    s = r.splice_rate(own, ea, mi(2009, 1))
    assert s == {mi(2008, 11): 4.0, mi(2008, 12): 3.9, mi(2009, 1): 2.5, mi(2009, 2): 2.0}
    assert r.splice_rate(own, ea, None) == own
    # EA rate never used before 1999-01 even for a 1999 entrant
    assert mi(1998, 12) not in r.splice_rate({}, ea, mi(1999, 1))


def test_controls4_matches_w114_without_dp() -> None:
    m = mi(2012, 6)
    hicp = {m - 1: 2.5}
    ip = {m - 2: 105.0, m - 14: 100.0}
    lt = {m: 4.0}
    st = {m - j: 1.0 + 0.1 * j for j in range(7)}
    c = r.controls4(m, hicp, ip, lt, st)
    assert c is not None
    rw = {m - j: 1.0 for j in range(12)}
    rx = {m - j: 0.8 for j in range(12)}
    full = s1.controls_at(m, hicp, ip, lt, st, rw, rx)
    assert full is not None
    assert c == {k: full[k] for k in r.CTRL}
    assert r.controls4(m, hicp, ip, {}, st) is None


def test_drop_filled_romania_only() -> None:
    d = {mi(2020, 3): 1.0, mi(2020, 4): 2.0, mi(2023, 4): 3.0, mi(2023, 5): 4.0}
    assert r.drop_filled(d, "RO") == {mi(2020, 3): 1.0, mi(2023, 5): 4.0}
    assert r.drop_filled(d, "PL") == d


def test_country_lists_fixed_by_card() -> None:
    assert len(r.CODES) == 18
    assert set(r.CODES).isdisjoint(s1.CODES)
    assert set(r.PRIMARY) == set(r.CODES) - {"RS", "TR"}
    assert set(r.W114_JKP) == set(s1.PRIMARY)
    assert tuple(range(25, 104, 2)) == r.SHIFTS
    assert r.SIGN == -1 and r.SEED == 8114


def test_pooled_fit_finds_planted_negative_slope() -> None:
    rng = np.random.default_rng(0)
    doses: dict[str, dict[int, float]] = {}
    rets: dict[str, dict[int, float]] = {}
    for c in ("AA", "BB", "CC"):
        d = np.cumsum(rng.normal(size=300)) * 0.3
        doses[c] = {mi(2000, 1) + i: float(v) for i, v in enumerate(d)}
        rets[c] = {mi(2000, 1) + i + 1: float(-0.5 * d[i] + rng.normal()) for i in range(299)}
    rows = s1.make_rows(doses, rets, None, 1, mi(2000, 1), mi(2024, 12), ("AA", "BB", "CC"))
    b, t, n = r.fit(rows, (), 2)
    assert b < 0 and t < -2 and n > 800
