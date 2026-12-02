"""Offline tests for research/lib/panelnull.py (lane panel-episodes-1)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
pn: Any = importlib.import_module("panelnull")


def test_rho_pooled_and_within_differ_on_market_levels() -> None:
    # Two markets, each dose a constant level plus noise uncorrelated with its own lag:
    # pooled rho is high (levels differ), within-market rho is near zero.
    rng = np.random.default_rng(1)
    dose = {
        "A": {d: 10.0 + float(rng.normal()) for d in range(200)},
        "B": {d: -10.0 + float(rng.normal()) for d in range(200)},
    }
    rows = [(i, d) for i in dose for d in range(200)]
    r = pn.rho_k(rows, dose, 5)
    assert r.n == 2 * 195
    assert r.pooled > 0.9
    assert abs(r.within) < 0.2


def test_rho_exact_copy_and_anticopy() -> None:
    # A period-8 sine: k = 8 is a copy (rho 1), k = 4 an anti-copy (rho -1).
    dose = {"A": {d: math.sin(2 * math.pi * d / 8) for d in range(64)}}
    rows = [("A", d, 0.0) for d in range(64)]
    t = {r.k: r for r in pn.rho_table(rows, dose, [4, 8])}
    assert math.isclose(t[8].pooled, 1.0, abs_tol=1e-9)
    assert math.isclose(t[4].pooled, -1.0, abs_tol=1e-9)
    assert math.isclose(t[8].within, 1.0, abs_tol=1e-9)
    assert t[8].n == 56


def test_rho_too_few_rows_is_nan() -> None:
    r = pn.rho_k([("A", 3)], {"A": {1: 1.0, 3: 2.0}}, 2)
    assert r.n == 1 and math.isnan(r.pooled) and math.isnan(r.within)


def test_drop_episodes_by_market_and_window_overlap() -> None:
    ep = pn.Episode("E", ("A",), 100, 111)  # months 100..111

    def win(d: int) -> tuple[int, int]:
        return d * 3 + 3, d * 3 + 14  # twelve months after quarter d's end

    rows = [(i, d) for i in ("A", "B") for d in range(25, 40)]
    kept = pn.drop_episodes(rows, [ep], win)
    dropped = {r for r in rows if r not in kept}
    assert all(i == "A" for i, _ in dropped)  # B never dropped
    # quarter d is hit when [3d + 3, 3d + 14] overlaps [100, 111]: 3d + 14 >= 100 and 3d + 3 <= 111
    want = {d for d in range(25, 40) if 3 * d + 14 >= 100 and 3 * d <= 108}
    assert {d for _, d in dropped} == want


def test_pseudo_episodes_keep_shape_and_range() -> None:
    rng = np.random.default_rng(7)
    eps = [pn.Episode("E1", ("A", "B", "C"), 1990 * 12, 1993 * 12 + 11)]
    mk = [chr(65 + j) for j in range(10)]
    for _ in range(200):
        (p,) = pn.pseudo_episodes(rng, eps, mk, 1979, 2024)
        assert len(p.markets) == 3 and len(set(p.markets)) == 3
        assert p.last - p.first + 1 == 48
        assert p.first >= 1979 * 12 and p.last <= 2024 * 12 + 11


def test_family_summary_and_rank() -> None:
    ts = [float(x) for x in range(-3, 4)]  # -3..3
    f = pn.family(-2.5, ts)
    assert f.median == 0.0 and f.rank_low == 2  # only -3 below
    assert math.isclose(f.sd, float(np.std(ts, ddof=1)))
    assert pn.percentile(0.0, ts) == 50.0


def test_lane_window_and_w55_dose() -> None:
    pe: Any = importlib.import_module("panelepisodes1")
    hc: Any = importlib.import_module("hhcredit1")
    d = hc.qi(2008, 1)  # 2008Q1 ends in March: outcome April 2008 .. March 2009
    assert pe.window(d) == (2008 * 12 + 3, 2009 * 12 + 2)
    # before the first as-known quarter: first vintage at L = d - 3, 100 x log change over 12 q
    first = {
        q: 100.0 * (1.01 ** (q - hc.qi(2000, 1))) for q in range(hc.qi(2000, 1), hc.qi(2014, 1))
    }
    x = pe.w55_dose_asknown({}, first)
    q = hc.qi(2010, 1)
    assert math.isclose(x[q], 100.0 * 12 * math.log(1.01), rel_tol=1e-9)


def test_diagnostic_block_drops_japan_1990_98_and_lists_rho() -> None:
    # Annual periods d = year; outcome window = the year's twelve months. The toy "fit" reports
    # the number of JP rows as its true t, so the drop-Japan cell must show 9 fewer (1990-1998).
    years = range(1980, 2010)
    dose = {i: {d: float(d % 7) for d in years} for i in ("JP", "US")}
    rows = [(i, d) for i in dose for d in years]

    def win(d: int) -> tuple[int, int]:
        return d * 12, d * 12 + 11

    def cell(rr: Any) -> tuple[float, list[float], int]:
        jp = float(sum(1 for i, _ in rr if i == "JP"))
        return jp, [jp - 1.0, jp + 1.0], len(rr)

    lines = pn.diagnostic_block(rows, dose, [7, 3], cell, win)
    base = next(x for x in lines if x.startswith("| Base |"))
    jp = next(x for x in lines if x.startswith("| Drop Japan 1990-98 |"))
    assert base.split("|")[2].strip() == "60" and base.split("|")[3].strip() == "+30.00"
    assert jp.split("|")[2].strip() == "51" and jp.split("|")[3].strip() == "+21.00"
    rho = [x for x in lines if x.startswith("| 7 |") or x.startswith("| 3 |")]
    assert jp.split("|")[8].strip() == "+9.00"  # shifted median 30 -> 21
    assert "rank (1 = lowest of 3)" in lines[2]
    assert len(rho) == 2
    assert rho[0].split("|")[2].strip() == "+29.00"  # t_k at k = 7 on the base rows
    assert rho[0].split("|")[3].strip() == "+1.00"  # period-7 dose: k = 7 is an exact copy
    assert "does not change the verdict" in lines[0]
    assert not any(x.startswith("Warning") for x in lines)
    # a window on another index (years, not months) drops nothing: the block warns
    bad = pn.diagnostic_block(rows, dose, [7, 3], cell, lambda d: (d, d))
    assert any(x.startswith("Warning: dropping Japan 1990-98 removed no rows") for x in bad)


def test_japan_1990_98_month_edges() -> None:
    jp = pn.JAPAN_1990_98
    mi = 12  # month index y * 12 + m - 1

    def monthly(d: int) -> tuple[int, int]:  # decision month d, outcome the next twelve months
        return d + 1, d + 12

    def kept(window: Any, d: int) -> bool:
        return bool(pn.drop_episodes([("JP", d)], [jp], window))

    assert kept(monthly, 1988 * mi + 11)  # outcome Jan-Dec 1989: ends just before
    assert not kept(monthly, 1989 * mi + 0)  # outcome ends Jan 1990
    assert not kept(monthly, 1998 * mi + 10)  # outcome starts Dec 1998
    assert kept(monthly, 1998 * mi + 11)  # outcome starts Jan 1999
    # the quarterly gates' window (panelepisodes1.window, hhcredit1 quarters)
    pe: Any = importlib.import_module("panelepisodes1")
    hc: Any = importlib.import_module("hhcredit1")
    assert kept(pe.window, hc.qi(1988, 4))  # outcome Jan-Dec 1989
    assert not kept(pe.window, hc.qi(1989, 1))  # outcome Apr 1989 - Mar 1990
    assert not kept(pe.window, hc.qi(1998, 3))  # outcome Oct 1998 - Sep 1999
    assert kept(pe.window, hc.qi(1998, 4))  # outcome Jan-Dec 1999
