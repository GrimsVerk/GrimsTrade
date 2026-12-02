"""hh-credit-1 (W53 `hh-credit`): parsing, dating, dose, rows, statistic and nulls, offline."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import hhcredit1 as h  # type: ignore[import-not-found]  # noqa: E402
from wide25 import mi  # type: ignore[import-not-found]  # noqa: E402


def test_quarter_helpers() -> None:
    d = h.qi(2016, 2)
    assert h.qs(d) == "2016Q2"
    assert h.qend_date(d) == "2016-06-30"
    assert h.qend_date(h.qi(2024, 1)) == "2024-03-31"
    assert h.qend_month(d) == mi(2016, 6)


def test_parse_fred_quarters_and_missing() -> None:
    text = "observation_date,QUSHAM770A\n2000-01-01,70.5\n2000-04-01,.\n2000-10-01,71\n"
    assert h.parse_fred(text) == {h.qi(2000, 1): 70.5, h.qi(2000, 4): 71.0}


def test_parse_vintages_one_column_per_date() -> None:
    text = (
        "observation_date,QXXHAM770A_20160606,QXXHAM770A_20160930\n"
        "2015-10-01,50,50.5\n2016-01-01,.,51\n"
    )
    v = h.parse_vintages(text)
    assert v["2016-06-06"] == {h.qi(2015, 4): 50.0}
    assert v["2016-09-30"] == {h.qi(2015, 4): 50.5, h.qi(2016, 1): 51.0}


def test_parse_factors_reads_mkt_and_rf_in_decimals() -> None:
    text = "junk\n,Mkt-RF,SMB,HML,RF\n202001,  1.00, 0, 0, 0.10\n202511, 2, 0, 0, 0.3\n Annual\n"
    mkt, rf = h.parse_factors(text)
    assert mkt == {mi(2020, 1): 0.01} and math.isclose(rf[mi(2020, 1)], 0.001)


def test_dose_uses_lagged_first_vintage_then_as_known_vintages() -> None:
    first = {q: float(q) for q in range(h.qi(2000, 1), h.qi(2016, 1))}  # ends 2015Q4
    late = {q: 2.0 * q for q in range(h.qi(2000, 1), h.qi(2016, 1))}  # as known 2016-06-30
    vint = {h.FIRST_VINTAGE: first, "2016-06-30": late}
    x = h.dose_asknown(vint, first, h.qi(2015, 1), h.FIRST_D)
    # 2015Q1 uses L = 2014Q2 in the first vintage: change over 12 quarters = 12
    assert x[h.qi(2015, 1)] == 12.0
    # 2016Q1 needs L = 2015Q2 <= 2015Q4: still the first vintage
    assert x[h.qi(2016, 1)] == 12.0
    # 2016Q2 uses its own vintage at its last quarter (2015Q4): 2 * 12
    assert x[h.FIRST_D] == 24.0


def test_dose_needs_both_ends_of_the_window() -> None:
    s = {h.qi(2010, 1): 10.0}
    assert h.change(s, h.qi(2013, 1)) is None
    s[h.qi(2013, 1)] = 16.0
    assert h.change(s, h.qi(2013, 1)) == 6.0
    fx = h.dose_fixed(s, h.qi(2013, 1), h.qi(2013, 4), lag=2)
    assert fx == {h.qi(2013, 3): 6.0}


def test_demean_over_markets_present() -> None:
    d = h.demean({"A": {1: 4.0, 2: 1.0}, "B": {1: 2.0}})
    assert d["A"] == {1: 1.0, 2: 0.0}
    assert d["B"] == {1: -1.0}


def _excess(n_months: int, start: int) -> dict[int, float]:
    return {start + k: 0.01 for k in range(n_months)}


def test_rows_windows_and_gfc_drop() -> None:
    d = h.qi(2000, 1)  # ends March 2000
    me = h.qend_month(d)
    e = {"A": {m: 0.0 for m in range(me - 35, me + 13)}}
    e["A"][me + 1] = 0.05
    e["A"][me + 12] = 0.02
    e["A"][me] = 0.03
    dose = {"A": {d: 1.0, d + 1: 2.0}}
    rows = h.base_rows(e, dose, h.Spec(d0=d, d1=d + 1))
    assert len(rows) == 1  # d + 1 lacks its last outcome month
    i, dd, y, c12, c36 = rows[0]
    assert (i, dd) == ("A", d) and math.isclose(y, 0.07)
    assert math.isclose(c12, 0.03) and math.isclose(c36, 0.03)
    assert h.base_rows(e, dose, h.Spec(d0=d, d1=d + 1, drop=(d, d))) == []
    # the card's GFC window: outcome windows that overlap 2008-01 .. 2010-12
    assert h.qend_month(h.GFC[0]) + h.H >= mi(2008, 1) > h.qend_month(h.GFC[0] - 1) + h.H
    assert h.qend_month(h.GFC[1]) + 1 <= mi(2010, 12) < h.qend_month(h.GFC[1] + 1) + 1


def _panel(beta: float, seed: int = 0) -> tuple[list[h.Row], h.Dose]:
    rng = np.random.default_rng(seed)
    rows: list[h.Row] = []
    dose: h.Dose = {}
    for c in "ABCDEFGH":
        dose[c] = {d: float(v) for d, v in enumerate(rng.normal(size=80))}
        for d in range(8, 80):
            y = beta * dose[c][d] / 100 + rng.normal() * 0.02
            rows.append((c, d, y, float(rng.normal()), float(rng.normal())))
    return rows, dose


def test_fit_recovers_a_planted_negative_slope_and_shift_drops_rows() -> None:
    rows, dose = _panel(-5.0)
    b, t, n = h.fit(rows, dose, h.Spec())
    assert n == len(rows)
    assert -6.0 < b < -4.0 and t < -10
    _, _, n8 = h.fit(rows, dose, h.Spec(), shift=9)
    assert n8 == 8 * 71  # d = 8 has no dose at d - 9
    b0, t0, _ = h.fit(*_panel(0.0, seed=1), h.Spec())
    assert abs(t0) < 3


def test_fama_macbeth_sign() -> None:
    rows, dose = _panel(-5.0)
    b, t, n = h.fama_macbeth(rows, dose)
    assert n == 72 and b < -4 and t < -5


def test_surrogates_keep_each_markets_values_and_quarters() -> None:
    dose = {"A": {d: float(d % 7) for d in range(40)}, "B": {5: 1.0, 6: 2.0}}
    s = h.surrogates(dose, m=3, seed=1)
    assert len(s) == 3
    for sd in s:
        assert sorted(sd["A"]) == sorted(dose["A"])
        assert sorted(sd["A"].values()) == sorted(dose["A"].values())
        assert sd["B"] == dose["B"]  # too short: kept
    assert s[0]["A"] != dose["A"]
    assert h.surrogates(dose, m=3, seed=1)[2] == s[2]


def test_ranks_and_gate_rule() -> None:
    assert h.rank_low(-3.0, [-1.0, -2.0, float("nan")]) == 1
    assert h.rank_low(-1.5, [-1.0, -2.0, -4.0]) == 3
    assert h.passes(-1.0, -2.1, 1, 2)
    assert not h.passes(-1.0, -1.9, 1, 1)
    assert not h.passes(-1.0, -2.5, 3, 1)
    assert not h.passes(-1.0, -2.5, 1, 3)
    assert not h.passes(1.0, -2.5, 1, 1)


def test_pooled_acf_of_a_smooth_series_is_high() -> None:
    dose = {"A": {d: math.sin(d / 10) for d in range(200)}}
    assert h.pooled_acf(dose, 1) > 0.95


def test_usd_excess_and_vintage_dates() -> None:
    eu = h.usd_excess({"A": {1: 0.1, 2: 0.0}}, {1: 0.0})
    assert eu == {"A": {1: math.log1p(0.1)}}
    vd = h.vintage_dates()
    assert vd[0] == h.FIRST_VINTAGE and vd[1] == "2016-06-30" and vd[-1] == h.LATEST
    assert vd[-2] == "2025-09-30"


def test_r53_ratio_change_relative_and_rows() -> None:
    import hhcredit1_r53 as r  # type: ignore[import-not-found]

    x = r.ratio_change({"A": {1900: 10.0, 1903: 30.0}}, {"A": {1900: 100.0, 1903: 100.0}})
    assert x == {"A": {1903: 20.0}}
    e = r.relative({"A": {1: 0.1}, "B": {1: 0.3}, "C": {1: 0.2, 2: 0.5}})
    assert math.isclose(e["A"][1], 0.1 - 0.25) and 2 not in e["C"]
    ex = {"A": {y: 0.01 * y for y in range(1900, 1910)}}
    rows = r.rows_for(ex, {"A": {1903: 1.0, 1908: 2.0}}, y0=1880, y1=1977)
    assert len(rows) == 1  # s = 1908 needs the outcome year 1910
    i, s, y, c1, c3 = rows[0]
    assert (i, s) == ("A", 1903)
    assert math.isclose(y, 19.05) and math.isclose(c1, 19.04)
    assert math.isclose(c3, 19.04 + 19.03 + 19.02)
    assert r.rows_for(ex, {"A": {1903: 1.0}}, y0=1880, y1=1904) == []
