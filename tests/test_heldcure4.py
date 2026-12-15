"""held-rows-cure-4: reading one line of a BEA section sheet, units and dating (made-up numbers)."""

from __future__ import annotations

import importlib
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

hc = importlib.import_module("heldcure4")

SHEET = [
    ("Table 9.9.9. Made-up table", None, None, None, None),
    ("[Millions of dollars]", None, None, None, None),
    (None, None, None, None, None),
    ("Line", None, None, "1950Q1", "1950Q2"),
    ("1", "    Total \\1\\", "AAA", 1234567, 1234568.0),
    ("2", "      Part", "BBB", ".....", 2001),
]


def test_line_series_reads_whole_millions_by_line_label_and_code() -> None:
    assert hc.line_series(SHEET, "1", "Total \\1\\", "AAA") == {
        "1950Q1": 1234567,
        "1950Q2": 1234568,
    }
    assert hc.line_series(SHEET, "2", "Part", "BBB") == {"1950Q2": 2001}  # '.....' skipped


def test_line_series_refuses_a_wrong_label_or_code_or_fraction() -> None:
    with pytest.raises(ValueError):
        hc.line_series(SHEET, "1", "Total \\1\\", "ZZZ")
    with pytest.raises(ValueError):
        hc.line_series(SHEET, "3", "Other", "CCC")
    bad = [*SHEET[:4], ("1", "Total \\1\\", "AAA", 1.5, 2)]
    with pytest.raises(ValueError):
        hc.line_series(bad, "1", "Total \\1\\", "AAA")


def test_millions_to_billions_equals_reading_three_decimal_billions() -> None:
    s = hc.scaled({"1950Q2": 1234567, "1951": 89}, hc.MILLIONS_TO_BILLIONS)
    assert s[date(1950, 4, 1)] == float("1234.567")
    assert s[date(1951, 1, 1)] == float("0.089")


def test_dose_diff_counts_and_rounds_to_three_significant_figures() -> None:
    a, b = {1: 0.5, 2: 0.25, 3: 1.0}, {1: 0.5, 2: 0.25 + 1.23456e-4, 3: 1.0}
    assert hc.dose_diff(a, b, [1, 2, 3]) == {"dose_differ": 1, "dose_max_abs_diff": 1.23e-4}
