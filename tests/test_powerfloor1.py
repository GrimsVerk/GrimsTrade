"""Offline tests of power-floor-1's pure pieces (research/lib/powerfloor1.py)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
pf: Any = importlib.import_module("powerfloor1")


def test_same_count_is_exact_in_draws() -> None:
    assert pf.same_count(0.304, 304 / 1000)
    assert not pf.same_count(0.304, 0.305)  # one draw in 1,000 apart: not equal
    assert pf.same_count(0.0, 0.0)


def test_spans_periods_two_way_and_market() -> None:
    p0 = np.repeat(np.arange(6), 3)  # 6 periods x 3 markets
    mk = np.tile(np.arange(3), 6)
    md = (mk[:, None] == np.arange(3)[None, :]).astype(float)
    pd = (p0[:, None] == np.arange(1, 6)[None, :]).astype(float)  # first period dropped
    q2, _ = np.linalg.qr(np.column_stack([md, pd]))
    q1, _ = np.linalg.qr(md)
    assert pf.spans_periods(q2, p0)
    assert not pf.spans_periods(q1, p0)


def test_grid_first_keeps_first_row_of_a_shared_cell() -> None:
    x0 = np.array([1.0, 2.0, 3.0, 9.0])
    p0 = np.array([0, 1, 2, 2])
    mk = np.array([0, 0, 1, 1])
    g, cells, gap = pf.grid_first(x0, p0, mk, 3, 2)
    assert cells == 3
    assert g[2, 1] == 3.0
    assert math.isnan(g[0, 1])
    assert gap == 6.0


def test_classify_r1() -> None:
    assert pf.classify_r1(0.5, 0.9) == "realistic"
    assert pf.classify_r1(0.2, 0.5) == "moderate"
    assert pf.classify_r1(0.2, 0.4) == "large only"
    assert pf.classify_r1(math.nan, math.nan) == "large only"


def _row(c_own: float, c_syn: float, low: float) -> dict[str, object]:
    d = {"0.15": low / 2, "0.3": low}
    return {"c_own": c_own, "c_syn": c_syn, "c_r1": max(c_own, c_syn),
            "a_low": d, "b_low": d, "c_low": d}  # fmt: skip


def test_aggregate_r1_counts_moves() -> None:
    rows = {"A": _row(3.0, 3.5, 0.8), "B": _row(4.0, 3.5, 0.1), "C": _row(3.1, 3.0, 0.6)}
    a = pf.aggregate_r1(rows)
    assert a["n"] == 3
    assert a["floor_binds"] == ["A"]
    assert a["moved_above_bar"] == ["A"]
    assert a["c_own_below_bar"] == ["A", "C"]
    assert a["c_r1_below_bar"] == ["C"]
    assert a["classes"] == {"realistic": 0, "moderate": 2, "large only": 1}
    assert a["ge70_at_0.3"]["c"] == 1
    assert a["0.3"]["c"]["median"] == 0.6
    assert math.isclose(a["0.3"]["c"]["expected"], 1.5)


def test_t_gap_compares_t_directly() -> None:
    a = np.array([1.0, np.nan, -2.0])
    assert pf.t_gap(a, a.copy()) == 0.0
    assert math.isclose(pf.t_gap(np.array([1.0, np.nan, -2.0]), np.array([1.0, np.nan, -2.2])),
                        0.2 / 2.2)  # fmt: skip
    assert pf.t_gap(np.array([1.0, 2.0]), np.array([1.0, np.nan])) == math.inf
