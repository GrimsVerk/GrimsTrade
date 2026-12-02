"""Offline tests for research/lib/inflmemxc1.py (W63 `inflation-memory` across countries)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import inflmemxc1 as x  # type: ignore[import-not-found]  # noqa: E402


def test_stale_rule_counts_exact_zero_changes_in_the_window() -> None:
    quarterly = {m: (0.01 if m % 3 == 0 else 0.0) for m in range(200)}
    assert abs(x.stale_share(quarterly, 199) - 80 / 120) < 1e-12
    monthly = {m: 0.002 for m in range(200)}
    assert x.stale_share(monthly, 199) == 0.0
    assert math.isnan(x.stale_share(monthly, 100))  # window starts before the data


def test_demean_and_relative_use_only_the_named_markets_present_at_each_month() -> None:
    v = {"A": {1: 1.0, 2: 4.0}, "B": {1: 3.0}, "C": {1: 5.0, 2: 0.0}, "Z": {1: 100.0}}
    d = x.demean(v, ["A", "B", "C"])
    assert d["A"][1] == -2.0 and d["B"][1] == 0.0 and d["C"][1] == 2.0
    assert d["A"][2] == 2.0 and d["C"][2] == -2.0
    assert "Z" not in d
    r = x.relative(v, ["A", "B", "C"])
    assert r["A"][1] == 1.0 - 4.0  # others B, C
    assert 2 not in r["A"]  # only one other market at month 2


def test_rows_start_the_outcome_three_months_after_the_dose_month() -> None:
    r = {"A": {t: float(t) for t in range(0, 200)}}
    dose = {"A": {100: 0.5}}
    rows = x.rows_for(r, dose, 0, 199)
    assert len(rows) == 1
    c, m, y, c12, c36 = rows[0]
    assert (c, m) == ("A", 100)
    assert y == sum(range(103, 115))  # m+3 .. m+14
    assert c12 == sum(range(90, 102))  # m-10 .. m+1
    assert c36 == sum(range(66, 102))  # m-34 .. m+1
    assert x.window(100) == (103, 114)
    short = {"A": {t: 1.0 for t in range(0, 114)}}  # m+14 missing
    assert x.rows_for(short, dose, 0, 199) == []


def test_fit_recovers_a_slope_with_country_dummies_and_drops_undefined_shifts() -> None:
    rng = np.random.default_rng(3)
    dose: dict[str, dict[int, float]] = {}
    rows = []
    for j, c in enumerate("ABCD"):
        dose[c] = {m: float(rng.standard_normal()) for m in range(300)}
        for m in range(100, 300):
            y = 10.0 * j + 2.0 * dose[c][m] + 0.1 * float(rng.standard_normal())
            rows.append((c, m, y, float(rng.standard_normal()), float(rng.standard_normal())))
    b, t, n = x.fit(rows, dose)
    assert abs(b - 2.0) < 0.05 and t > 20 and n == 800
    _, _, n_shift = x.fit(rows, dose, shift=150)
    assert n_shift == 4 * 150  # m - 150 >= 0 only for m >= 150
    extra = {c: {m: 0.0 for m in range(200, 300)} for c in "ABCD"}
    _, _, n_extra = x.fit(rows, dose, spec=x.FitSpec(extra=(extra,)))
    assert n_extra == 400


def test_rank_and_gate_follow_the_card() -> None:
    assert x.rank_high(2.5, [1.0, 3.0, math.nan]) == 2
    assert x.passes(0.1, 2.1, 2, 1)
    assert not x.passes(0.1, 2.1, 3, 1)
    assert not x.passes(0.1, 1.9, 1, 1)
    assert not x.passes(-0.1, 2.1, 1, 1)
    assert x.passes(0.1, 2.1, 1, None)


def test_fama_macbeth_matches_a_constant_cross_sectional_slope() -> None:
    dose = {c: {m: float(j + m % 3) for m in range(50)} for j, c in enumerate("ABCDEF")}
    rows = [(c, m, 3.0 * dose[c][m] + m, 0.0, 0.0) for c in "ABCDEF" for m in range(50)]
    b, _, n = x.fama_macbeth(rows, dose)
    assert abs(b - 3.0) < 1e-9 and n == 50
