# ruff: noqa: E501  (fixed-width sample rows)
"""drought-uk-long-1 step 1: rainfall parsing and the dose rule (offline, synthetic)."""

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
d1: Any = importlib.import_module("droughtuklong1")


def ym(y: int, m: int) -> int:
    return y * 12 + m - 1


def test_parse_reads_year_rows_and_skips_missing() -> None:
    text = "\n".join(
        [
            "Monthly precipitation (mm). Header line 2020",
            "  Year    Jan    Feb    Mar    Apr    May    Jun    Jul    Aug    Sep    Oct    Nov    Dec  Annual",
            "  1800   10.0   20.0   30.0   40.0   50.0   60.0   70.0   80.0   90.0  100.0  110.0  120.0  780.0",
            "  1801    1.0 -99.9 -99.9 -99.9 -99.9 -99.9 -99.9 -99.9 -99.9 -99.9 -99.9 -99.9 -99.9",
        ]
    )
    r = d1.parse_hadewp(text)
    assert r[ym(1800, 1)] == 10.0 and r[ym(1800, 12)] == 120.0
    assert r[ym(1801, 1)] == 1.0 and ym(1801, 2) not in r
    assert len(r) == 13


def test_rolling_sum_needs_the_whole_window() -> None:
    r = {ym(1800, k): float(k) for k in range(1, 13)}
    del r[ym(1800, 5)]
    s = d1.rolling_sum(r, 3)
    assert s[ym(1800, 4)] == 2 + 3 + 4
    assert ym(1800, 5) not in s and ym(1800, 7) not in s
    assert s[ym(1800, 8)] == 6 + 7 + 8


def test_standardise_by_calendar_month_over_the_climatology_only() -> None:
    rng = np.random.default_rng(1)
    rw = {
        m: float(rng.normal(100 + 10 * (m % 12), 5)) for m in range(ym(1800, 1), ym(1860, 12) + 1)
    }
    rw[ym(1861, 1)] = 1e6  # outside the climatology: standardised but never in mu / sd
    d = d1.standardise(rw, ym(1800, 1), ym(1860, 12))
    for c in range(12):
        v = np.array([x for m, x in d.items() if m % 12 == c and m <= ym(1860, 12)])
        assert abs(v.mean()) < 1e-9 and abs(v.std(ddof=1) - 1) < 1e-9
    assert d[ym(1861, 1)] > 1e3


def test_quarter_dose_averages_months_two_to_four_before() -> None:
    d = {ym(1800, k): float(k) for k in range(1, 13)}
    t = ym(1800, 9)
    assert d1.quarter_dose(d, t) == (5 + 6 + 7) / 3
    assert math.isnan(d1.quarter_dose(d, ym(1800, 4)))  # needs 1799-12


def test_grid_is_demeaned_on_its_finite_rows() -> None:
    d = {ym(1800, k): float(k) for k in range(1, 13)}
    g = d1.grid(d, ym(1800, 3), ym(1800, 12))
    assert g.shape == (10, 1)
    assert np.isnan(g[:2, 0]).all() and np.isfinite(g[2:, 0]).all()
    assert abs(np.nanmean(g)) < 1e-12


def test_guard_needs_seventy_percent_and_twice_the_earlier_best() -> None:
    def o(lo: float) -> dict[str, Any]:
        rd = {"pooled_ir": 0.30, "t_power_crit": lo + 0.1, "s_power_crit": lo}
        return {"power": {"untouched 1767-1961 (guard)": [{"readings": [rd]}]}}

    assert d1.guard_of(o(0.70))["go"] is True
    assert d1.guard_of(o(0.69))["go"] is False
