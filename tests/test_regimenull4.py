"""Offline tests for research/lib/regimenull4.py (lane regime-null-4)."""

from __future__ import annotations

import importlib
import sys
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
r4: Any = importlib.import_module("regimenull4")
g6: Any = importlib.import_module("gatenull6")


def test_ls_break_finds_a_clean_step_and_respects_the_trim() -> None:
    x = np.r_[np.zeros(60), np.ones(40)][:, None]
    assert r4.ls_break(x)[0] == 60
    # a step inside the trimmed edge cannot be chosen: the break stays within 15%..85%
    y = np.r_[np.zeros(5), np.ones(95)][:, None]
    assert 15 <= r4.ls_break(y)[0] <= 85
    # columns are independent
    both = np.column_stack([x[:, 0], np.r_[np.zeros(30), np.ones(70)]])
    assert list(r4.ls_break(both)) == [60, 30]


def test_delta_matches_the_regime_flag() -> None:
    rng = np.random.default_rng(0)
    n = 120
    c = np.arange(n)
    dates = [date(2004 + i // 12, i % 12 + 1, 1) for i in range(n)]
    x = rng.standard_normal(n) + np.where(c >= 60, -1.0, 0.0)
    y = rng.standard_normal(n) + np.where(c >= 60, 0.5, 0.0)
    rf = g6.regime_flag(dates, x, y, -1)
    post = np.array([d >= date(2009, 1, 1) for d in dates])
    assert abs(r4.delta_cols(x[:, None], post)[0] - rf.delta_x) < 1e-12
    assert abs(r4.delta_cols(y[:, None], post)[0] - rf.delta_y) < 1e-12
    fl = r4.flag_mask(np.array([rf.delta_x]), np.array([rf.delta_y]), -1, c, 60)
    assert bool(fl[0]) == bool(rf.flag)


def test_step_rule_needs_size_location_and_both_sides() -> None:
    c = np.arange(1000, 1200)
    cut = 1100
    dx = np.array([-0.8, -0.8, -0.3, 0.9])
    brk = np.array([100, 150, 100, 76])  # c[brk] = 1100, 1150, 1100, 1076
    assert list(r4.step_mask(dx, brk, c, cut, 24)) == [True, False, False, True]
    # fewer than 24 rows before the cut: never a step
    assert not r4.step_mask(dx, brk, c, 1010, 24).any()


def test_fix_b_only_kills_and_only_when_step_and_flag() -> None:
    s = 6
    c = np.arange(2000, 2200)
    t = np.full(s, -3.0)
    r = {
        "t": t,
        "F0": np.zeros((s, 40)),
        "PH": np.zeros((s, 40)),
        "IA": np.zeros((s, 40)),
        "acf1": np.full(s, 0.95),
        "egap": np.zeros(s),
        "BP": np.zeros((s, 399)),
        # step & flag, flag only, step only (wrong side), none, step & flag, nothing
        "dx": np.array([-0.8, -0.3, 0.8, 0.0, -0.8, 0.1]),
        "dy": np.array([0.5, 0.5, 0.5, 0.5, 0.5, 0.0]),
        "brk": np.array([100, 100, 100, 100, 160, 100]),
    }
    m = r4.masks(r, -1, c, 2100, 24)
    assert m["SQ-both"].all()
    assert list(m["B"]) == [False, True, True, True, True, True]
    assert list(m["B-flag"]) == [False, False, True, True, False, True]
    assert (m["B"] <= m["SQ-both"]).all() and (m["K"] <= m["SQ-both"]).all()
    # TN passes (no null draw beyond -3), so K and K-step keep everything
    assert m["K"].all() and m["K-step"].all()


def test_verdict_prefers_b_on_a_tie_and_names_failures() -> None:
    ok = {"SQ-both": (9.0, 1.0), "K": (4.0, 1.0), "B": (5.0, 1.0)}
    size = {("D", "S"): ok}
    power = {"D": {"SQ-both": 30.0, "K": 26.0, "B": 27.0}}
    assert "(b) step-gated flag proposed" in r4.verdict(size, power)[-1]
    power2 = {"D": {"SQ-both": 30.0, "K": 29.5, "B": 26.0}}
    assert "(a) K proposed" in r4.verdict(size, power2)[-1]
    bad = {("D", "S"): {"SQ-both": (9.0, 1.0), "K": (4.0, 1.0), "B": (8.0, 1.0)}}
    power3 = {"D": {"SQ-both": 30.0, "K": 23.0, "B": 29.0}}
    out = r4.verdict(bad, power3)
    assert "no fix proposed" in out[-1]
    assert "D S b<0 8.0" in out[1] and "D -7.0" in out[0]
