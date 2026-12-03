"""Offline tests for research/lib/parcarry1.py (R76: par carry, grouped relative, data checks)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import parcarry1 as p  # type: ignore[import-not-found]  # noqa: E402


def test_par_carry_equals_par_trade_when_yields_do_not_move() -> None:
    c0 = {5.0: 3.0, 10.0: 3.8}
    curve = {200: c0, 201: dict(c0)}
    sr = {200: 1.5, 201: 1.5}
    ca = p.w47.carry(curve, "par", 10.0, 5.0, sr)
    tr = p.zc.trade(curve, "par", 10.0, 5.0, sr)
    assert abs(ca[200] - 12.0 * tr[201]) < 1e-9


def test_panel_is_the_four_par_countries_and_seeds_are_r76s() -> None:
    assert set(p.PANEL) == {"JP", "SE", "DE", "NO"}
    assert set(p.ZERO) == {"CA", "CH", "GB", "US"}
    assert p.SEED == 7678 and p.SEED_SP == 7679
    assert all(p.w47.clean_shift(k) for k in p.SHIFTS)


def test_grouped_never_mixes_groups() -> None:
    loc = {
        "a": {1: 1.0},
        "b": {1: 2.0},
        "c": {1: 3.0},
        "x": {1: 10.0},
        "y": {1: 20.0},
        "z": {1: 30.0},
    }
    rel, dose = p.grouped(loc, loc, (("a", "b", "c"), ("x", "y", "z")))
    assert rel["a"][1] == 1.0 - 2.5  # others in its own group only
    assert rel["x"][1] == 10.0 - 25.0
    assert dose["b"][1] == 0.0 and dose["y"][1] == 0.0


def test_winsorise_and_jumps() -> None:
    s = {m: 0.0 for m in range(200)}
    s[50] = 100.0
    assert p.jumps(s) == 1
    w = p.winsorise(s)
    assert max(w.values()) < 100.0
    assert p.jumps({1: 1.0}) == 0
