"""Offline tests for lane turnover-xc-2 (synthetic data, no cache)."""

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import turnoverxc2 as tx  # type: ignore[import-not-found]  # noqa: E402


def test_pub_years_take_the_vintage_calendar_year() -> None:
    assert tx.pub_years({("A", 2000): "200204", ("A", 2001): "200212"}) == {
        ("A", 2000): 2002,
        ("A", 2001): 2002,
    }


def test_year_demeaning_uses_only_values_published_no_later() -> None:
    d = {"A": {2000: 1.0}, "B": {2000: 3.0}, "C": {2000: 11.0}}
    pub = {("A", 2000): 2001, ("B", 2000): 2001, ("C", 2000): 2002}
    out = tx.year_demean_asknown(d, pub)
    assert out["A"][2000] == -1.0  # mean of A, B (C published later)
    assert out["B"][2000] == 1.0
    assert out["C"][2000] == 11.0 - 5.0  # all three known by 2002


def _cov(
    markets: list[str], years: range, stocks: float = 50
) -> dict[str, dict[int, tuple[int, float]]]:
    return {m: {y: (12, stocks) for y in years} for m in markets}


def test_gate_keys_follow_the_card_timing() -> None:
    d = {"A": {1995: 0.1, 1996: 0.2, 2003: 0.3, 2004: 0.4, 2020: 0.5}}
    pub = {
        ("A", 1995): 1998,
        ("A", 1996): 1998,
        ("A", 2003): 2005,
        ("A", 2004): 2005,
        ("A", 2020): 2024,
    }
    keys = tx.gate_keys(d, pub, _cov(["A"], range(1990, 2026)))
    # 1995 excluded (before 1996); 2003 and 2004 both first published in 2005: keep 2004;
    # 2020 enters only R = 2025, outside train.
    assert keys == [("A", 1999, 1996), ("A", 2006, 2004)]


def test_gate_keys_need_thick_full_years() -> None:
    d = {"A": {2000: 0.1}, "B": {2000: 0.1}}
    pub = {("A", 2000): 2001, ("B", 2000): 2001}
    cov = _cov(["A", "B"], range(1995, 2010))
    cov["A"][2002] = (12, 9)  # thin market in R
    cov["B"][1999] = (11, 50)  # control year t - 1 incomplete
    assert tx.gate_keys(d, pub, cov) == []


def test_shifted_doses_must_be_published_before_the_return_year() -> None:
    keys = [("A", 2010, 2008)]
    dose = {"A": {2008: 1.0, 2001: 2.0}}
    ann = {"A": {y: (1.0, 4.0) for y in range(2000, 2012)}}
    assert len(tx.make_rows(keys, dose, ann, shift=7, pub={("A", 2001): 2009})) == 1
    assert tx.make_rows(keys, dose, ann, shift=7, pub={("A", 2001): 2010}) == []
    row = tx.make_rows(keys, dose, ann, scale=(0.5, 2.0))[0]
    assert row[3] == 0.25 and row[2] == 1.0 and math.isclose(row[4]["rv"], math.log(4.0))


def _rows(
    seed: int = 0, n_c: int = 8, n_y: int = 24
) -> list[tuple[str, int, float, float, dict[str, float]]]:
    rng = np.random.default_rng(seed)
    rows = []
    for c in range(n_c):
        for y in range(int(rng.integers(0, 6)), n_y):
            ctl = {k: float(rng.normal()) for k in tx.CTRL}
            rows.append((f"c{c}", 1999 + y, float(rng.normal()), float(rng.normal()), ctl))
    return rows


def test_fit_many_matches_fit_and_a_planted_negative_effect_is_found() -> None:
    rows = _rows(1)
    f = tx.fit(rows)
    assert abs(tx.fit_many(rows, np.array([[r[3]] for r in rows]))[0] - f.t) < 1e-9
    planted = [(r[0], r[1], r[2] - 2.0 * r[3], r[3], r[4]) for r in rows]
    g = tx.fit(planted)
    assert g.b < -1.0 and g.t < -2.0


def test_verdict_needs_every_condition() -> None:
    assert tx.verdict(-1.0, -3.0, 1, -2.0, 2.5)[0]
    assert not tx.verdict(-1.0, -3.0, 2, -2.0, 2.5)[0]  # rank must be 1 of 21
    assert not tx.verdict(-1.0, -3.0, 1, -2.0, 3.1)[0]  # |t| below the null's 95% |t|
    assert not tx.verdict(1.0, 3.0, 1, -2.0, 2.5)[0]
    assert tx.rank_low(-2.0, [-1.0, math.nan, -3.0]) == 2
