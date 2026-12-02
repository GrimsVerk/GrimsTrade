"""Offline tests for research/lib/w66capital1.py (source split and exact attribution)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import inflmemxc1 as ix  # type: ignore[import-not-found]  # noqa: E402
import w66capital1 as w  # type: ignore[import-not-found]  # noqa: E402


def test_shapley_parts_add_to_the_capital_return() -> None:
    for y0, dr, ds in ((5.0, 0.5, -0.2), (1.0, -0.3, -0.4), (0.5, 2.0, -1.5)):
        kr, ks = w.shapley_split(y0, dr, ds)
        assert abs(kr + ks - w.price_change(y0, dr + ds)) < 1e-12
    kr, ks = w.shapley_split(4.0, 0.4, 0.0)
    assert ks == 0.0 and kr < 0  # a pure short-rate move is all Kr; higher yield, a loss


def test_rate_spread_parts_match_carry_capital() -> None:
    ly = {"A": {0: 6.0, 1: 5.5, 2: 5.8}}
    sr = {"A": {0: 3.0, 1: 3.5, 2: 3.2}}
    ex = {"A": {1: 2.0, 2: -1.0}}
    _, cap = w.carry_capital(ex, ly, sr)
    kr, ks = w.rate_spread_parts({"A": {1: 0.0, 2: 0.0}}, ly, sr)
    assert set(kr["A"]) == {1, 2}
    kr1, ks1 = w.shapley_split(6.0, 0.5, -1.0)
    assert (kr["A"][1], ks["A"][1]) == (kr1, ks1)
    assert cap["A"][1] == 2.0 - 0.25


def test_fwl_attribution_is_exact() -> None:
    rng = np.random.default_rng(0)
    months = range(100, 160)
    dose = {c: {m: float(rng.normal()) for m in months} for c in ("A", "B", "C")}
    r = {c: {t: float(rng.normal()) for t in range(90, 200)} for c in dose}
    rows: list[tuple[str, int, float, float, float]] = []
    for c in dose:
        for m in months:
            y = ix.wsum(r[c], m + 3, m + 14)
            rows.append((c, m, y, float(rng.normal()), float(rng.normal())))
    b, _, _ = ix.fit(rows, dose)
    wts = w.fwl_weights(rows, dose)
    assert abs(sum(wts[(c, m)] * y for c, m, y, _, _ in rows) - b) < 1e-10
    con = w.attribute(wts, r, 3, 14)
    assert abs(sum(con.values()) - b) < 1e-10
    assert abs(w.by_years(con, 0, 20) - b) < 1e-10


def test_overlaps() -> None:
    m = w.mi(2020, 9)  # window 2020-12 .. 2021-11
    assert w.overlaps(m, 2021, 2021, 3, 14)
    assert w.overlaps(m, 2020, 2020, 3, 14)
    assert not w.overlaps(m, 2022, 2022, 3, 14)
