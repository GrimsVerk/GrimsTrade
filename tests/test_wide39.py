"""Offline tests for research/lib/wide39.py (W66 inflation uncertainty across countries)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import wide39 as w  # type: ignore[import-not-found]  # noqa: E402


def test_uncertainty_is_a_scale_and_persistence_is_not() -> None:
    rng = np.random.default_rng(1)
    e = rng.normal(0, 0.002, 400)
    x = np.zeros(400)
    for t in range(1, 400):
        x[t] = 0.5 * x[t - 1] + e[t]
    u1, u2 = w.ar_ln_sd(x), w.ar_ln_sd(3 * x + 0.01)
    assert abs((u2 - u1) - math.log(3)) < 1e-9  # tripling the shocks adds ln 3
    assert abs(u1 - math.log(0.002)) < 0.15  # close to the true shock SD


def test_rolling_uncertainty_uses_only_the_window_ending_at_m() -> None:
    rng = np.random.default_rng(2)
    ps = {m: float(v) for m, v in enumerate(rng.normal(0, 0.001, 300))}
    u = w.rolling_unc(ps, 120)
    assert min(u) == 119
    ps2 = dict(ps)
    ps2[250] = 5.0  # a later shock must not move earlier values
    u2 = w.rolling_unc(ps2, 120)
    assert all(u2[m] == u[m] for m in u if m < 250)
    assert u2[250] > u[250]


def test_twelve_month_forecast_error_is_zero_on_a_predictable_series() -> None:
    cpi = {m: math.exp(0.002 * m) for m in range(400)}  # constant inflation
    e = w.forecast_errors12(w.pi12(cpi), 120)
    assert e and all(abs(v) < 1e-8 for v in e.values())
    assert min(e) == 12 + 12 + 24 + 119  # pi12 from 12, s-12 >= 12, s >= t-24-119


def test_shared_phase_keeps_each_markets_values_and_shares_the_timing() -> None:
    rng = np.random.default_rng(3)
    g = rng.normal(size=(60, 3)).cumsum(axis=0)
    g[:, 1] = g[:, 0]  # two identical markets
    g[:10, 2] = np.nan  # a late starter
    mask = ~np.isnan(g)
    raw = w.shared_phase_raw(np.random.default_rng(4), g, mask, 5)
    assert raw.shape == (60, 3, 5)
    assert np.all(np.isnan(raw[:10, 2, :]))
    for k in range(5):
        for j in range(3):
            assert np.allclose(np.sort(raw[mask[:, j], j, k]), np.sort(g[mask[:, j], j]))
        assert np.allclose(raw[:, 0, k], raw[:, 1, k])  # one phase per frequency for all
        assert not np.allclose(raw[:, 0, k], g[:, 0])
    s = w.shared_phase(np.random.default_rng(4), g, mask, 5)
    assert np.allclose(np.nansum(s, axis=1), 0.0)


def test_grid_roundtrip_and_percentile() -> None:
    dose = {"A": {5: 1.0, 6: -1.0}, "B": {6: 2.0, 7: 0.5}}
    g, mask, cs, m0 = w.to_grid(dose)
    assert cs == ["A", "B"] and m0 == 5 and g.shape == (3, 2)
    back = w.grid_dose(g[:, :, None], mask, cs, m0, 0)
    assert back == dose
    assert abs(w.percentile(0.0, [-1.0, 1.0, math.nan, 0.0]) - 100 * 2 / 3) < 1e-9
