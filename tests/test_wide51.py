"""Offline tests for lane wide-51 (gates W82 `serial-test-exit`, W83 `slow-variance-load`)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide51 as w  # type: ignore[import-not-found]  # noqa: E402
from wide28 import Spec  # type: ignore[import-not-found]  # noqa: E402


def _obs(d: str, v: str, s: str, e: str = "9999-12-31") -> dict[str, str]:
    return {"date": d, "value": v, "realtime_start": s, "realtime_end": e}


def test_asof_reads_the_value_known_that_day_and_never_a_later_revision() -> None:
    v = w.parse_vint(
        {
            "observations": [
                _obs("2000-01-01", "4.0", "2000-02-04", "2000-03-02"),
                _obs("2000-01-01", "4.1", "2000-03-03"),
                _obs("2000-02-01", "4.2", "2000-03-03"),
                _obs("2000-03-01", ".", "2000-04-07"),
            ]
        }
    )
    jan, feb = w.mi(2000, 1), w.mi(2000, 2)
    assert w.Vint.asof(v, date(2000, 2, 3)) == {}
    assert v.asof(date(2000, 2, 29)) == {jan: 4.0}
    assert v.asof(date(2000, 3, 31)) == {jan: 4.1, feb: 4.2}
    assert v.first_day() == date(2000, 2, 4)
    assert v.latest() == {jan: 4.1, feb: 4.2}


def test_gap_and_growth() -> None:
    r = {m: float(m) for m in range(30)}
    assert math.isclose(w.gap12(r, 20) or 0.0, 5.5)  # 20 minus the mean of 9..20
    assert w.gap12(r, 5) is None
    lv = {m: math.exp(0.01 * m) for m in range(30)}
    assert math.isclose(w.growth12(lv, 20) or 0.0, 12.0)
    assert math.isclose(w.gap12(lv, 20, log=True) or 0.0, 5.5)


def test_last_obs_drops_stale_vintages() -> None:
    r = {1: 1.0, 2: 1.0}
    assert w.last_obs(r, 2) == 2
    assert w.last_obs(r, 3) == 2
    assert w.last_obs(r, 4) is None


def test_asknown_dose_uses_first_vintage_before_it_exists_and_vintage_after() -> None:
    obs = [
        _obs(f"{1990 + i // 12}-{i % 12 + 1:02d}-01", str(float(i)), "1992-01-10")
        for i in range(24)
    ]
    obs.append(_obs("1992-01-01", "100.0", "1992-02-07"))
    v = w.parse_vint({"observations": obs})
    d, lag, pre = w.asknown_dose(v, w.mi(1990, 12), w.mi(1992, 1), w.gap12)
    # months whose next month-end is before 1992-01-10: first vintage, L = m
    assert pre == 12  # 1990-12 .. 1991-11
    assert math.isclose(d[w.mi(1991, 6)], 5.5)
    # 1991-12 read at 1992-01-31: last observed month 1991-12
    assert lag[w.mi(1991, 12)] == 0
    # 1992-01 read at 1992-02-29 includes the new value
    assert lag[w.mi(1992, 1)] == 0
    assert d[w.mi(1992, 1)] > 50


def test_trend_out_is_the_sign_of_the_compounded_total_return() -> None:
    mkt = {m: 1.0 for m in range(30)}
    rf = {m: 0.0 for m in range(30)}
    assert w.trend_out(mkt, rf, 15) == 0
    for m in range(5, 17):
        mkt[m] = -1.0
    assert w.trend_out(mkt, rf, 15) == 1
    assert w.trend_out(mkt, rf, 29) is None
    assert w.spells([3, 4, 5, 9, 10, 20]) == 3


def test_build_var_outcome_and_controls() -> None:
    mkt = {m: 0.5 for m in range(40)}
    daily = {m: [1.0, 1.0] if m < 25 else [2.0, 2.0] for m in range(40)}
    rows = w.build_var(mkt, daily, Spec(h=3, lags=3, first=22, last=22))
    y, c = rows[22]
    assert math.isclose(y, math.log(18.0))  # months 24 .. 26: 1 + 1, 4 + 4, 4 + 4
    assert math.isclose(c["rv"], math.log(6.0))
    assert math.isclose(c["rv12"], math.log(24.0))
    assert math.isclose(c["c12"], 6.0)


def test_negative_rank_and_pass_rule() -> None:
    assert w.neg_rank(-3.0, [-2.0, 0.0, math.nan]) == 1
    assert w.neg_rank(-1.0, [-2.0, 0.0]) == 2
    assert w.passes_neg(-1.0, -2.5, 1, 2)
    assert not w.passes_neg(-1.0, -2.5, 3, None)
    assert not w.passes_neg(1.0, -2.5, 1, None)
