"""Offline tests of research/lib/tally6.py (pure pieces)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t6: Any = importlib.import_module("tally6")


def test_skew_signs_and_symmetry() -> None:
    assert abs(t6.skew(np.array([-1.0, 0.0, 1.0]))) < 1e-12
    events = np.array([0.0] * 39 + [1.0])  # a sparse 0/1 dose is strongly right-skewed
    assert t6.skew(events) > 5
    assert t6.skew(-events) < -5
    assert math.isnan(t6.skew(np.array([1.0, 1.0, 1.0])))
    assert math.isnan(t6.skew(np.array([1.0, np.nan])))


def test_market_skews_use_the_mask() -> None:
    grid = np.array([[0.0, 5.0], [0.0, -1.0], [1.0, 0.0], [99.0, 1.0]])
    mask = np.array([[True, True], [True, True], [True, True], [False, True]])
    s = t6.market_skews(grid, mask)
    assert abs(s[0] - t6.skew(np.array([0.0, 0.0, 1.0]))) < 1e-12
    assert abs(s[1] - t6.skew(grid[:, 1])) < 1e-12


def test_paired_diff() -> None:
    a = np.array([True, True, False, False])
    b = np.array([True, False, False, False])
    d, se = t6.paired_diff(a, b)
    assert d == 0.25
    assert abs(se - math.sqrt(1 - 4 * 0.0625) / 4) < 1e-12
    assert t6.paired_diff(a, a) == (0.0, 0.0)


def test_rel() -> None:
    assert abs(t6.rel(1.1, 1.0) - 0.1) < 1e-12
    assert math.isnan(t6.rel(math.inf, 1.0))
    assert math.isnan(t6.rel(1.0, 0.0))


def test_leaves_and_compare_pick_the_headline_keys() -> None:
    rep: Any = importlib.import_module("tally6_report")
    stored = {"a": {"r95": 0.01, "F": [1, 2]}, "b": {"x": {"IR95": 0.3, "IR90": math.inf}}}
    new = {"a": {"r95": 0.012, "F": [3]}, "b": {"x": {"IR95": 0.3, "IR90": 0.5}}}
    assert dict(rep.leaves(stored)) == {"a/r95": 0.01, "b/x/IR95": 0.3, "b/x/IR90": math.inf}
    rows = {r["path"]: r for r in rep.compare(stored, stored, new)}
    assert abs(rows["a/r95"]["rel"] - 0.2) < 1e-12
    assert rows["b/x/IR95"]["rel"] == 0.0
    assert math.isnan(rows["b/x/IR90"]["rel"])
