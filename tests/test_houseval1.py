"""Offline tests of house-value-1's pure functions (research/lib/houseval1.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import hhcredit1 as h  # type: ignore[import-not-found]  # noqa: E402
import houseval1 as hv  # type: ignore[import-not-found]  # noqa: E402


def test_gap_is_last_minus_trailing_mean_and_needs_the_full_window() -> None:
    s = {q: float(q) for q in range(100, 140)}
    assert hv.gap(s, 139) == pytest.approx(139 - 119.5)
    del s[101]
    assert hv.gap(s, 139) is None


def test_known_release_needs_label_lag_and_modified_date() -> None:
    def rel(name: str, mod: str) -> hv.Release:
        return hv.Release(name, hv.label_of(name), mod, {}, {})

    rels = [rel("hp1102", "2011-09-01"), rel("hp1103", "2012-01-15"), rel("hp2504", "2026-03-30")]
    assert hv.known(rels, h.qi(2011, 3)) is None  # label 2011Q2 > d - 2
    r = hv.known(rels, h.qi(2011, 4))
    assert r is not None and r.name == "hp1102"
    # hp1103 is old enough at 2012Q1 but dated after 2011-12-31: only from 2012Q1
    r = hv.known(rels, h.qi(2012, 1))
    assert r is not None and r.name == "hp1103"
    r = hv.known(rels, h.qi(2025, 3))  # hp2504's label is too late, and it is past the cutoff
    assert r is not None and r.name == "hp1103"


def test_sheet_series_reads_named_columns_by_period() -> None:
    rows = [
        ["note"],
        [" ", "Australia", "Austria?", "US", "Spain", "Aggregate"],
        ["1975:Q1", 50.0, 1.0, 40.0, None, 9.0],
        ["1975:Q2", 51.0, 1.0, 41.0, 30.0, 9.0],
        ["", None],
    ]
    s = hv.sheet_series(rows)
    assert s["AU"] == {h.qi(1975, 1): 50.0, h.qi(1975, 2): 51.0}
    assert s["ES"] == {h.qi(1975, 2): 30.0}
    assert "Aggregate" not in s and set(s) == {"AU", "US", "ES"}


def test_hp_gap_of_a_straight_line_is_zero_and_p2r_gap_sign() -> None:
    s = {q: 2.0 * q for q in range(0, 60)}
    g = hv.hp_gap(s, 59)
    assert g is not None and abs(g) < 1e-6
    assert hv.hp_gap(s, 20) is None  # too short
    # rent yield falls -> price-to-rent rises above its mean -> positive gap
    yd = {"X": {y: 0.05 - 0.001 * (y - 1900) for y in range(1900, 1915)}}
    out = hv.p2r_gap(yd)
    assert set(out["X"]) == set(range(1909, 1915)) and all(v > 0 for v in out["X"].values())


def test_latest_release_respects_the_train_cut() -> None:
    def rel(name: str, mod: str) -> hv.Release:
        return hv.Release(name, hv.label_of(name), mod, {}, {})

    rels = [rel("hp2501", "2025-07-10"), rel("hp2502", "2025-10-10"), rel("hp2504", "2026-04-10")]
    assert hv.latest_release(rels).name == "hp2502"
