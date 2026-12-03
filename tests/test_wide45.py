"""Offline tests for research/lib/wide45.py (W73 `contraction-prevalence-monthly`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide45 as w  # type: ignore[import-not-found]  # noqa: E402
from wide25 import mi  # type: ignore[import-not-found]  # noqa: E402


def test_parse_vintages_monthly_columns() -> None:
    text = (
        "observation_date,X_20130603,X_20130630\n"
        "2012-01-01,5.0,5.1\n2012-02-01,.,5.2\n2013-01-01,6.0,\n"
    )
    v = w.parse_vintages(text)
    assert set(v) == {"2013-06-03", "2013-06-30"}
    assert v["2013-06-03"] == {mi(2012, 1): 5.0, mi(2013, 1): 6.0}
    assert v["2013-06-30"] == {mi(2012, 1): 5.1, mi(2012, 2): 5.2}


def test_flag_is_strict_and_needs_both_months() -> None:
    s = {mi(2000, 1): 5.0, mi(2001, 1): 5.0, mi(2001, 2): 5.1}
    assert w.flag(s, mi(2001, 1)) == 0.0  # equal: not rising
    assert w.flag(s, mi(2001, 2)) is None  # 2000-02 missing
    s[mi(2000, 2)] = 5.0
    assert w.flag(s, mi(2001, 2)) == 1.0


def test_asknown_regime_uses_the_vintage_of_month_end_and_lag_before() -> None:
    first = {k: float(k % 7) for k in range(mi(1990, 1), mi(2013, 4))}
    m_as = mi(2014, 3)
    vint = {
        w.month_end(m_as): {mi(2013, 1): 9.0, mi(2014, 1): 1.0},  # L = 2014-01: falling
        w.month_end(mi(2014, 4)): {mi(2013, 1): 1.0, mi(2013, 7): 2.0},  # L 9 months old: stale
    }
    f = w.flags_asknown(vint, first, mi(2000, 1), mi(2014, 4))
    assert f[m_as] == 0.0
    assert mi(2014, 4) not in f
    m = mi(2005, 6)  # fixed regime: L = m - 4, from the first vintage
    assert f[m] == (1.0 if first[m - 4] > first[m - 16] else 0.0)
    # no fixed-regime flag may read a month after the first vintage's last month
    assert all(k - 4 <= max(first) for k in f if k < w.ASKNOWN_FIRST)


def test_prevalence_is_a_share_with_a_minimum() -> None:
    fl = {"A": {1: 1.0, 2: 0.0}, "B": {1: 0.0, 2: 0.0}, "C": {2: 1.0}}
    b, n = w.prevalence(fl, 2)
    assert b == {1: 0.5, 2: 1 / 3} and n == {1: 2, 2: 3}
    b3, _ = w.prevalence(fl, 3)
    assert b3 == {2: 1 / 3}


def test_every_placebo_offset_is_clean_and_close_ones_are_not() -> None:
    assert all(w.clean_offset(k) for k in w.SHIFTS)
    assert not w.clean_offset(12)  # input windows touch
    assert not w.clean_offset(6)  # outcome windows overlap


def test_r73_outcomes_end_before_the_gate_can_start() -> None:
    # gate flags need L - 12 >= 1983-01 (first month of the 8 European series), L = m - 4
    first_gate_m = mi(1983, 1) + 12 + w.LAG
    assert first_gate_m + 1 > w.R73_LAST + w.H


def test_fit_recovers_a_common_dose_and_shift_uses_the_same_path() -> None:
    rng = np.random.default_rng(1)
    months = range(mi(1900, 1), mi(2000, 1))
    b = {m: float(rng.normal()) for m in months}
    e = {}
    for i in ("X", "Y", "Z"):
        e[i] = {m: 0.0 for m in range(mi(1895, 1), mi(2002, 1))}
    # b(m) moves month m+1 only; the twelve-month outcome also holds b(m+1..m+11) (noise)
    for i in e:
        for m in months:
            e[i][m + 1] += 0.01 * b[m] + 0.001 * float(rng.normal())
    dose = w.common(b, ("X", "Y", "Z"))
    spec = w.Spec(m0=mi(1903, 1), m1=mi(1998, 12), controls=False)
    rows = w.base_rows(e, dose, spec)
    bt, t, n = w.fit(rows, dose, spec)
    assert n == 3 * len(range(mi(1903, 1), mi(1998, 12) + 1))
    assert abs(bt - 1.0) < 0.35 and t > 4
    bk, tk, nk = w.fit(rows, dose, spec, 24)
    assert nk == n and abs(tk) < 4  # an earlier, unrelated dose month


def test_surrogates_keep_values_and_s_draws_are_common() -> None:
    months = list(range(100, 300))
    b = {m: math.sin(m / 9.0) + 0.1 * (m % 5) for m in months}
    s = w.iaaft_doses(b, months, 3, 7)
    assert len(s) == 3 and sorted(s[0].values()) == sorted(b.values())
    x = w.s_doses(b, months, 4, 8)
    assert x.shape == (200, 4)
    assert np.allclose(np.sort(x[:, 0]), np.sort(list(b.values())))  # not demeaned by period


def test_rank_and_pass_rule() -> None:
    assert w.rank_high(2.5, [1.0, 3.0, math.nan]) == 2
    assert w.passes(1.0, 2.6, 1, 2, 2.5)
    assert not w.passes(1.0, 2.4, 1, 2, 2.5)  # under the S 95% |t|
    assert not w.passes(1.0, 2.6, 3, None, 2.5)
    assert w.passes(1.0, 2.6, 2, None, 2.5)  # IAAFT shown only
    assert not w.passes(-1.0, 2.6, 1, 1, 2.0)


def test_filled_grid_carries_forward_and_fits_keep_defined_months() -> None:
    b = {1: 0.2, 2: 0.4, 5: 0.6, 6: 0.1, 9: 0.9}
    f, ms = w.filled(b, 2, 6)
    assert ms == [2, 3, 4, 5, 6] and f == {2: 0.4, 3: 0.4, 4: 0.4, 5: 0.6, 6: 0.1}
    assert w.only(f, b) == {2: 0.4, 5: 0.6, 6: 0.1}
