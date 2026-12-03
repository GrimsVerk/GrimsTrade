"""Offline tests for research/lib/tprtgate1.py: the dose's cross-country demeaning with a
minimum count, the zero-curve excess return and its dating, the trim, and the gate's outcome
window relative to the shifted placebos."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import inflmemxc1 as ix  # type: ignore[import-not-found]  # noqa: E402
import tprtgate1 as g  # type: ignore[import-not-found]  # noqa: E402


def test_demean_needs_three_markets() -> None:
    x = {"A": {1: 1.0, 2: 1.0}, "B": {1: 2.0, 2: 3.0}, "C": {2: 5.0}, "D": {}}
    d = g.demean_min(x, ("A", "B", "C", "D"))
    assert 1 not in d["A"] and 1 not in d["B"]  # only two markets defined at month 1
    assert d["A"][2] == pytest.approx(1.0 - 3.0)
    assert d["C"][2] == pytest.approx(2.0)
    assert sum(d[c][2] for c in ("A", "B", "C")) == pytest.approx(0.0)
    # with fewer markets than the minimum, all of them are needed
    d2 = g.demean_min({"A": {1: 1.0, 2: 1.0}, "B": {2: 3.0}}, ("A", "B"))
    assert set(d2["A"]) == {2}


def test_zero_excess_flat_curve_earns_carry_only() -> None:
    run = [10, 11, 12]
    yd = {m: dict.fromkeys(range(1, 121), 6.0) for m in run}
    short = dict.fromkeys(run, 2.4)
    zx = g.zero_excess(run, yd, short)
    assert set(zx) == {11, 12}  # dated by the month the return is earned in
    # 120 * 6 - 119 * 6 - 2.4 = 3.6 (% a year) / 1200 * 100 = 0.3 % a month
    assert zx[11] == pytest.approx(0.3)


def test_trim_and_corr() -> None:
    assert g.trim({1: 4.9, 2: -5.1, 3: 0.0}) == {1: 4.9, 3: 0.0}
    a = {"A": {1: 1.0, 2: 2.0, 3: 3.0}}
    b = {"A": {1: 2.0, 2: 4.0, 3: 6.5}}
    r, n = g.corr_rows(a, b, [("A", 1), ("A", 2), ("A", 3), ("A", 4)])
    assert n == 3 and r > 0.99


def test_shifted_outcomes_end_before_the_gate_outcome() -> None:
    m = 1000
    first, _ = ix.window(m)
    assert first == m + 3
    for k in ix.SHIFTS:
        _, last_k = ix.window(m - k)
        assert last_k < first
