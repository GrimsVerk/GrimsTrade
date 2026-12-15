# ruff: noqa: E501  (long assertion lines)
"""Offline tests for r1-persistence-map-1's engine (research/lib/r1persist1.py) and the probe
options of shortrateuklong1.guard_power. Synthetic arrays only."""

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
rp: Any = importlib.import_module("r1persist1")
sr: Any = importlib.import_module("shortrateuklong1")


def _arrays(t: int = 240, s: int = 7, seed: int = 3) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    x = rp.ar1(rng, t, s, 0.9)
    e = rp.noise(rng, t, s, rp.CELLS[2])
    return x, e


def test_ar1_unit_variance_and_acf() -> None:
    rng = np.random.default_rng(0)
    x = rp.ar1(rng, 4000, 50, 0.8)
    assert abs(x.var() - 1) < 0.05
    a = (x[1:] * x[:-1]).mean() / (x * x).mean()
    assert abs(a - 0.8) < 0.02


def test_t_is_linear_in_beta_and_equals_dk_bt() -> None:
    x, e = _arrays()
    st = rp.draw_stats(x, e)
    mask = np.ones((x.shape[0], 1), dtype=bool)
    for j in range(x.shape[1]):
        betas = [0.0, 0.05, 0.3]
        _, ts = pc.calendars_bt(
            [x[:, j : j + 1, None]], [mask], e[:, j : j + 1, None], betas, "market", 12
        )
        for i, b in enumerate(betas):
            assert ts[i, 0, 0] == pytest.approx(st["t0"][j] + b * st["B"][j], rel=1e-9, abs=1e-9)


def _direct(x: np.ndarray, e: np.ndarray, beta: float) -> np.ndarray:
    d = x - x.mean(axis=0)
    d0 = d / np.sqrt((d * d).mean(axis=0))
    out: np.ndarray = d0 * (beta * d0 + e)
    return out


def test_sharpe_readings_match_direct_computation() -> None:
    x, e = _arrays()
    st = rp.draw_stats(x, e)
    beta = 0.3 / math.sqrt(12)
    p = _direct(x, e, beta)
    sii = p.mean(axis=0) / p.std(axis=0, ddof=1) * math.sqrt(12)
    np.testing.assert_allclose(rp.sharpe(st, "ii", beta), sii, rtol=1e-9)
    pa = p.reshape(20, 12, -1).sum(axis=1)
    siii = pa.mean(axis=0) / pa.std(axis=0, ddof=1)
    np.testing.assert_allclose(rp.sharpe(st, "iii", beta), siii, rtol=1e-9)
    pc_ = p - p.mean(axis=0)
    lrv = rp.bartlett_lrv(pc_, pc_)
    siv = p.mean(axis=0) / np.sqrt(lrv) * math.sqrt(12)
    np.testing.assert_allclose(rp.sharpe(st, "iv", beta), siv, rtol=1e-9)


def test_direct_sharpe_reading_matches_guard_definition() -> None:
    """Reading (ii) is shortrateuklong1.direct_sharpe's statistic: mean / SD(ddof 1) of d~ y x sqrt(12)."""
    x, e = _arrays(s=1)
    st = rp.draw_stats(x, e)
    p = _direct(x, e, 0.1)[:, 0]
    assert rp.sharpe(st, "ii", 0.1)[0] == pytest.approx(
        p.mean() / p.std(ddof=1) * math.sqrt(12), rel=1e-12
    )


def test_null_tests_shapes_and_t2() -> None:
    x, e = _arrays()
    st = rp.draw_stats(x, e)
    tests = rp.null_tests(st, 20)
    q = _direct(x, e, 0.0)
    t2 = q.mean(axis=0) / q.std(axis=0, ddof=1) * math.sqrt(240)
    np.testing.assert_allclose(tests["T2"], t2, rtol=1e-9)
    assert set(tests) == {"T1", "T2", "T3", "T4"}


def test_point_small_runs_and_gaussian_readings_agree() -> None:
    r = rp.point(0, 0, 100, null_draws=400, draws=400)
    assert set(r["power_bar"]) == set(rp.READINGS)
    # iid dose and iid noise: every reading's ratio is near 1
    for k in rp.READINGS:
        assert 0.8 < r["ratio"][k] < 1.2


def test_crossing_interpolates() -> None:
    rows = [
        {"cell": "c", "years": 1, "rho": a, "power_bar": {"ii": p}}
        for a, p in ((0.0, 0.9), (0.5, 0.8), (0.9, 0.6))
    ]
    (x,) = rp.crossing(rows, "c", 1, "ii")
    assert x == pytest.approx(0.7)


def test_guard_power_probe_defaults_unchanged() -> None:
    rng = np.random.default_rng(5)
    g = rp.ar1(rng, 120, 1, 0.7)
    cell = sr.CELLS[2]
    a = sr.guard_power(g, 12, "market", 12, 200, cell, draws=60, seed=11)
    b = sr.guard_power(
        g, 12, "market", 12, 200, cell, draws=60, seed=11, probe_draws=500, probe_seed=11
    )
    assert a == b
    c = sr.guard_power(
        g, 12, "market", 12, 200, cell, draws=60, seed=11, probe_draws=200, probe_seed=99
    )
    assert c["ratio_t"] != a["ratio_t"]
