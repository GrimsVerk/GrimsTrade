"""Offline tests of research/lib/powercalib1.py (synthetic power calibration; no data)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
pc: Any = importlib.import_module("powercalib1")


def test_formula_reproduces_a_card_number() -> None:
    # invest-rate-xc-1's card: N_eff 226, z 3.205 -> 0.83 at IR 0.30, 0.13 at IR 0.15
    assert pc.formula_power(0.30, 226, z=3.205) == pytest.approx(0.83, abs=0.006)
    assert pc.formula_power(0.15, 226, z=3.205) == pytest.approx(0.13, abs=0.006)
    assert pytest.approx(3.209, abs=0.001) == pc.Z
    assert pc.formula_n_eff(1585, 0.75, 125, 3.0) == pytest.approx(1585 * 0.25 / 1.75)
    assert pc.formula_n_eff(1000, 0.0, 20, 2.0) == pytest.approx(40.0)


def test_effective_markets_limits() -> None:
    assert pc.m_eff_mean_corr(10, 0.0) == pytest.approx(10.0)
    assert pc.m_eff_mean_corr(10, 1.0) == pytest.approx(1.0)
    assert pc.m_eff_mean_corr(10, -0.1) == pytest.approx(10.0)  # clipped
    assert pc.participation_ratio(np.eye(7)) == pytest.approx(7.0)
    assert pc.participation_ratio(np.ones((7, 7))) == pytest.approx(1.0)


def test_within_two_way_balanced_and_unbalanced() -> None:
    rng = np.random.default_rng(1)
    x = rng.standard_normal((12, 5, 3))
    mask = np.ones((12, 5), dtype=bool)
    w = pc.within(x, mask, "two-way")
    ref = (
        x
        - x.mean(axis=0, keepdims=True)
        - x.mean(axis=1, keepdims=True)
        + x.mean(axis=(0, 1), keepdims=True)
    )
    assert np.allclose(w, ref)
    mask[:3, 0] = False
    mask[8:, 4] = False
    w = pc.within(x, mask, "two-way")
    assert np.allclose(w[~mask], 0.0)
    # residual is orthogonal to every market and period dummy on the defined rows
    assert np.allclose(w.sum(axis=0), 0.0, atol=1e-9)
    assert np.allclose(w.sum(axis=1), 0.0, atol=1e-9)
    m = pc.within(x, mask, "market")
    assert np.allclose(m.sum(axis=0), 0.0, atol=1e-12)
    with pytest.raises(ValueError):
        pc.within(x, mask, "year")


def test_dk_matches_a_direct_loop() -> None:
    rng = np.random.default_rng(2)
    t_, m_, lags = 30, 6, 2
    z = rng.standard_normal((t_, m_, 1))
    y = 0.3 * z + rng.standard_normal((t_, m_, 1))
    b, t = pc.dk_bt(z, y, lags)
    zz, yy = z[:, :, 0], y[:, :, 0]
    bb = (zz * yy).sum() / (zz * zz).sum()
    g = [(zz[s] * (yy[s] - bb * zz[s])).sum() for s in range(t_)]
    v = sum(gi * gi for gi in g)
    for lag in range(1, lags + 1):
        v += 2 * (1 - lag / (lags + 1)) * sum(g[s] * g[s - lag] for s in range(lag, t_))
    assert b[0] == pytest.approx(bb)
    assert t[0] == pytest.approx(bb * (zz * zz).sum() / math.sqrt(v))


def test_pooled_acf_and_corr_on_synthetic_ar1() -> None:
    rng = np.random.default_rng(3)
    x = pc.ar1(rng, 4000, (4,), 0.7)
    mask = np.ones(x.shape, dtype=bool)
    assert pc.pooled_acf1(x, mask) == pytest.approx(0.7, abs=0.03)
    c = pc.corr_matrix(x, mask)
    assert np.allclose(np.diag(c), 1.0)
    assert np.nanmax(np.abs(c - np.eye(4))) < 0.1


def test_design_power_is_dose_only_and_sane() -> None:
    rng = np.random.default_rng(4)
    dose = pc.ar1(rng, 40, (10,), 0.5)
    dose[:5, 0] = np.nan  # a late starter
    kw: dict[str, Any] = {
        "ppy": 1,
        "lags": 2,
        "effects": "market",
        "draws": 200,
        "eg": 0.0,
        "irs": (0.0, 0.3),
    }
    out = pc.design_power(dose, **kw)
    again = pc.design_power(dose, **kw)
    assert out == again  # deterministic
    r0, r3 = out["rows"]
    assert r0["power_a"] < 0.05
    # independent noise: mean t near IR x sqrt(rows) (395 rows), whatever the dose's persistence
    assert r3["mean_t"] == pytest.approx(0.3 * math.sqrt(395), rel=0.15)
    assert r3["power_a"] > r0["power_a"]
    assert out["dose"]["rows"] == 395
    with pytest.raises(ValueError):
        pc.design_power(dose, ppy=1, lags=2, effects="market", irs=(0.3,), draws=10)


def test_design_power_with_shifts_and_slow_noise() -> None:
    rng = np.random.default_rng(5)
    dose = pc.ar1(rng, 50, (6,), 0.8)
    out = pc.design_power(dose, ppy=1, lags=2, effects="two-way", shifts=(5, 6, 7), rank_need=1,
                          irs=(0.0, 0.5), draws=100, w_slow=0.4, phi_slow=0.7)  # fmt: skip
    r0, r5 = out["rows"]
    assert 0.0 <= r0["power_b"] <= r5["power_b"] <= r5["power_a"] + 1.0
    assert r5["formula_f1"] == pytest.approx(pc.formula_power(0.5, out["n_eff_f1"]))
    assert r5["yardstick_ir"] > 0.5  # pooled scale exceeds the per-market IR on a panel


def test_design_power_null_critical_value() -> None:
    rng = np.random.default_rng(6)
    dose = pc.ar1(rng, 22, (30,), 0.3)
    out = pc.design_power(dose, ppy=1, lags=2, effects="two-way", irs=(0.0, 0.1), draws=100,
                          null_draws=3000)  # fmt: skip
    assert out["null_crit"] > 2.5
    r0, r1 = out["rows"]
    assert r1["power_a_null"] <= r1["power_a"] or out["null_crit"] < pc.Z


def test_run_cell_small() -> None:
    r = pc.run_cell(4, 0, draws=40, irs=(0.0, 0.3))
    assert r.shape == "S128" and r.draws == 40
    assert r.mean_t[1] > r.mean_t[0]
    assert 0.0 <= r.power_b[1] <= 1.0
    assert r.stats["m"] == 7
