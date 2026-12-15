"""held-rows-p8look-1: the diagnosis helpers on made-up numbers (offline, no cache)."""

from __future__ import annotations

import importlib
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

hp = importlib.import_module("heldp8look1")
classify, compare, decimals, parse_csv_text = (
    hp.classify,
    hp.compare,
    hp.decimals,
    hp.parse_csv_text,
)


def test_decimals_reads_the_written_places() -> None:
    assert decimals("1,234.50") == 2
    assert decimals("17") == 0
    assert decimals(" 3.125 ") == 3


def test_parse_csv_text_keeps_value_and_places_and_skips_blanks() -> None:
    text = "observation_date,X\n2000-01-01,1.250\n2001-01-01,.\n2002-01-01,7\n"
    got = parse_csv_text(text)
    assert got == {date(2000, 1, 1): (1.25, 3), date(2002, 1, 1): (7.0, 0)}


def _d(*vals: tuple[float, int]) -> dict[date, tuple[float, int]]:
    return {date(2000 + i, 1, 1): v for i, v in enumerate(vals)}


def test_finer_copy_within_half_unit_is_rounding() -> None:
    copy = _d((10.012, 3), (20.049, 3), (30.0, 3))
    bea = _d((10.0, 1), (20.0, 1), (30.0, 1))
    st = compare(copy, bea, sorted(copy))
    assert st["differ"] == 2 and st["beyond_half_unit"] == 0
    assert st["copy_rounded_equals_bea"] == 3
    assert classify(st) == "rounding"


def test_latest_years_beyond_rounding_are_flagged_with_dates() -> None:
    copy = _d((1000.0, 0), (2000.0, 0), (3100.0, 0))
    bea = _d((1.0, 1), (2.0, 1), (3.0, 1))  # billions; copy in millions
    st = compare(copy, bea, sorted(copy), scale=1000.0)
    assert st["beyond_half_unit"] == 1
    assert st["first_beyond"] == st["last_beyond"] == "2002-01-01"
    assert classify(st) == "beyond rounding"


def test_constant_ratio_is_scale_and_equal_is_identical() -> None:
    bea = _d((1.0, 1), (2.0, 1), (4.0, 1))
    copy = {k: (v * 1000.0, 0) for k, (v, _) in bea.items()}
    assert classify(compare(copy, bea, sorted(bea))) == "scale"
    assert classify(compare(bea, bea, sorted(bea))) == "identical"


def test_sig3_rounds_every_float_and_keeps_counts_and_text() -> None:
    res = {"max_abs_diff": 319069.0, "r": [0.9843335591955378, 1.0000002779666084],
           "n": 70, "first": "2021-01-01", "none": None, "zero": 0.0}  # fmt: skip
    got = hp.sig3(res)
    assert got == {"max_abs_diff": 319000.0, "r": [0.984, 1.0], "n": 70,
                   "first": "2021-01-01", "none": None, "zero": 0.0}  # fmt: skip
