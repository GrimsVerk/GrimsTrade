"""Offline tests for research/lib/zcwiden1.py (JGB par-to-zero bootstrap, Treasury TNC parser)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import zcwiden1 as w  # type: ignore[import-not-found]  # noqa: E402

mi = w.mi


def test_flat_par_curve_gives_the_flat_zero_curve() -> None:
    # a flat 4% semiannual par curve is a flat 4% semiannual zero curve
    z = w.bootstrap_par({1.0: 4.0, 5.0: 4.0, 10.0: 4.0})
    cont = 200.0 * math.log1p(0.04 / 2)
    assert sorted(z) == [k * 0.5 for k in range(1, 21)]
    assert all(abs(v - cont) < 1e-12 for v in z.values())


def test_bootstrap_round_trips_to_the_par_curve() -> None:
    par = {1.0: 0.5, 2.0: 0.9, 3.0: 1.4, 5.0: 2.2, 7.0: 2.7, 10.0: 3.1}
    z = w.bootstrap_par(par)
    for n in par:
        assert abs(w.par_from_zeros(z, n) - par[n]) < 1e-10


def test_upward_par_curve_puts_long_zeros_above_par() -> None:
    z = w.bootstrap_par({1.0: 1.0, 10.0: 5.0})
    p10 = 200.0 * math.log1p(0.05 / 2)  # par yield in continuous terms
    assert z[10.0] > p10
    assert abs(z[1.0] - 200.0 * math.log1p(0.01 / 2)) < 1e-12


def test_par_at_halves_is_flat_below_the_first_tenor_and_bridges_gaps() -> None:
    h = w.par_at_halves({1.0: 2.0, 2.0: 3.0, 10.0: 5.0, 15.0: 6.0})
    assert h[0.5] == 2.0 and h[1.5] == 2.5
    assert abs(h[12.5] - 5.5) < 1e-12
    assert max(h) == 15.0


def test_negative_yields_bootstrap() -> None:
    z = w.bootstrap_par({1.0: -0.2, 5.0: -0.1, 10.0: 0.1})
    assert z[1.0] < 0 and z[10.0] > z[5.0]
    assert abs(w.par_from_zeros(z, 5.0) - (-0.1)) < 1e-10


TNC_ROWS: list[list[object]] = [
    ["The Treasury Nominal Coupon-Issue (TNC) Yield Curve", "", "", ""],
    ["End of Month Spot Rates, Percent", "", "", ""],
    ["", "", "", ""],
    ["", "", "1977", "", "1978", ""],
    ["Maturity", "", "Nov", "Dec", "Jan", "Feb"],
    ["", "", "", "", "", ""],
    [0.5, "", 6.5, 6.6, 6.7, ""],
    ["1", "", "6.9", "7.0", "7.1", ""],
    [1.5, "", 7.0, "", 7.2, ""],
]


def test_parse_tnc_rows_reads_years_months_and_skips_blanks() -> None:
    c = w.parse_tnc_rows(TNC_ROWS)
    assert list(c) == [mi(1977, 11), mi(1977, 12), mi(1978, 1)]  # Feb 1978 blank: skipped
    assert c[mi(1977, 11)] == {0.5: 6.5, 1.0: 6.9, 1.5: 7.0}
    assert c[mi(1977, 12)] == {0.5: 6.6, 1.0: 7.0}
    assert c[mi(1978, 1)][1.5] == 7.2


def test_parse_tnc_rows_first_column_months_take_the_year_row() -> None:
    # 'Jan' under '1978' must land in 1978 even when the year sits only over its first month
    rows: list[list[object]] = [
        ["", "", "1978", "", "", "1979"],
        ["Maturity", "", "Jan", "Feb", "Mar", "Jan"],
        [2.0, "", 1.0, 2.0, 3.0, 4.0],
    ]
    c = w.parse_tnc_rows(rows)
    assert {m: v[2.0] for m, v in c.items()} == {
        mi(1978, 1): 1.0,
        mi(1978, 2): 2.0,
        mi(1978, 3): 3.0,
        mi(1979, 1): 4.0,
    }


def test_semi_to_cont() -> None:
    assert abs(w.semi_to_cont(4.0) - 200.0 * math.log(1.02)) < 1e-12
    assert w.semi_to_cont(0.0) == 0.0


def test_overlap_reports_level_change_and_mean() -> None:
    x = {mi(2000, k): float(k * k) for k in range(1, 7)}
    y = {m: v - 0.5 for m, v in x.items()}
    y[mi(2000, 3)] += 0.1
    n, lv, dc, md = w.overlap(x, y)
    assert n == 6 and lv > 0.99 and 0.9 < dc < 1.0 - 1e-6 and abs(md - (0.5 - 0.1 / 6)) < 1e-12


MK_TEXT = """    YEAR   MONTH   NMATS    NOBS      SE     TAX
   0.000   0.083   2.000
  10.000
1946.000  12.000  40.000  38.000  19.197   0.000
   0.177   0.325   0.954
 -88.888
1947.000   1.000  40.000  38.000  19.119   0.000
   0.160   0.322   0.937
   1.824
"""


def test_parse_mk_reads_records_and_drops_missing_maturities() -> None:
    c = w.parse_mk(MK_TEXT)
    assert list(c) == [mi(1946, 12), mi(1947, 1)]
    assert c[mi(1946, 12)] == {0.0: 0.177, 0.083: 0.325, 2.0: 0.954}  # 10y -88.888 dropped
    assert c[mi(1947, 1)][10.0] == 1.824


BOI_TEXT = (
    "SERIES_CODE,FREQ,NOMINAL_REAL,TIME_PERIOD,OBS_VALUE\n"
    "ZC_TSB_ZND_02Y_MA,M,N,2024-01,3.78\n"
    "ZC_TSB_ZRD_02Y_MA,M,R,2024-01,1.18\n"
    "ZC_TSB_ZND_10Y_MA,M,N,2024-01,4.10\n"
    "ZC_TSB_ZND_10Y_MA,M,N,2024-02,\n"
    "EXP_EXB_ZD_10Y_MA,M,_Z,2024-01,2.62\n"
)


def test_parse_boi_csv_keeps_nominal_zero_series_only() -> None:
    c = w.parse_boi_csv(BOI_TEXT)
    assert c == {mi(2024, 1): {2.0: 3.78, 10.0: 4.10}}
    assert w.parse_boi_csv(BOI_TEXT, prefix="ZC_TSB_ZRD_") == {mi(2024, 1): {2.0: 1.18}}
