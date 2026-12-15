"""held-rows-rebuild-3: BEA period dating, the W48 splice rule, row and dose comparison (offline)."""

from __future__ import annotations

import importlib
import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

hr = importlib.import_module("heldrebuild3")
mi = importlib.import_module("wide27").mi


def test_period_date_matches_the_p8_csv_dating() -> None:
    assert hr.period_date("1947") == date(1947, 1, 1)
    assert hr.period_date("1947Q1") == date(1947, 1, 1)
    assert hr.period_date("1947Q3") == date(1947, 7, 1)
    assert hr.period_date("1959M02") == date(1959, 2, 1)
    assert hr.dated({"2001": 2.0}, 1000.0) == {date(2001, 1, 1): 2000.0}


def test_splice_ratio_links_old_to_new_at_the_link_month() -> None:
    old = {mi(1996, 11): 90.0, mi(1996, 12): 99.0, mi(1997, 1): 100.0, mi(1997, 2): 101.0}
    new = {mi(1997, 1): 103.0, mi(1997, 2): 104.0}
    s = hr.splice(old, new, mi(1997, 1))
    assert s[mi(1997, 1)] == 103.0 and s[mi(1997, 2)] == 104.0  # new from the link on
    assert math.isclose(s[mi(1996, 12)], 99.0 * 1.03)  # old rescaled before it
    # growth inside the old piece is the old piece's own
    assert math.isclose(s[mi(1996, 12)] / s[mi(1996, 11)], 99.0 / 90.0)
    assert set(s) == {mi(1996, 11), mi(1996, 12), mi(1997, 1), mi(1997, 2)}


def test_compare_counts_rows_and_dose_differences() -> None:
    a = {1: 0.5, 2: 0.25, 3: 1.0}
    b = {1: 0.5, 2: 0.25 + 1e-9, 4: 2.0}
    c = hr.compare(a, b, [1, 2, 3], [1, 2, 4])
    assert (c["common"], c["only_open"], c["only_recorded"], c["dose_differ"]) == (2, 1, 1, 1)
    assert math.isclose(c["dose_max_abs_diff"], 1e-9, rel_tol=1e-6)


def test_card_lines_and_bar() -> None:
    assert hr.BAR == 1e-10
    assert hr.SPLICE_MAIN == (1997, 1)
    assert hr.STOCK_SCALE == 1000.0
    assert set(hr.LINES) == {"W96", "W97", "W102", "W48"}
    assert hr.CURED == ("W96",)
