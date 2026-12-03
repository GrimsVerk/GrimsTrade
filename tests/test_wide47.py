"""Offline tests for research/lib/wide47.py (curve carry, clean offsets, outcome rows)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide47 as w  # type: ignore[import-not-found]  # noqa: E402

ONE = 1.0 / 12.0


def flat(y: float) -> dict[float, float]:
    return {n: y for n in (5.0 - ONE, 5.0, 10.0 - ONE, 10.0)}


def test_carry_equals_trade_when_the_curve_does_not_move() -> None:
    c0 = {5.0 - ONE: 2.9, 5.0: 3.0, 10.0 - ONE: 3.48, 10.0: 3.5}
    curve = {100: c0, 101: dict(c0)}
    sr = {100: 1.0, 101: 1.0}
    ca = w.carry(curve, "zero", 10.0, 5.0, sr)
    tr = w.zc.trade(curve, "zero", 10.0, 5.0, sr)
    assert abs(ca[100] - 12.0 * tr[101]) < 1e-9


def test_flat_curve_carry_is_the_cash_leg() -> None:
    # flat zero curve at y with short rate r: each zero earns y/12 (cont.), the trade
    # (R10 - rf) - 2 (R5 - rf) carries about -(y - r) a year
    curve = {7: flat(4.0)}
    ca = w.carry(curve, "zero", 10.0, 5.0, {7: 2.0})
    assert abs(ca[7] - (-(4.0 - 2.0))) < 0.01
    # par: coupon accrual only, h = duration ratio; with y = r the carry is ~0
    p = w.carry({7: {5.0: 3.0, 10.0: 3.0}}, "par", 10.0, 5.0, {7: 3.0})
    assert abs(p[7]) < 1e-6


def test_clean_offsets_for_every_gating_shift() -> None:
    assert all(w.clean_shift(k) for k in w.SHIFTS)
    assert not w.clean_shift(11)
    assert w.clean_shift(12)


def test_rows_gap_windows_and_controls() -> None:
    r = {"A": {t: float(t) for t in range(0, 100)}}
    d = {"A": {50: 1.0, 90: 2.0}}
    rows = w.rows_gap(r, d, 0, 99)
    assert len(rows) == 1  # m = 90 lacks outcome months
    c, m, y, c12, c36 = rows[0]
    assert (c, m) == ("A", 50)
    assert y == sum(range(52, 64))
    assert c12 == sum(range(40, 52))
    assert c36 == sum(range(16, 52))
    r1 = w.rows_gap(r, d, 0, 99, gap=1)
    assert r1[0][2] == sum(range(51, 63)) and r1[0][3] == sum(range(39, 51))


def test_slope_and_missing() -> None:
    s = w.slope({1: {5.0: 2.0, 10.0: 3.5}, 2: {5.0: 1.0}})
    assert s == {1: 1.5}
    assert w.carry({1: {5.0: 2.0}}, "zero", 10.0, 5.0, {1: 1.0}) == {}
    assert not math.isnan(w.carry({1: flat(1.0)}, "zero", 10.0, 5.0, {1: 1.0})[1])
