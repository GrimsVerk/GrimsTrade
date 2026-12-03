"""Offline tests for research/lib/wide44.py (W72 `storage-premium`)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide44 as w  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402


def test_month_ends_take_last_quote_and_blank_non_positive() -> None:
    daily = [(date(2020, 4, 20), -37.6), (date(2020, 4, 30), 18.8), (date(2020, 5, 29), -1.0)]
    me = w.month_ends(daily)
    assert me[mi(2020, 4)] == 18.8
    assert math.isnan(me[mi(2020, 5)])
    assert w.month_end_days(daily) == {mi(2020, 4): 30, mi(2020, 5): 29}


def test_futures_return_holds_contract_two_into_contract_one() -> None:
    f1 = {mi(2001, 1): 30.0, mi(2001, 2): 33.0, mi(2001, 3): math.nan}
    f2 = {mi(2001, 1): 31.0, mi(2001, 2): 34.0, mi(2001, 3): 35.0}
    r = w.futures_returns(f1, f2)
    assert set(r) == {mi(2001, 2)}  # Jan has no prior F2; Mar has no F1
    assert r[mi(2001, 2)] == 100 * (math.log(33.0) - math.log(31.0))
    q = w.basis(f1, f2)
    assert q[mi(2001, 1)] == math.log(31.0) - math.log(30.0)


def test_norm_dose_is_against_same_month_five_years() -> None:
    s = {m: 100.0 * (1.1 if m % 12 == 0 else 1.0) for m in range(mi(2000, 1), mi(2007, 1))}
    s[mi(2006, 3)] = 100.0 * math.e
    d = w.norm_dose(s)
    assert min(d) == mi(2005, 1)
    assert abs(d[mi(2006, 1)]) < 1e-12  # January high every year: seasonal, no dose
    assert abs(d[mi(2006, 3)] - 1.0) < 1e-12
    del s[mi(2002, 6)]
    assert mi(2006, 6) not in w.norm_dose(s) and mi(2007, 6) not in w.norm_dose(s)


def test_weekly_to_monthly_uses_last_week_ending_in_month() -> None:
    wk = [(date(2010, 1, 22), 1.0), (date(2010, 1, 29), 2.0), (date(2010, 2, 5), 3.0)]
    assert w.weekly_to_monthly(wk) == {mi(2010, 1): 2.0, mi(2010, 2): 3.0}
    assert w.lag({5: 1.0}, 1) == {6: 1.0}


def test_build_aligns_entry_controls_and_outcome() -> None:
    r = {m: float(m % 7) for m in range(100, 140)}
    spec = w.Spec(h=3, lags=3, first=115, last=137)
    rows = w.build(r, spec)
    y, c = rows[120]
    assert y == r[122] + r[123] + r[124]
    assert c["c1"] == r[121]
    assert c["c12"] == sum(r[u] for u in range(110, 122))
    assert c["rv"] == math.log(sum(r[u] ** 2 for u in range(110, 122)))
    assert max(rows) == 135  # 136 would need r(139 + 1)


def test_planted_negative_dose_is_found_and_ranked() -> None:
    rng = np.random.default_rng(0)
    n = 400
    d = {m: float(v) for m, v in zip(range(n), rng.normal(size=n), strict=True)}
    r = {m: float(rng.normal()) for m in range(n + 10)}
    for m in range(n):  # outcome months m+2..m+4 load on D(m)
        for i in (2, 3, 4):
            r[m + i] -= 0.6 * d[m] / 3
    spec = w.Spec(h=3, lags=3, first=120, last=n - 5)
    rows = w.build(r, spec)
    b, t, nn = w.fit(rows, d, spec)
    assert b < 0 and t < -4 and nn > 200
    ts = [w.fit(rows, d, spec, k)[1] for k in w.SHIFTS]
    assert w.neg_rank(t, ts) == 1
    assert w.passes_neg(b, t, 1, None) and not w.passes_neg(-b, -t, 1, None)
    assert not w.passes_neg(b, t, 3, None) and not w.passes_neg(b, t, 1, 3)


def test_common_month_end_uses_last_day_both_quoted() -> None:
    a = [(date(2000, 2, 28), 10.0), (date(2000, 2, 29), 11.0)]
    b = [(date(2000, 2, 28), 12.0)]
    fa, fb = w.month_ends_common(a, b)
    assert fa == {mi(2000, 2): 10.0} and fb == {mi(2000, 2): 12.0}
    assert w.month_ends(a)[mi(2000, 2)] == 11.0  # the gate's rule: each series' own last quote
