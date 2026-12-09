"""Offline tests for lane gate-power-3's pure pieces (research/lib/gatepower3.py)."""

from __future__ import annotations

import importlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))

gp2: Any = importlib.import_module("gatepower2")
g3: Any = importlib.import_module("gatepower3")


def test_hc1_matches_the_gates_own_function() -> None:
    polsurp1: Any = importlib.import_module("polsurp1")

    rng = np.random.default_rng(1)
    x = rng.normal(size=80)
    z = rng.normal(size=(80, 2))
    y = 0.3 * x + rng.normal(size=80)
    b, t, _ = polsurp1.ols_hc1(y, x, z)
    xx = np.column_stack([np.ones(80), x, z])
    b2, t2 = g3.hc1_t(xx, y, 1)
    assert b2 == pytest.approx(b, abs=1e-12)
    assert t2 == pytest.approx(t, abs=1e-10)


def test_nw_shim_matches_spreadunseen() -> None:
    su: Any = importlib.import_module("spreadunseen1")

    rng = np.random.default_rng(2)
    x = np.column_stack([rng.normal(size=60), np.ones(60)])
    y = rng.normal(size=60)
    p = np.arange(60)
    assert g3.refit_fn("nw0")(x, y, p, 5, 0) == su.nw(y, x, p, 5)
    with pytest.raises(ValueError):
        g3.refit_fn("nw0")(x, y, p, 5, 1)


def _two_way(n_mk: int = 3, n_per: int = 6) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """W64's layout: dose, all period dummies (no constant), market dummies (first dropped)."""
    rng = np.random.default_rng(3)
    mk = np.repeat(np.arange(n_mk), n_per)
    per = np.tile(np.arange(2000, 2000 + n_per), n_mk)
    dose = rng.normal(size=len(mk))
    pdum = (per[:, None] == np.unique(per)[None, :]).astype(float)
    mdum = (mk[:, None] == np.arange(1, n_mk)[None, :]).astype(float)
    return np.column_stack([dose, pdum, mdum]), mk, per


def test_two_way_split_finds_markets_and_keeps_period_dummies() -> None:
    x, mk, per = _two_way()
    assert g3.SPLIT_ONE_WAY(x, 0, per) is None  # gate-power-2's split cannot hold it
    got = g3.split_two_way(x, 0, per)
    assert got is not None
    markets, ctrl = got
    assert np.array_equal(markets, mk)
    assert ctrl == [2, 3, 4, 5, 6]  # period dummies but the first; market dummies not controls


def test_two_way_split_falls_back_to_gate_power_2() -> None:
    x = np.column_stack([np.arange(10.0), np.ones(10)])
    a, b = g3.split_two_way(x, 0, np.arange(10)), gp2.split_columns(x, 0, np.arange(10))
    assert a is not None and b is not None
    assert np.array_equal(a[0], b[0]) and a[1] == b[1]
    assert g3.split_two_way(np.column_stack([np.arange(10.0)]), 0, np.arange(10)) is None


def test_ir_power_interpolates_and_stops_at_grid_end() -> None:
    main = [0.03, 0.2, 0.4, 0.7, 0.9]
    ir = [0.0, 0.1, 0.2, 0.3, 0.4]
    assert g3.ir_power(main, ir, 0.15) == pytest.approx(0.3)
    assert g3.ir_power(main, ir, 0.3) == pytest.approx(0.7)
    assert math.isnan(g3.ir_power(main, ir, 0.5))


def test_records_have_lane_t_side_and_captures() -> None:
    recs = json.loads((LIB.parent / "results" / "gate-power-3-records.json").read_text())
    assert "R106" in recs
    for gid, r in recs.items():
        assert r["sign"] in (-1, 1), gid
        assert isinstance(r["t"], float | int), gid
        assert r["tags"] and all("/" not in t for t in r["tags"]), gid


def test_section_lists_every_skipped_gate() -> None:
    row = {"gid": "R106", "lane": "money-growth-1", "n": 1095, "T": 88, "M": 15, "n_eff": 445.0,
           "K": 25, "need": 1, "main_rule": "b", "main": [0.03, 0.28, 0.52, 0.81, 0.98],
           "d": None, "bar_family": [0, 0, 0.19, 0, 0.88], "ir": [0, 0.16, 0.23, 0.33, 0.48],
           "r50": 0.0097, "r80": 0.0198, "class": "realistic", "stat": "DK / NW (shared fit)",
           "ir_power": {"0.15": 0.26, "0.3": 0.71, "0.5": math.nan},
           "record_note": "x"}  # fmt: skip
    md = g3.section_md([row], [("W121", "partisan-xc-1", "why")], [row])
    assert "| W121 | partisan-xc-1 | why |" in md
    assert "| R106 | 26.0 | 71.0 | - |" in md
    assert "/Users/" not in md and str(Path.home()) not in md


def test_size_flag_marks_oversized_classes_only() -> None:
    table = "| Gate | class |\n|---|---|\n| A | realistic |\n| B | moderate |"
    rows = [{"main": [0.287], "class": "realistic"}, {"main": [0.03], "class": "moderate"}]
    out = g3.size_flagged(table, rows).split("\n")
    assert out[2] == "| A | realistic (oversized: size 28.7%) |"
    assert out[3] == "| B | moderate |"
