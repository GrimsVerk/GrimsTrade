"""Offline tests for research/lib/zccurve1.py (parsers on tiny fixtures, curve-trade returns)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import zccurve1 as z  # type: ignore[import-not-found]  # noqa: E402

mi = z.mi
P = (4.0, -1.0, 0.5, 0.2, 1.5, 6.0)  # Svensson parameters


def test_nss_limits() -> None:
    # short end -> b0 + b1, long end -> b0
    assert abs(z.nss(P, 1e-6) - 3.0) < 1e-4
    assert abs(z.nss(P, 1e4) - 4.0) < 1e-2


def test_month_end_keeps_the_last_observation() -> None:
    d = {
        date(2000, 1, 3): 1.0,
        date(2000, 1, 31): 2.0,
        date(2000, 1, 28): 9.0,
        date(2000, 2, 1): 3.0,
    }
    assert z.month_end(d) == {mi(2000, 1): 2.0, mi(2000, 2): 3.0}


def test_interp_no_extrapolation() -> None:
    c = {1.0: 2.0, 2.0: 4.0}
    assert z.interp(c, 1.5) == 3.0
    assert z.interp(c, 2.0) == 4.0
    assert z.interp(c, 0.5) is None and z.interp(c, 2.5) is None


def test_zero_return_flat_curve_earns_the_yield() -> None:
    assert abs(z.zero_return(6.0, 6.0, 10.0) - (math.exp(0.06 / 12) - 1)) < 1e-12


def test_trade_on_a_flat_unchanged_curve_is_near_zero() -> None:
    flat = {n: 5.0 for n in z.ZERO_GRID}
    cur = {mi(2000, 1): flat, mi(2000, 2): flat}
    rf = {mi(2000, 1): 1200.0 * (math.exp(0.05 / 12) - 1)}  # simple rate equal to the yield
    t = z.trade(cur, "zero", 10.0, 5.0, rf)
    assert list(t) == [mi(2000, 2)]
    assert abs(t[mi(2000, 2)]) < 1e-10


def test_duration_neutral_zero_trade_hedges_a_parallel_shift() -> None:
    a = {n: 5.0 for n in z.ZERO_GRID}
    b = {n: 6.0 for n in z.ZERO_GRID}  # +100 bp everywhere
    rf = {mi(2000, 1): 5.0}
    t = z.trade({mi(2000, 1): a, mi(2000, 2): b}, "zero", 10.0, 5.0, rf)[mi(2000, 2)]
    unhedged = 100 * (z.zero_return(5.0, 6.0, 10.0) - 0.05 / 12)
    assert abs(t) < 0.6 < abs(unhedged)  # convexity residual only (about +0.45%), vs -9%
    # a steepening (10y up 100 bp, 5y flat) loses about the 10y duration times the move
    st = {n: (6.0 if n > 6 else 5.0) for n in z.ZERO_GRID}
    t2 = z.trade({mi(2000, 1): a, mi(2000, 2): st}, "zero", 10.0, 5.0, rf)[mi(2000, 2)]
    assert -10.0 < t2 < -8.0


def test_par_trade_uses_duration_ratio() -> None:
    a = {5.0: 4.0, 10.0: 4.0}
    rf = {mi(2000, 1): 4.0}
    t = z.trade({mi(2000, 1): a, mi(2000, 2): a}, "par", 10.0, 5.0, rf)[mi(2000, 2)]
    # unchanged par yields equal to the bill rate: both legs earn the coupon, net zero
    assert abs(t) < 1e-3
    h = z.par_duration(4.0, 10.0) / z.par_duration(4.0, 5.0)
    assert 1.7 < h < 1.9


def test_trade_skips_months_without_a_short_rate_or_tenor() -> None:
    a = {5.0: 4.0, 10.0: 4.0}
    cur = {mi(2000, 1): a, mi(2000, 2): a, mi(2000, 3): {10.0: 4.0}}
    assert list(z.trade(cur, "par", 10.0, 5.0, {mi(2000, 2): 4.0})) == []


def test_parse_gsw() -> None:
    text = (
        '"Note"\n\nSeries,X\n'
        "Date,BETA0,BETA1,BETA2,BETA3,SVENY10,TAU1,TAU2\n"
        "1961-06-14,3.9,-1.2,-1.9,0,NA,0.5,-999.99\n"
        "1990-06-29,4.0,-1.0,0.5,0.2,8.3,1.5,6.0\n"
        "1990-07-02,NA,NA,NA,NA,NA,NA,NA\n"
    )
    g = z.parse_gsw(text)
    assert g[date(1990, 6, 29)] == P
    assert g[date(1961, 6, 14)][3] == 0  # Nelson-Siegel era: tau2 unused
    assert date(1990, 7, 2) not in g


def test_parse_snb_params() -> None:
    text = '﻿"CubeId";"rendopar"\n\n"Date";"d0";"Value"\n' + "".join(
        f'"1988-01-29";"{k}";"{v}"\n'
        for k, v in zip(("b0", "b1", "b2", "b3", "t1", "t2"), P, strict=True)
    )
    text += '"1988-02-01";"b0";\n'
    assert z.parse_snb_params(text) == {date(1988, 1, 29): P}


def test_parse_boc() -> None:
    text = "Date, ZC025YR, ZC1000YR, \n1986-01-02, 0.0948, na, \n1991-01-02, 0.10, 0.095, \n"
    b = z.parse_boc(text)
    assert b[date(1986, 1, 2)] == {0.25: 9.48}
    assert abs(b[date(1991, 1, 2)][10.0] - 9.5) < 1e-12


def test_parse_mof() -> None:
    text = (
        "Interest Rate,,,(Unit : %)\nDate,1Y,2Y,10Y\n1974/9/24,10.3,9.3,-\n2026/11/30,1.6,1.8,2.7\n"
    )
    m = z.parse_mof(text)
    assert m[date(1974, 9, 24)] == {1.0: 10.3, 2.0: 9.3}
    assert m[date(2026, 11, 30)][10.0] == 2.7


def test_parse_swea_and_nb() -> None:
    sw = z.parse_swea('[{"date":"1987-01-07","value":10.78},{"date":"1987-01-08","value":null}]')
    assert sw == {date(1987, 1, 7): 10.78}
    nb = (
        "FREQ;Frequency;TENOR;Tenor;INSTRUMENT_TYPE;Instrument Type;DECIMALS;Decimals;"
        "TIME_PERIOD;OBS_VALUE\n"
        "B;Business;10Y;10 years;GBON;Government bonds;3;Three;2019-01-02;1.665\n"
        "B;Business;5Y;5 years;GBON;Government bonds;3;Three;2019-01-02;1.2\n"
    )
    assert z.parse_nb_csv(nb, "10Y") == {date(2019, 1, 2): 1.665}
    rows = [["", "Frequency", "Business"], ["", "1985-01-04", "12.5"], ["", "1985-01-11", ""]]
    assert z.parse_nb_rows(rows) == {date(1985, 1, 4): 12.5}


def test_parse_boe_rows() -> None:
    rows = [
        ["", "UK nominal spot"],
        ["months:", "1", "2"],
        ["years:", "0.5", "1"],
        [],
        ["25599", "", "8.6"],
        ["25627", "8.4", "8.3"],
    ]
    b = z.parse_boe_rows(rows)
    assert b[date(1970, 1, 31)] == {1.0: 8.6}
    assert b[date(1970, 2, 28)] == {0.5: 8.4, 1.0: 8.3}


def test_on_grid_and_span() -> None:
    g = z.on_grid({1.0: 1.0, 2.0: 2.0, 5.0: 5.0, 10.0: 10.0})
    assert abs(g[5.0 - z.ONE] - (5.0 - z.ONE)) < 1e-12 and g[10.0] == 10.0
    c = {mi(1990, 1): {10.0: 1.0}, mi(1990, 3): {10.0: 1.0}}
    assert z.span(c, 10.0) == "1990-01 .. 1990-03 (1 gaps)"
    assert z.span(c, 5.0) == "-"


def test_gate_trade_panel_cuts_at_last_month() -> None:
    import zccurve1gate as g  # type: ignore[import-not-found]

    a = {5.0: 4.0, 10.0: 4.0}
    cur = {m: a for m in range(mi(2025, 7), mi(2025, 12))}
    sr = {m: 4.0 for m in cur}
    p = g.trade_panel({"X": ("par", cur)}, sr={"X": sr}, markets=["X"], last=mi(2025, 9))
    assert sorted(p["X"]) == [mi(2025, 8), mi(2025, 9)]
    rho, n = g.corr_on({1: 1.0, 2: 2.0, 3: 3.0}, {1: 2.0, 2: 4.0, 3: 7.0, 4: 0.0})
    assert n == 3 and rho > 0.9
