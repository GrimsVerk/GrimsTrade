"""Offline tests for research/lib/tpcountry1.py: the circular rotation, the shifted correlation
behind the clean-offset rule, and the max-over-countries shares."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import tpcountry1 as tc  # type: ignore[import-not-found]  # noqa: E402


def test_rotate_keeps_values_and_wraps() -> None:
    s = {10: 1.0, 11: 2.0, 12: 3.0, 13: 4.0}
    r = tc.rotate(s, 1)
    assert r == {10: 4.0, 11: 1.0, 12: 2.0, 13: 3.0}
    assert sorted(r.values()) == sorted(s.values())
    assert tc.rotate(s, 4) == s


def test_shift_rho_reads_the_earlier_month() -> None:
    a = {m: float(m % 2) for m in range(40)}
    rho1, n1 = tc.shift_rho(list(range(40)), a, a, 1)
    rho2, n2 = tc.shift_rho(list(range(40)), a, a, 2)
    assert math.isclose(rho1, -1.0) and n1 == 39
    assert math.isclose(rho2, 1.0) and n2 == 38
    assert not tc.is_clean(rho1, n1) and tc.is_clean(0.1, 200, 150)
    assert not tc.is_clean(0.1, 100, 150) and not tc.is_clean(math.nan, 200)


def test_max_shares_counts_top_and_second() -> None:
    t = np.array([[4.2, 3.5, 0.0, 1.0], [4.2, 1.0, 0.0, np.nan], [1.0, 2.0, 3.0, 4.0]])
    p1, p2 = tc.max_shares(t, 4.13, 3.40)
    assert math.isclose(p1, 2 / 3) and math.isclose(p2, 1 / 3)
    assert math.isclose(tc.share_ge([1.0, 2.0, math.nan, 3.0], 2.0), 2 / 3)
