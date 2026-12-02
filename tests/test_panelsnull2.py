"""Offline tests for research/lib/panelsnull2.py (lane panel-snull-2)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
ps: Any = importlib.import_module("panelsnull2")
pdk: Any = importlib.import_module("paneldksize1")


def _dose(binary: bool = False) -> dict[str, dict[int, float]]:
    rng = np.random.default_rng(5)
    out: dict[str, dict[int, float]] = {}
    for c, (a, b) in {"AA": (10, 80), "BB": (20, 80), "CC": (10, 60), "DD": (5, 5)}.items():
        if binary:
            v = (rng.random(b - a) < 0.2).astype(float)
        else:
            v = rng.standard_normal(b - a).cumsum()
        out[c] = {p: float(x) for p, x in zip(range(a, b), v, strict=True)}
    out["DD"] = {}
    return out


def test_grid_roundtrip_keeps_periods_and_values() -> None:
    d = _dose()
    mk, p0, grid, mask = ps.dose_grid(d)
    assert mk == ["AA", "BB", "CC", "DD"] and p0 == 10 and grid.shape == (70, 4)
    back = ps.grid_doses(mk, p0, grid[:, :, None], mask)[0]
    assert back == d


def test_shared_phase_binary_dose_stays_binary_with_same_counts() -> None:
    d = _dose(binary=True)
    mk, p0, grid, mask = ps.dose_grid(d)
    x = pdk.shared_phase(np.random.default_rng(1), grid, mask, 7, demeaned=False)
    for dz in ps.grid_doses(mk, p0, x, mask):
        for c in mk:
            assert set(dz[c]) == set(d[c])
            assert sorted(dz[c].values()) == sorted(d[c].values())


def test_pooled_corr_is_one_for_the_real_dose_and_low_for_s() -> None:
    d = _dose()
    _, _, grid, mask = ps.dose_grid(d)
    assert abs(ps.pooled_corr(grid[:, :, None], grid, mask)[0] - 1.0) < 1e-12
    x = pdk.shared_phase(np.random.default_rng(2), grid, mask, 200, demeaned=False)
    c = ps.pooled_corr(x, grid, mask)
    assert c.shape == (200,) and abs(float(np.median(c))) < 0.3


def test_rates_without_family_equal_t_plus_shift() -> None:
    t = np.array([-2.5, -2.1, -1.0, 2.4, -3.0])
    b = np.sign(t)
    sh = np.array(
        [[-1.0, 0.0], [-2.2, -2.3], [0.0, 0.0], [0.0, 0.0], [-3.1, 0.0]]
    )  # ranks (b < 0): 1, 3, 1, 1, 2
    r = ps.rates(b, t, sh, None, 2, -1)
    assert r["t"] == 60.0  # -2.5, -2.1, -3.0
    assert r["shift"] == 40.0 and r["rule"] == 40.0  # -2.5 (1), -3.0 (2)
    su = np.array([[-3.0, -2.9], [0, 0], [0, 0], [0, 0], [0, 0]])  # rank 3 for row 0
    assert ps.rates(b, t, sh, su, 2, -1)["rule"] == 20.0
    assert ps.rates(b, t, sh, None, 2, +1)["t"] == 20.0


def test_rank_percentile_and_lines() -> None:
    assert ps.rank_beyond(-2.0, [-3.0, -1.0, float("nan")], -1) == 2
    assert ps.rank_beyond(2.0, [3.0, 4.0, 1.0], +1) == 3
    assert ps.percentile_below(0.0, np.array([-1.0, -0.5, 0.5, 1.0])) == 50.0
    assert ps.reading(9.9) == "near nominal"
    assert ps.reading(10.0) == "oversized" and ps.reading(20.0) == "badly oversized"
    assert abs(ps.mc_se(5.0, 1000) - 0.689) < 0.001
    assert ps.vs_line(6.4, 5.9, 1000) == "at the line"
    assert ps.vs_line(7.0, 5.9, 1000) == "over" and ps.vs_line(4.0, 5.9, 1000) == "under"
