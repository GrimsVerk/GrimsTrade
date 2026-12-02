"""patent-gate-1 (W50 `patent-surge`): parsing, dose, rows, statistic and nulls, offline."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import patentgate1 as p  # type: ignore[import-not-found]  # noqa: E402

CSV = "observation_date,PATENT4NXXUTILITY\n1992-01-01,100\n1993-01-01,.\n1994-01-01,250\n"


def test_parse_fred_reads_years_and_skips_missing() -> None:
    assert p.parse_fred(CSV) == {1992: 100.0, 1994: 250.0}


def test_growth_needs_enough_patents_in_the_base_year() -> None:
    counts = {"A": {1992: 100.0, 1993: 120.0, 1994: 90.0}, "B": {1992: 99.0, 1993: 200.0}}
    g = p.growth(counts)
    assert sorted(g["A"]) == [1993, 1994]
    assert math.isclose(g["A"][1993], math.log(1.2))
    assert math.isclose(g["A"][1994], math.log(90 / 120))
    assert g["B"] == {}  # 99 < 100 in the base year
    g3 = p.growth({"A": {1990: 100.0, 1993: 200.0}}, lag=3)
    assert list(g3["A"]) == [1993] and math.isclose(g3["A"][1993], math.log(2.0))


def test_demean_subtracts_the_year_mean_of_the_defined_countries() -> None:
    d = p.demean({"A": {1: 0.3, 2: 0.1}, "B": {1: 0.1}})
    assert math.isclose(d["A"][1], 0.1) and math.isclose(d["B"][1], -0.1)
    assert d["A"][2] == 0.0  # only A in year 2


def _excess(n0: int, n1: int, val: float = 0.0) -> dict[int, float]:
    return {k: val for k in range(n0, n1 + 1)}


def test_rows_start_in_july_after_the_count_year_and_need_36_months_of_controls() -> None:
    spec = p.Spec(t0=2000, t1=2001)
    e = {"A": _excess(p.mi(1998, 7), p.mi(2002, 6), 0.01)}
    dose = {"A": {2000: 0.5, 2001: 0.2}}
    rows = p.base_rows(e, dose, spec)
    # t = 2000: outcome 2001-07 .. 2002-06, controls from 1998-07: complete
    # t = 2001: outcome would end 2003-06: missing
    assert [(r[0], r[1]) for r in rows] == [("A", 2000)]
    i, t, y, c12, c36 = rows[0]
    assert math.isclose(y, 0.12) and math.isclose(c12, 0.12) and math.isclose(c36, 0.36)
    assert p.entry(2000, p.Spec(entry_month=1, entry_year=2)) == p.mi(2002, 1)


def _panel(seed: int, slope: float) -> tuple[list[p.Row], p.Dose]:
    rng = np.random.default_rng(seed)
    dose: p.Dose = {}
    rows: list[p.Row] = []
    for c in "ABCDEFGH":
        dose[c] = {t: float(rng.normal()) for t in range(1990, 2021)}
        for t in range(1993, 2021):
            y = slope * dose[c][t] + float(rng.normal()) * 0.1
            rows.append((c, t, y, float(rng.normal()), float(rng.normal())))
    return rows, dose


def test_fit_finds_a_planted_slope_and_shift_drops_undefined_rows() -> None:
    rows, dose = _panel(1, 0.05)
    b, t, n = p.fit(rows, dose, p.Spec())
    assert n == 8 * 28 and math.isclose(b, 5.0, abs_tol=1.0) and t > 5
    b2, t2, n2 = p.fit(rows, dose, p.Spec(), shift=5)  # dose from 1990: rows t >= 1995
    assert n2 == 8 * 26 and abs(t2) < 4
    bf, tf, ny = p.fama_macbeth(rows, dose)
    assert ny == 28 and math.isclose(bf, 5.0, abs_tol=1.0) and tf > 5


def test_surrogates_keep_each_countrys_values_and_are_deterministic() -> None:
    _, dose = _panel(2, 0.0)
    s1 = p.surrogates(dose, m=3, seed=7)
    s2 = p.surrogates(dose, m=3, seed=7)
    assert s1 == s2
    for c in dose:
        assert sorted(s1[0][c].values()) == sorted(dose[c].values())
        assert s1[0][c] != dose[c]


def test_gate_rule_and_ranks() -> None:
    assert p.rank_high(2.5, [1.0, 3.0, math.nan]) == 2
    assert p.passes(1.0, 2.1, 1, 2)
    assert not p.passes(1.0, 2.1, 2, 1)  # shifted family needs rank 1 of 13
    assert not p.passes(1.0, 1.9, 1, 1)
    assert not p.passes(-1.0, 2.1, 1, 1)
    assert math.isclose(p.pooled_acf({"A": {1: 1.0, 2: -1.0, 3: 1.0, 4: -1.0}}, 1), -0.75)
