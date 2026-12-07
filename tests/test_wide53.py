"""Offline tests for lane wide-53 (gates W86 `vol-seller-load`, W87 `basis-load`)."""

from __future__ import annotations

import math
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide53 as w  # type: ignore[import-not-found]  # noqa: E402


def _tff_row(code: str, d: str, lev_l: int, lev_s: int, oi: int) -> dict[str, str]:
    return {
        "CFTC_Contract_Market_Code": code,
        "Report_Date_as_YYYY-MM-DD": d,
        "Lev_Money_Positions_Long_All": str(lev_l),
        "Lev_Money_Positions_Short_All": str(lev_s),
        "Dealer_Positions_Long_All": "0",
        "Dealer_Positions_Short_All": "0",
        "Open_Interest_All": str(oi),
    }


def test_tff_dates_parse_in_both_formats_and_shutdown_or_late_reports_are_dropped() -> None:
    rows = [
        _tff_row(w.VIX, "2012-01-10", 10, 30, 100),
        _tff_row(w.VIX, "1/17/2012 12:00:00 AM", 10, 50, 100),
        _tff_row(w.VIX, "2013-10-08", 1, 2, 10),  # shutdown window
        _tff_row(w.VIX, "2025-11-04", 1, 2, 10),  # after the train cut
        _tff_row("999999", "2012-01-10", 1, 2, 10),  # other market
    ]
    pos = w.parse_tff(rows, (w.VIX,))
    assert sorted(pos[w.VIX]) == [date(2012, 1, 10), date(2012, 1, 17)]
    dose, when = w.net_share(pos, (w.VIX,))
    assert math.isclose(dose[w.wk(date(2012, 1, 10))], -0.2)
    assert math.isclose(dose[w.wk(date(2012, 1, 17))], -0.4)
    assert when[w.wk(date(2012, 1, 17))] == date(2012, 1, 17)


def test_basis_dose_sums_contracts_needs_the_core_and_is_positive_when_net_short() -> None:
    core = ("A", "B")
    pos = {
        "A": {date(2020, 3, 3): {"lev_l": 0, "lev_s": 30, "oi": 100}},
        "B": {
            date(2020, 3, 3): {"lev_l": 10, "lev_s": 20, "oi": 100},
            date(2020, 3, 10): {"lev_l": 0, "lev_s": 50, "oi": 100},
        },
        "U": {date(2020, 3, 3): {"lev_l": 0, "lev_s": 40, "oi": 200}},
    }
    dose, _ = w.net_share(pos, core, ("U",), sign=-1.0)
    assert set(dose) == {w.wk(date(2020, 3, 3))}  # 03-10 lacks core contract A
    assert math.isclose(dose[w.wk(date(2020, 3, 3))], (30 + 10 + 40) / 400)


def _px(start: date, n: int, f) -> w.Px:  # type: ignore[no-untyped-def]
    days = [start + timedelta(days=i) for i in range(n)]
    return w.Px(days, [f(i) for i in range(n)])


def test_outcome_window_starts_after_the_release_and_controls_use_only_bars_up_to_t() -> None:
    t = date(2021, 3, 2)
    start = t - timedelta(days=400)
    base = _px(start, 500, lambda i: math.exp(0.001 * i))
    # change everything after T + 7: the controls must not move
    bumped = w.Px(
        base.days,
        [
            c * (2.0 if d > t + timedelta(days=7) else 1.0)
            for d, c in zip(base.days, base.c, strict=True)
        ],
    )
    assert w.ctrl_at(base, t) == w.ctrl_at(bumped, t)
    r = w.window(base, t, 7, 35)
    assert r is not None and len(r) == 28
    assert math.isclose(sum(r), 0.028)
    rows = w.rows_for([base], {w.wk(t): t}, t, t)
    assert math.isclose(rows[w.wk(t)][0], 0.028)
    lv = w.rows_for([base], {w.wk(t): t}, t, t, kind="lnrv")
    assert math.isclose(lv[w.wk(t)][0], math.log(28 * 0.001**2))


def test_window_is_missing_when_the_exit_bar_is_too_late() -> None:
    t = date(2021, 3, 2)
    days = [t + timedelta(days=i) for i in (0, 8, 60)]
    px = w.Px(days, [1.0, 1.1, 1.2])
    assert w.window(px, t, 7, 35) is None


def test_rank_and_pass_rule() -> None:
    assert w.pos_rank(2.5, [3.0, 1.0, float("nan")]) == 2
    assert w.passes_pos(0.1, 2.1, 2, 1)
    assert not w.passes_pos(0.1, 2.1, 3, 1)
    assert not w.passes_pos(0.1, 2.1, 1, 3)
    assert w.passes_pos(0.1, 2.1, 1, None)
    assert not w.passes_pos(-0.1, 2.1, 1, 1)
