"""Offline tests of gate-power-5's pure pieces (research/lib/gatepower5.py), made-up numbers."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
g5: Any = importlib.import_module("gatepower5")


def _row(p30: float, grid_ok: bool = True) -> dict[str, Any]:
    return {"repro_ok": grid_ok, "a_low": {"0.3": p30}, "b_low": {"0.3": p30},
            "c_low": {"0.3": p30}, "grid": "coarse"}  # fmt: skip


def test_deciding_rows_takes_fine_figures_and_drops_failed_rows() -> None:
    rec: dict[str, Any] = {
        "rows": {"A": _row(0.4), "B": _row(0.1), "C": _row(0.9, grid_ok=False)},
        "fine": {"A": {"a_low": {"0.3": 0.05}, "b_low": {"0.3": 0.04}, "c_low": {"0.3": 0.03}}},
        "deciding_grid": {"A": "fine", "B": "coarse"},
    }
    out = g5.deciding_rows(rec)
    assert sorted(out) == ["A", "B"]
    assert out["A"]["c_low"]["0.3"] == 0.03 and out["A"]["grid"] == "fine"
    assert out["B"]["c_low"]["0.3"] == 0.1
    assert rec["rows"]["A"]["c_low"]["0.3"] == 0.4  # the record is not changed


def test_first_step_on_either_reading() -> None:
    assert not g5.first_step({"ir": [0.0, 0.2], "dir_ir": [0.0, 0.25]})
    assert g5.first_step({"ir": [0.0, 0.4], "dir_ir": [0.0, 0.25]})
    assert g5.first_step({"ir": [0.0, 0.2], "dir_ir": [0.0, 0.31]})
    assert not g5.first_step({"ir": [0.0, 0.2]})


def test_same_json_treats_nan_and_tuples_as_recorded() -> None:
    assert g5.same_json({"x": (1, 2), "y": math.nan}, {"x": [1, 2], "y": math.nan})
    assert not g5.same_json({"x": 0.1}, {"x": 0.1000001})


def test_printed_precision_decides_whether_summary_moves() -> None:
    h = {"median_0.3": 0.02004, "median_0.15": 0.0061, "expected_0.3": 4.2217}
    assert g5.printed(h) == ("2.0", "0.6", "4.2")
    moved = {**h, "expected_0.3": 4.26}
    assert g5.printed(moved) != g5.printed(h)
    same = {**h, "median_0.3": 0.0203, "expected_0.3": 4.24}
    assert g5.printed(same) == g5.printed(h)


def test_headline_reads_rule_c() -> None:
    agg = {"n": 75,
           "0.3": {"c": {"median": 0.02, "expected": 4.3, "ge50": 0}},
           "0.15": {"c": {"median": 0.006, "expected": 0.7, "ge50": 0}}}  # fmt: skip
    h = g5.headline(agg)
    assert h["n"] == 75 and h["median_0.3"] == 0.02 and h["expected_0.15"] == 0.7
