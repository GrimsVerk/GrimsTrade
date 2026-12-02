"""jst-credit-smooth-1: linearity detection, BIS annualisation, agreement, labels, touch shares."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import jstcreditsmooth1 as j  # type: ignore[import-not-found]  # noqa: E402


def test_decimals() -> None:
    assert j.decimals("1234") == 0
    assert j.decimals("12.50") == 1
    assert j.decimals("0.123456789") == j.MAX_DEC
    assert j.decimals("1e-05") == j.MAX_DEC


def test_linear_and_geometric_stretches_found_benchmarks_excluded() -> None:
    # benchmarks 1900, 1905, 1910: linear in level between them, noisy elsewhere
    x = {1898: 7.0, 1899: 9.5}
    for y in range(1900, 1911):
        x[y] = 10.0 + (y - 1900) * (2.0 if y <= 1905 else 3.0) - (5.0 if y > 1905 else 0.0)
    x[1911] = 40.0
    d = j.transforms(x, None, 0.0)
    # 1901-1904 interior of the first line, 1906-1909 of the second; 1905 is a kink (benchmark)
    assert d["level"] == {1901, 1902, 1903, 1904, 1906, 1907, 1908, 1909}
    g = {y: 100.0 * 1.05 ** (y - 1900) for y in range(1900, 1906)}
    assert j.transforms(g, None, 0.0)["ln"] == {1901, 1902, 1903, 1904}


def test_single_near_linear_year_is_not_a_stretch() -> None:
    x = {1900: 1.0, 1901: 2.0, 1902: 3.0, 1903: 5.0, 1904: 4.0}
    assert j.stretch_years(j.near_linear(x, lambda t: 1e-9)) == set()


def test_rounding_unit_widens_level_tolerance() -> None:
    x = {1900: 10.0, 1901: 11.0, 1902: 12.03, 1903: 13.0, 1904: 20.0}
    assert j.transforms(x, None, 0.0)["level"] == set()
    assert j.transforms(x, None, 0.05)["level"] == {1901, 1902}


def test_ratio_transform() -> None:
    gdp = {y: 100.0 * 1.1 ** (y - 1900) for y in range(1900, 1906)}
    loans = {y: gdp[y] * (0.5 + 0.01 * (y - 1900)) for y in gdp}
    assert j.transforms(loans, gdp, 0.0)["ratio"] == {1901, 1902, 1903, 1904}


def test_annual_q4_and_mean() -> None:
    q = {2000 * 4 + k: float(k) for k in range(4)}
    q[2001 * 4 + 3] = 9.0
    assert j.annual_q4(q) == {2000: 3.0, 2001: 9.0}
    assert j.annual_mean(q) == {2000: 1.5}


def test_agree_identical_series() -> None:
    rng = np.random.default_rng(1)
    s = {
        y: 50.0 * math.exp(v)
        for y, v in zip(range(1980, 2020), np.cumsum(rng.normal(0, 0.05, 40)), strict=True)
    }
    g = j.agree(s, s)
    assert abs(g.c_ch - 1) < 1e-12 and abs(g.sd_ratio - 1) < 1e-12
    assert (g.first, g.last) == (1980, 2019) and g.n_ch == 39


def test_labels() -> None:
    sm = j.Scr("smoothed", ["1a"], 0.6, 30)
    raw = j.Scr("raw", [], 0.0, 30)
    short = j.Scr("short", [], 0.0, 10)
    assert j.label(0.3, sm, sm, 0.9, True) == "interpolated"
    assert j.label(0.0, sm, sm, 0.9, True) == "real persistence"
    assert (
        j.label(0.1, sm, sm, 0.3, True) == "partly interpolated; both persistent, series disagree"
    )
    assert j.label(0.0, sm, raw, 0.9, True) == "JST-specific smoothing"
    assert j.label(0.0, raw, raw, 0.9, False) == "not smoothed"
    assert j.label(0.0, sm, short, 0.9, True) == "undetermined"


def test_bridge_and_touch_share() -> None:
    s, filled = j.bridge({1900: 0.0, 1903: 3.0, 1920: 1.0})
    assert filled == {1901, 1902} and s[1902] == 2.0 and 1910 not in s
    cells = [("A", (1902, 1899)), ("A", (1905, 1902)), ("A", (1910, 1907)), ("B", (1902, 1899))]
    assert j.touch_share(cells, {"A": {1902}}) == 0.5
    assert j.touch_label(0.3) == "rests on interpolated stretches"
    assert j.touch_label(0.1) == "partly" and j.touch_label(0.0) == "no"
