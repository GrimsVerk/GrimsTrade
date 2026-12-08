"""Offline tests for lane wide-50 (gate W81 `capacity-drop`)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide50 as w  # type: ignore[import-not-found]  # noqa: E402
import wide50_fetch as wf  # type: ignore[import-not-found]  # noqa: E402


def _flat(first: int, last: int, level: float = 80.0) -> dict[int, float]:
    return {j: level for j in range(first, last + 1)}


def test_vintage_labels() -> None:
    assert w.vintage_month("CUM79M8") == w.mi(1979, 8)
    assert w.vintage_month("CUM03M12") == w.mi(2003, 12)
    assert w.vintage_month("CUM26M11") == w.mi(2026, 11)
    assert w.vintage_month("DATE") is None


def test_parse_vintages_skips_missing_cells() -> None:
    rows = [
        ["DATE", "CUM79M8", "CUM79M9"],
        ["1979:06", 85.5, 85.25],
        ["1979:07", 85.0, "#N/A"],
        ["1979:08", "#N/A", None],
        [],
    ]
    v = w.parse_vintages(rows)
    a, b = w.mi(1979, 8), w.mi(1979, 9)
    assert v[a] == {w.mi(1979, 6): 85.5, w.mi(1979, 7): 85.0}
    assert v[b] == {w.mi(1979, 6): 85.25}


def test_gap_is_the_level_against_its_past_norm() -> None:
    r = _flat(0, 119)
    r[120] = 83.0
    assert w.gap_at(r, 120) == 3.0
    assert w.gap_at(r, 119) is None  # needs 120 earlier months
    del r[50]
    assert w.gap_at(r, 120) is None  # every month of the norm must be present
    assert w.gap_at({**_flat(0, 59), 60: 78.5}, 60, win=60) == -1.5


def test_stale_vintages() -> None:
    r = _flat(0, 300)
    assert w.last_month(r, 300) == 300
    assert w.last_month(r, 302) == 300  # two months stale: still used
    assert w.last_month(r, 303) is None  # three months stale: dropped
    assert w.last_month({**r, 301: 1.0, 302: 1.0}, 300) == 300  # never past the row month


def test_each_row_reads_its_own_vintage() -> None:
    m = w.mi(1990, 6)
    calm = _flat(m - 130, m)
    revised = {**calm, m: 90.0, m + 1: 80.0}  # month m revised up a month later
    vint = {m + 1: calm, m + 2: revised}
    g, growth, lag = w.asknown(vint, m, m + 1)
    assert g[m] == 0.0 and lag[m] == 0  # row m never sees the revision
    assert math.isclose(g[m + 1], -10.0 / 120.0) and growth[m + 1] == 0.0


def test_months_before_the_first_vintage_come_from_the_base_vintage_cut_at_m() -> None:
    m = w.mi(1975, 3)
    assert w.vintage_for(m) == (w.BASE_V, False)
    assert w.vintage_for(w.mi(1979, 7)) == (w.FIRST_V, True)
    base = _flat(m - 130, m)
    base.update({j: 99.0 for j in range(m + 1, m + 40)})  # later months must not be read
    g, _, lag = w.asknown({w.BASE_V: base}, m, m)
    assert g == {m: 0.0} and lag == {m: 0}


def test_hinge_and_knots() -> None:
    g = {1: -2.0, 2: 0.5, 3: 3.0}
    assert w.hinge(g) == {1: 0.0, 2: 0.5, 3: 3.0}
    assert w.hinge(g, {2: 1.0, 3: 1.0}) == {2: 0.0, 3: 2.0}


def test_past_quantile_never_reads_the_month_itself_or_later() -> None:
    g = {m: float(m) for m in range(10)}
    q = w.past_quantile(g, 0.5, least=4)
    assert min(q) == 4 and q[4] == 1.5 and q[9] == 4.0
    g[9] = 1000.0
    assert w.past_quantile(g, 0.5, least=4)[9] == 4.0


def test_spells_end_after_twelve_months_at_zero() -> None:
    h = {m: 0.0 for m in range(60)}
    h.update({3: 1.0, 4: 2.0, 10: 0.5, 30: 1.0})
    assert w.spells(h, range(60)) == 2
    assert w.spells(h, range(20, 60)) == 1


def test_shifted_doses_are_clean_for_every_shift() -> None:
    for k in w.SHIFTS:
        for m in w.ROWS:
            assert w.own_outcome_end(m, k) <= m - 12  # placebo outcome ends before the gate's
            assert w.last_obs_read(m, k) <= m - 25  # read long before entry at the end of m+1
            assert m - k >= w.DOSE_FIRST  # inside the dose series
    assert w.shift_map({5: 1.0}, 25) == {30: 1.0}


def test_gate_rows_and_fetch_targets() -> None:
    assert w.ROWS[1] - w.ROWS[0] + 1 == 543
    assert w.ym(w.DOSE_FIRST) == "1970-12"
    assert wf.PHIL_URL.format(name=wf.PHIL_FILES[0]).endswith("/xlsx/cumMvMd.xlsx")
    assert wf.P8_IDS == ("G.17 CAPUTL.B00004.S", "G.17 CAPUTL.B50001.S")
