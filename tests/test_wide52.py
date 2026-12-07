"""Offline tests for lane wide-52 (gates W84 `leverage-load`, W85 `crowding-load`)."""

from __future__ import annotations

import math
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide52 as w  # type: ignore[import-not-found]  # noqa: E402


def _ms(d: date, hour: int) -> int:
    return int(datetime(d.year, d.month, d.day, hour, tzinfo=UTC).timestamp() * 1000)


def test_week_index_runs_saturday_to_friday_and_maps_back_to_the_friday() -> None:
    fri = date(2024, 3, 8)
    assert w.wk(fri) == w.wk(fri - timedelta(days=6))  # the Saturday before
    assert w.wk(fri + timedelta(days=1)) == w.wk(fri) + 1
    assert w.wk_day(w.wk(fri)) == fri
    assert w.wk_day(w.wk(date(2024, 3, 5))) == fri  # a Tuesday report maps to its Friday


def test_funding_dose_uses_only_payments_up_to_the_friday_and_annualises() -> None:
    fri = date(2024, 3, 8)
    pays = []
    for j in range(-40, 10):
        d = fri + timedelta(days=j)
        for h in (0, 8, 16):
            # the card's open interval (f - 28 d, f + 1 d) at 00:00 UTC: day f-28 from 08:00 on,
            # through Friday's 16:00 payment (86 payments); a huge value outside it
            inside = -28 <= j <= 0 and not (j == -28 and h == 0)
            pays.append((_ms(d, h), 0.0001 if inside else 0.05))
    dose, cnt = w.funding_dose(pays, fri, fri)
    assert cnt[w.wk(fri)] == 86
    assert math.isclose(dose[w.wk(fri)], 0.0001 * 1095)


def test_coin_rows_outcome_starts_the_day_after_the_friday() -> None:
    fri = date(2024, 3, 8)
    cl = {fri + timedelta(days=j): 100.0 for j in range(-400, 40)}
    # a jump on the Friday itself must sit in the controls, not in the outcome
    for j in range(0, 40):
        cl[fri + timedelta(days=j)] = 110.0
    for j in range(1, 29):
        cl[fri + timedelta(days=j)] = 110.0 * (1.01 if j % 2 else 1.0)
    rows = w.coin_rows(cl, fri, fri)
    y, c = rows[w.wk(fri)]
    expected = 28 * math.log(1.01) ** 2
    assert math.isclose(y, math.log(expected), rel_tol=1e-9)
    assert math.isclose(c["c4"], math.log(1.1))


def test_cot_parse_skips_shutdown_dates_and_dose_is_abs_net_over_oi() -> None:
    def row(d: str, lg: str, sh: str, oi: str, code: str = w.GOLD) -> dict[str, str]:
        return {
            "CFTC Contract Market Code": code,
            "As of Date in Form YYMMDD": d,
            "Noncommercial Positions-Long (All)": lg,
            "Noncommercial Positions-Short (All)": sh,
            "Open Interest (All)": oi,
        }

    rows = [
        row("100105", "300", "100", "1000"),
        row("100112", "100", "300", "1000"),
        row("131008", "500", "0", "1000"),  # shutdown window: dropped
        row("100105", "1", "1", "1", code="097741"),  # another market
    ]
    cot = w.parse_cot(rows, w.GOLD, date(2025, 10, 31))
    assert sorted(cot) == [date(2010, 1, 5), date(2010, 1, 12)]
    a, s, when = w.cot_doses(cot)
    assert math.isclose(a[w.wk(date(2010, 1, 5))], 0.2)
    assert math.isclose(s[w.wk(date(2010, 1, 12))], -0.2)
    assert when[w.wk(date(2010, 1, 12))] == date(2010, 1, 12)


def test_gld_window_starts_a_week_after_the_report_and_needs_a_timely_exit() -> None:
    t = date(2010, 1, 5)
    days = [t + timedelta(days=j) for j in range(-400, 60) if (t + timedelta(days=j)).weekday() < 5]
    px = w.Px(days, [100.0 + 0.1 * i for i in range(len(days))])
    r = w.gld_window(px, t, 7, 35)
    assert r is not None
    a, b = px.idx_ge(t + timedelta(days=7)), px.idx_ge(t + timedelta(days=35))
    assert len(r) == b - a
    short = w.Px(days[: px.idx_ge(t + timedelta(days=30))], px.c)
    assert w.gld_window(short, t, 7, 35) is None


def test_positive_rank_and_pass_rule() -> None:
    assert w.pos_rank(2.5, [1.0, 3.0, float("nan")]) == 2
    assert w.passes_pos(0.1, 2.1, 1, 2)
    assert not w.passes_pos(0.1, 2.1, 3, 1)
    assert not w.passes_pos(0.1, 1.9, 1, 1)
    assert w.passes_pos(0.1, 2.1, 2, None)
