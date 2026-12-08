"""Offline tests for research/lib/polsurp2.py (lane policy-surprise-2, gate W109)."""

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
ps: Any = importlib.import_module("polsurp2")
p1: Any = importlib.import_module("polsurp1")


def sessions(n: int, first: date = date(2001, 1, 1)) -> list[date]:
    out: list[date] = []
    d = first
    while len(out) < n:
        if d.weekday() < 5:
            out.append(d)
        d += timedelta(days=1)
    return out


def test_excel_serial_dates() -> None:
    assert ps.excel_date(34369.0) == date(1994, 2, 4)
    assert ps.excel_date("2020-03-15") == date(2020, 3, 15)
    assert ps.excel_date(None) is None


def test_pc1_and_scale_recover_a_common_factor_with_the_yield_sign() -> None:
    rng = np.random.default_rng(1)
    f = rng.normal(size=300)
    m = np.column_stack([f * w + 0.1 * rng.normal(size=300) for w in (1.0, 2.0, 0.5, 1.5, 3.0)])
    pc, share = ps.pc1_scores(m)
    assert share > 0.9
    dy = 0.04 * f + 0.001 * rng.normal(size=300)
    dy[:5] = math.nan  # rows without a yield change drop out of the scale regression only
    s, _ = ps.scaled_surprise(pc, dy)
    assert np.isfinite(s).all() and len(s) == 300
    assert np.corrcoef(s, f)[0, 1] > 0.99  # sign fixed by the yield, whatever SVD's sign
    ok = np.isfinite(dy)
    slope = np.polyfit(s[ok], dy[ok], 1)[0]
    assert math.isclose(slope, 1.0, rel_tol=1e-9)  # one-for-one on the yield (mps.R)


def test_shifted_pairs_keep_the_event_link_and_w105_drop_rules() -> None:
    pos, true_pos = [10, 60, 110], [10, 60, 110, 160]
    out = ps.shifted_pairs(pos, 49, true_pos, 200, 2)
    # 10+49=59 is within 2 of 60 (dropped); 60+49=109 dropped; 110+49=159 dropped
    assert out == []
    out = ps.shifted_pairs(pos, 25, true_pos, 200, 2)
    assert out == [(35, 0), (85, 1), (135, 2)]
    out = ps.shifted_pairs(pos, 25, true_pos, 140, 2)  # day +20 of 135 past the end
    assert out == [(35, 0), (85, 1)]
    assert min(ps.SHIFTS) == 19 and len(ps.SHIFTS) == 40


def test_weekday_pairs_miss_the_events_own_window() -> None:
    days = sessions(1400)
    pos = [300, 600, 900]
    draws, short = ps.weekday_pairs(pos, days, pos, 10, 5)
    assert short == 0
    for dr in draws:
        assert [i for _, i in dr] == [0, 1, 2]
        for q, i in dr:
            p = pos[i]
            assert days[q].weekday() == days[p].weekday()
            assert days[q].year == days[p].year
            assert q <= p + ps.OWN_LO or q >= p + ps.OWN_HI
            assert min(abs(q - t) for t in pos) >= p1.NEAR_R


def test_stat_pairs_sees_a_planted_drift_and_not_a_carried_null() -> None:
    rng = np.random.default_rng(3)
    n = 4000
    pos = list(range(40, 3900, 40))
    x = rng.normal(size=len(pos))
    r = rng.normal(scale=0.3, size=n)
    for i, p in enumerate(pos):
        r[p + 2 : p + 21] -= 0.2 * x[i]  # drift against the surprise over days +2 .. +20
    c = p1.cumsum0(np.concatenate([[np.nan], r[1:]]))
    b, t, k = ps.stat_pairs([(p, i) for i, p in enumerate(pos)], x, c)
    assert k == len(pos) and b < 0 and t < -5
    _, t_far, _ = ps.stat_pairs([(p + 25, i) for i, p in enumerate(pos)], x, c)
    assert abs(t_far) < 3  # window after the drift: no link
