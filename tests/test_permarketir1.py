"""Offline tests of lane per-market-ir-1's pure pieces (research/lib/permarketir1.py)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
pm: Any = importlib.import_module("permarketir1")


def _panel(n_m: int, n_t: int, common: float, seed: int = 0) -> tuple[np.ndarray, ...]:
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((n_t, n_m))
    f = rng.standard_normal((n_t, 1))
    e = math.sqrt(1 - common) * rng.standard_normal((n_t, n_m)) + math.sqrt(common) * f
    mk = np.tile(np.arange(n_m), n_t)
    p0 = np.repeat(np.arange(n_t), n_m)
    return x.ravel(), e.ravel(), mk, p0


def test_bartlett_matches_dk_formula() -> None:
    g = np.array([1.0, -2.0, 0.5, 3.0])
    lags = 2
    want = (
        (g * g).sum() + 2 * (2 / 3) * (g[1:] * g[:-1]).sum() + 2 * (1 / 3) * (g[2:] * g[:-2]).sum()
    )
    assert math.isclose(pm.bartlett_lrv(g, lags), want)


def test_independent_alike_markets_give_breadth_near_n() -> None:
    x, e, mk, p0 = _panel(9, 4000, 0.0)
    s = pm.scales(x, e, mk, p0, 0, 1.0)
    assert s["n_used"] == 9
    assert abs(s["B"] - 9) < 1.0


def test_common_noise_takes_breadth_away() -> None:
    x, e, mk, p0 = _panel(9, 4000, 0.0)
    _, e2, _, _ = _panel(9, 4000, 0.0, seed=1)
    # the same x e product in every market: perfectly dependent markets -> B near 1
    x1 = np.tile(x[:4000], 1)
    xa = np.repeat(x1, 9)
    ea = np.repeat(e2[:4000], 9)
    s = pm.scales(xa, ea, mk, p0, 0, 1.0)
    assert abs(s["B"] - 1) < 1e-9


def test_one_market_is_breadth_one_and_short_markets_left_out() -> None:
    x, e, mk, p0 = _panel(1, 50, 0.0)
    s = pm.scales(x, e, mk, p0, 1, 1.0)
    assert math.isclose(s["B"], 1.0)
    s2 = pm.scales(x[:5], e[:5], mk[:5], p0[:5], 0, 1.0)
    assert s2["n_used"] == 0 and math.isnan(s2["B"])


def test_weighting_and_floor() -> None:
    per = [
        {"years": 20.0, "scale": 1.0},
        {"years": 40.0, "scale": 2.0},
        {"years": 5.0, "scale": 9.0},
    ]
    b = pm.breadth(2.0, per)
    assert b["n_used"] == 2 and b["n_left_out"] == 1
    assert math.isclose(b["c"], math.sqrt((1 + 4) / 2) / 2)
    w = pm.breadth(2.0, per, weighted=True)
    assert math.isclose(w["c"], math.sqrt((20 * 1 + 40 * 4) / 60) / 2)


def test_r_equivalent_inverts_ir() -> None:
    for r in (0.001, 0.0047, 0.02):
        assert math.isclose(pm.r_eq(pm.ir_of_r(r)), r)
    assert pm.r_eq(math.inf) == math.inf
