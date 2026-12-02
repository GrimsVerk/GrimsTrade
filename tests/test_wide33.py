"""wide-33 card A (W57 `deficit-premium`): parsing, dose, ranks and the revision comparison,
offline."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import wide33 as w  # type: ignore[import-not-found]  # noqa: E402


def test_parse_wb_reads_years_and_skips_nulls() -> None:
    text = json.dumps(
        [{"page": 1}, [{"date": "2001", "value": -1.5}, {"date": "2000", "value": None}]]
    )
    assert w.parse_wb(text) == {2001: -1.5}
    assert w.parse_wb(json.dumps([{"message": "x"}])) == {}


def test_own_past_dev_needs_all_five_past_years() -> None:
    ca = {"A": {y: float(y - 2000) for y in range(2000, 2007)}}
    del ca["A"][2001]
    x = w.own_past_dev(ca)
    assert list(x["A"]) == []  # 2005 and 2006 both need 2001
    full = {"A": {y: float(y - 2000) for y in range(2000, 2007)}}
    x = w.own_past_dev(full)
    assert sorted(x["A"]) == [2005, 2006]
    assert math.isclose(x["A"][2005], 5 - 2.0)  # mean of 0..4 is 2


def test_change_is_the_lagged_difference() -> None:
    assert w.change({"A": {1: 1.0, 4: 3.0, 5: 0.0}}, 3) == {"A": {4: 2.0}}


def test_rank_low_counts_more_negative_placebos() -> None:
    assert w.rank_low(-2.5, [-3.0, -1.0, math.nan, 0.5]) == 2
    assert w.passes(-1.0, -2.6, 1, 2)
    assert not w.passes(-1.0, -2.6, 2, 1)
    assert not w.passes(1.0, -2.6, 1, 1)


def test_compare_reports_differences_up_to_the_last_year() -> None:
    a = {"A": {1: 1.0, 2: 2.0, 3: 3.0, 9: 0.0}}
    b = {"A": {1: 1.5, 2: 2.0, 3: 3.0, 9: 9.0}}
    n, med, mx, r = w.compare(a, b, last=3)
    assert n == 3 and math.isclose(med, 0.0) and math.isclose(mx, 0.5) and r > 0.9


def test_parse_weo_rows_reads_one_subject() -> None:
    rows = [
        ["ISO", "WEO Subject Code", "1980", "1981"],
        ["AUS", "BCA_NGDPD", "-1.5", "n/a"],
        ["AUS", "NGDP", "1", "2"],
    ]
    assert w.parse_weo_rows(rows) == {"AUS": {1980: -1.5}}
