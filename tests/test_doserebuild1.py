"""Offline tests for dose-rebuild-1: the dose comparison statistics and the RTDS vintages read as
P8-style vintage records (made-up values; no network, no real data)."""

from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import doserebuild1 as d  # type: ignore[import-not-found]  # noqa: E402
import macro  # type: ignore[import-not-found]  # noqa: E402


def mi(y: int, m: int) -> int:
    return y * 12 + m - 1


def test_match_stats_counts_coverage_and_largest_difference() -> None:
    a = {1: 1.0, 2: 2.0, 3: 3.0, 4: 4.0}
    b = {2: 2.0, 3: 3.5, 4: 4.0, 5: 5.0}
    s = d.match_stats(a, b)
    assert (s["both"], s["only_a"], s["only_b"]) == (3, 1, 1)
    assert s["maxabs"] == 0.5 and s["maxabs_at"] == 3 and s["n_diff"] == 1
    assert math.isclose(float(s["corr"]), 0.9607689228, rel_tol=1e-9)


def test_match_stats_identical_series() -> None:
    a = {m: float(m * m) for m in range(10)}
    s = d.match_stats(a, dict(a))
    assert s["maxabs"] == 0.0 and s["n_diff"] == 0 and math.isclose(float(s["corr"]), 1.0)


def test_parse_rtds_reads_vintage_columns_and_skips_missing() -> None:
    rows = [
        ["DATE", "PCPI98M11", "PCPI98M12", "other"],
        ["1998:09", 100.0, 100.0, 7.0],
        ["1998:10", 101.0, 101.5, 7.0],
        ["1998:11", "#N/A", 102.0, 7.0],
    ]
    v = d.parse_rtds(rows, "PCPI")
    assert sorted(v) == [mi(1998, 11), mi(1998, 12)]
    assert v[mi(1998, 11)] == {mi(1998, 9): 100.0, mi(1998, 10): 101.0}
    assert v[mi(1998, 12)][mi(1998, 11)] == 102.0


def test_rtds_records_give_the_vintage_current_mid_month() -> None:
    # two vintages of a monthly index; the second revises October and adds November
    vint = {
        mi(1998, 11): {mi(1997, m): 100.0 for m in range(10, 13)}
        | {mi(1998, m): 100.0 + m for m in range(1, 11)},
        mi(1998, 12): {mi(1997, m): 100.0 for m in range(10, 13)}
        | {mi(1998, m): 100.0 + m for m in range(1, 10)}
        | {mi(1998, 10): 111.0, mi(1998, 11): 112.0},
    }
    recs = macro.vintage_records("BLS CUSR0000SA0", raw=d.rtds_raw(vint))
    f = macro.vintage_feature(recs, macro.yoy)
    # end of November 1998: the November vintage (started the 15th), newest month October
    assert math.isclose(f.at(date(1998, 11, 30)), 100 * (110.0 / 100.0 - 1))
    # end of December 1998: the December vintage, newest month November
    assert math.isclose(f.at(date(1998, 12, 31)), 100 * (112.0 / 100.0 - 1))
