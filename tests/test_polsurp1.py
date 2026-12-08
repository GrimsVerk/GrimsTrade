"""Offline tests for research/lib/polsurp1.py (lane policy-surprise-1, gate W105)."""

from __future__ import annotations

import importlib
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
ps: Any = importlib.import_module("polsurp1")


def sessions(n: int, first: date = date(2001, 1, 1)) -> list[date]:
    out: list[date] = []
    d = first
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def test_par_bond_prices_at_par_and_duration() -> None:
    for y in (0.0, 0.01, 0.05, -0.002):
        assert math.isclose(ps.par_price(y, y, 20), 1.0, abs_tol=1e-9)
    d, c = ps.dur_conv(0.05, 20)
    assert math.isclose(d, (1 - 1.025**-40) / 0.05, rel_tol=1e-6)  # par bond's modified duration
    assert c > d * d / 2  # positive convexity of a coupon bond
    d0, _ = ps.dur_conv(0.0, 2)
    assert math.isclose(d0, 2.0, rel_tol=1e-3)  # zero yield: duration about the maturity


def test_excess_return_is_carry_minus_bill_when_yields_stand_still() -> None:
    days = [date(2020, 1, 6), date(2020, 1, 7), date(2020, 1, 10)]
    r = ps.excess_returns(days, [4.0, 4.0, 4.0], [1.0, 1.0, 1.0], 20)
    assert math.isnan(r[0])
    assert math.isclose(r[1], 100 * 0.03 / 365, rel_tol=1e-9)
    assert math.isclose(r[2], 100 * 0.03 * 3 / 365, rel_tol=1e-9)
    up = ps.excess_returns(days[:2], [4.0, 4.1], [1.0, 1.0], 20)
    assert up[1] < -1.0  # a 10 bp rise costs a 20-year bond more than 1%


def test_window_sum_counts_the_window_and_refuses_gaps() -> None:
    r = np.array([np.nan, 1.0, 2.0, 3.0, 4.0, 5.0])
    c = ps.cumsum0(r)
    assert ps.window_sum(c, 0, 2, 4) == 2.0 + 3.0 + 4.0
    assert math.isnan(ps.window_sum(c, 3, 2, 4))  # past the end
    r[3] = np.nan
    c = ps.cumsum0(r)
    assert math.isnan(ps.window_sum(c, 0, 2, 4))
    assert ps.window_sum(c, 2, 2, 3) == 4.0 + 5.0


def test_ols_hc1_recovers_a_slope_and_handles_controls() -> None:
    rng = np.random.default_rng(1)
    x = rng.standard_normal(400)
    z = rng.standard_normal(400)
    y = 0.5 - 2.0 * x + 1.0 * z + 0.5 * rng.standard_normal(400)
    b, t, n = ps.ols_hc1(y, x)
    assert n == 400 and abs(b + 2.0) < 0.2 and t < -10
    b2, _, _ = ps.ols_hc1(y, x, np.column_stack([z]))
    assert abs(b2 + 2.0) < 0.1
    y[0] = np.nan
    assert ps.ols_hc1(y, x)[2] == 399


def test_shifted_calendar_moves_events_and_drops_near_true_days() -> None:
    true = [30, 60, 90]
    out = ps.shifted([30, 60], 3, true, 200, 2)
    assert out == [33, 63]
    assert ps.shifted([30, 60], 29, true, 200, 2) == []  # lands on 59 and 89: near true days
    assert ps.shifted([30], -31, true, 200, 2) == []  # day -1 before the first session
    assert ps.shifted([90], 100, true, 200, 2) == []  # day +20 past the last session


def test_weekday_draws_keep_year_weekday_and_distance() -> None:
    days = sessions(800)
    true = list(range(10, 780, 32))
    events = true[:-1]
    draws, short = ps.weekday_draws(events, days, true, 5, 7)
    assert short == 0 and len(draws) == 5
    tp = np.array(true)
    for dr in draws:
        assert len(dr) == len(events) and len(set(dr)) == len(dr)
        assert all(np.abs(tp - q).min() >= ps.NEAR_R for q in dr)
        want = sorted((days[p].year, days[p].weekday()) for p in events)
        got = sorted((days[q].year, days[q].weekday()) for q in dr)
        assert want == got
    again, _ = ps.weekday_draws(events, days, true, 5, 7)
    assert again == draws  # seeded


def test_rank_on_the_predicted_side() -> None:
    assert ps.rank_pred(-3.0, [-1.0, 0.0, 2.0], -1) == 1
    assert ps.rank_pred(-1.0, [-1.0, -2.0, 2.0, math.nan], -1) == 3
    assert ps.rank_pred(2.5, [3.0, 0.0], 1) == 2


def test_planted_drift_is_found_by_the_gate_statistic() -> None:
    """End to end on a synthetic curve: events whose 2-year jump is followed by a 20-year drift
    in the same direction give a negative t far past the shifted placebos."""
    rng = np.random.default_rng(3)
    days = sessions(3000)
    n = len(days)
    y2 = 3 + np.cumsum(0.03 * rng.standard_normal(n))
    dy20 = 0.03 * rng.standard_normal(n)
    events = list(range(40, n - 40, 33))
    for p in events:
        jump = 0.1 * rng.standard_normal()
        y2[p:] += jump
        dy20[p + 2 : p + 21] += jump / 19  # drift in the surprise's direction
    y20 = 4 + np.cumsum(dy20)
    cv = ps.Curve(days, np.full(n, 1.0), y2, y20, y20)
    d2 = np.full(n, np.nan)
    d2[1:] = np.diff(y2)
    c20 = ps.cumsum0(ps.excess_returns(days, y20, cv.y3m, 20))
    ds = ps.Design(cv, {d: i for i, d in enumerate(days)}, events, events, d2, d2, c20, c20, c20)
    b, t, _ = ps.stat(ds, events)
    assert b < 0 and t < -5
    ts = [ps.stat(ds, ps.shifted(events, k, events, n, 2))[1] for k in ps.SHIFTS]
    assert ps.rank_pred(t, ts, -1) == 1
