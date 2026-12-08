"""Offline tests of research/lib/ecindustryrep1.py (R117, replication of W117)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import ecindustryrep1 as er  # type: ignore[import-not-found]  # noqa: E402
import sentimenteu1 as se  # type: ignore[import-not-found]  # noqa: E402


def test_frozen_design_constants() -> None:
    # R114's countries and seed; W117's sign and calendars; no industry month dropped
    assert len(er.CODES) == 18
    assert set(er.CODES) - set(er.PRIMARY) == {"RS", "TR"}
    assert er.SEED == 8114
    assert er.SIGN == -1
    assert tuple(range(25, 104, 2)) == er.SHIFTS
    assert er.FILLED_INDU == {}
    assert {"RO": (se.mi(2020, 4), se.mi(2023, 4))} == er.FILLED_CONS
    assert er.CTRL == ("infl", "ipg", "term", "str")
    assert not set(er.PRIMARY) & set(er.W114_JKP)


def test_parse_jkp_floor_and_percent() -> None:
    lines = [
        "location,date,n_stocks,ret",
        "bgr,2006-01-31,4,0.01",
        "bgr,2006-02-28,5,0.02",
        "bgr,2006-03-31,7,",
        "cyp,2006-02-28,30,-0.015",
    ]
    out = er.parse_jkp(lines, 5)
    assert out["bgr"] == {se.mi(2006, 2): 2.0}
    assert out["cyp"] == {se.mi(2006, 2): -1.5}
    assert se.mi(2006, 1) in er.parse_jkp(lines, 0)["bgr"]


def test_splice_rate_euro_entry() -> None:
    own = {se.mi(2008, 12): 4.0, se.mi(2009, 1): 3.0}
    ea = {se.mi(1998, 12): 9.0, se.mi(2008, 12): 2.5, se.mi(2009, 1): 1.0}
    assert er.splice_rate(own, ea, se.mi(2009, 1)) == {se.mi(2008, 12): 4.0, se.mi(2009, 1): 1.0}
    assert er.splice_rate(own, ea, None) == own


def test_controls4_timing() -> None:
    m = se.mi(2010, 6)
    hicp = {m - 1: 2.0, m: 99.0}
    ip = {m - 2: 110.0, m - 14: 100.0, m: 999.0}
    lt = {m: 5.0}
    st = {m - j: float(j) for j in range(7)}  # st(m) = 0, st(m-j) = j
    c = er.controls4(m, hicp, ip, lt, st)
    assert c is not None
    assert c["infl"] == 2.0
    assert abs(c["ipg"] - 10.0) < 1e-12
    assert c["term"] == 5.0
    assert c["str"] == -3.5  # 0 - mean(1..6)
    assert er.controls4(m, hicp, ip, lt, {m: 1.0}) is None


def test_common_keys_needs_the_longest_shift() -> None:
    rows: list[tuple[str, int, float, float, dict[str, float]]] = [
        ("CY", 300, 0.0, 1.0, {}),
        ("CY", 301, 0.0, 1.0, {}),
        ("PT", 300, 0.0, 1.0, {}),
    ]
    dose = {"CY": {301 - 103: 1.0}, "PT": {300 - 103: 1.0}}
    assert er.common_keys(rows, dose, 103) == {("CY", 301), ("PT", 300)}
