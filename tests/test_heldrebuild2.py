"""held-rows-rebuild-2: vintage coverage of a Dallas Fed sheet (synthetic grid, offline)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

coverage = importlib.import_module("heldrebuild2").coverage


def _to_ym(d: float) -> tuple[int, int]:
    n = int(d)
    return n // 100, n % 100


def test_coverage_spans_and_empty_rows() -> None:
    grid: list[list[object]] = [
        ["title", "", "", "", "", ""],
        ["", "", "", 196202.0, 199811.0, 199805.0],
        ["", 1.0, 1956.0, 4.0, 4.1, ""],
        ["", 3.0, 1998.0, "", 4.5, ""],
        ["", 4.0, 2007.0, "", "", ""],  # a row with no number in any vintage
    ]
    cov = coverage(grid, _to_ym)
    assert cov["vintages"] == 3
    assert cov["first_vintage"] == (1962, 2)
    assert cov["last_vintage"] == (1998, 11)
    assert cov["freq"] == "quarterly"
    assert cov["first_period"] == (1956, 1)
    assert cov["last_period"] == (1998, 3)


def test_coverage_without_data_rows() -> None:
    assert coverage([["a", "b", "c"], ["", "x", "y"]], _to_ym) == {"vintages": 0}
