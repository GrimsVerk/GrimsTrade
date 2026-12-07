"""Offline tests of research/lib/tally2.py (pure functions on toy grids)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t2: Any = importlib.import_module("tally2")
pdk: Any = importlib.import_module("paneldksize1")


def toy(seed: int, nq: int = 40, nm: int = 4) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    grid = np.cumsum(rng.normal(size=(nq, nm)), axis=0)
    mask = np.ones((nq, nm), dtype=bool)
    mask[:6, 1] = False
    grid[~mask] = np.nan
    return grid, mask


def test_one_gate_equals_shared_phase() -> None:
    grid, mask = toy(1)
    a = t2.joint_phase(np.random.default_rng(5), [grid], [mask], [0], 7)[0]
    b = pdk.shared_phase(np.random.default_rng(5), grid, mask, 7)
    assert np.allclose(np.nan_to_num(a), np.nan_to_num(b), atol=1e-12)
    assert np.array_equal(np.isnan(a), np.isnan(b))


def test_identical_gates_get_identical_draws() -> None:
    grid, mask = toy(2)
    a, b = t2.joint_phase(np.random.default_rng(3), [grid, grid], [mask, mask], [0, 0], 5)
    assert np.allclose(np.nan_to_num(a), np.nan_to_num(b), atol=1e-12)


def test_offsets_and_cross_correlation_kept() -> None:
    rng = np.random.default_rng(4)
    nq = 120
    common = np.cumsum(rng.normal(size=(nq, 3)), axis=0) * 0.2
    g1 = common + rng.normal(size=(nq, 3)) * 0.3
    g2 = (common + rng.normal(size=(nq, 3)) * 0.3)[30:]  # starts 30 periods later
    m1, m2 = np.ones(g1.shape, dtype=bool), np.ones(g2.shape, dtype=bool)
    a, b = t2.joint_phase(np.random.default_rng(9), [g1, g2], [m1, m2], [0, 30], 200)
    assert a.shape == (nq, 3, 200) and b.shape == (nq - 30, 3, 200)
    real = t2.pair_corr(t2_dm(g1[30:]), t2_dm(g2))
    sim = np.mean([t2.pair_corr(a[30:, :, k], b[:, :, k]) for k in range(200)])
    indep = np.mean(
        [t2.pair_corr(a[30:, :, k], b[:, :, (k + 1) % 200]) for k in range(200)]
    )  # unpaired draws: no cross-dependence
    assert real > 0.3
    assert abs(sim - real) < 0.15
    assert abs(indep) < abs(sim) / 2


def t2_dm(x: np.ndarray) -> np.ndarray:
    out: np.ndarray = x - x.mean(axis=1, keepdims=True)
    return out


def test_rule_d_and_fine_grid() -> None:
    z = {
        "b": np.array([[-1.0, -1.0, 1.0]]),
        "t": np.array([[-3.0, -3.0, 3.0]]),
        "rS": np.array([[2, 3, 1]]),
        "rI": np.array([[1, 1, 1]]),
        "s95": np.array([[2.5, 2.5, 2.5]]),
    }
    assert t2.rule_d(z, 2).tolist() == [[True, False, False]]
    assert t2.rule_d(z, 3).tolist() == [[True, True, False]]
    f = t2.on_fine([1.0, 0.0], [0.0, 0.04])
    assert f[0] == 1.0 and f[-1] == 0.0 and abs(f[100] - 0.5) < 1e-12  # sqrt(0.01) / sqrt(0.04)
    assert t2.first_below(f, 0.5) == 0.0101
    assert math.isinf(t2.first_below(np.ones(401), 0.5))


def test_combine_readings() -> None:
    f5 = np.array([0.5, 0.2])
    po = {"W57": np.array([0.1, 0.9]), "W38": np.array([0.2, 0.5]), "W39": np.array([0.0, 0.6])}
    assert np.allclose(t2.combine(f5, po, "main"), [0.5 * 0.9 * 0.8, 0.2 * 0.1 * 0.5 * 0.4])
    assert np.allclose(t2.combine(f5, po, "S1"), [0.5 * 0.8, 0.1 * 0.5 * 0.4])
    assert np.allclose(t2.combine(f5, po, "S2"), [0.5 * 0.8, 0.1 * 0.4])


def test_readings_joint_vs_independent() -> None:
    n = 400
    rng = np.random.default_rng(0)
    u = rng.uniform(size=n)
    # two perfectly dependent designs passing together on 30% of draws at every r
    pj = {g: np.tile(u < 0.3, (len(t2.R2), 1)) for g in ("A", "B")}
    po = {k: np.zeros((len(t2.R1), 10), dtype=bool) for k in t2.OUTSIDE}
    rd = t2.readings(pj, po)
    assert np.allclose(rd["F5"], (u >= 0.3).mean())
    assert np.allclose(rd["F5_ind"], (u >= 0.3).mean() ** 2)


def test_stack_matches_and_fill_restores_partner() -> None:
    grid, mask = toy(3, nq=30, nm=2)
    g2 = grid.copy() * 2.0
    m2 = mask.copy()
    m2[:10] = False  # gate 2 starts 10 periods later
    g2[~m2] = np.nan
    z, dfd = t2.stack([grid, g2], [mask, m2], [0, 0])
    a = t2.joint_phase(np.random.default_rng(1), [grid, g2], [mask, m2], [0, 0], 3)
    b = t2.joint_phase(np.random.default_rng(1), [grid, g2], [mask, m2], [0, 0], 3, z)
    assert all(np.allclose(np.nan_to_num(x), np.nan_to_num(y)) for x, y in zip(a, b, strict=True))
    corr = np.array([[1.0, 1.0 - 1e-9], [1.0 - 1e-9, 1.0]])
    f = t2.fill_stack(z, dfd, [0, 0, 1, 1], ["A", "B", "A", "B"], corr)
    assert np.array_equal(f[dfd], z[dfd])  # defined cells unchanged
    # gate 2's market A, rows 6..9 (gate 1 defined there): prediction = partner scaled by SDs
    sd1 = z[dfd[:, 0], 0].std()
    sd2 = z[dfd[:, 2], 2].std()
    assert np.allclose(f[6:10, 2], z[6:10, 0] / sd1 * sd2, rtol=1e-6)
    # gate 1's market B rows 0..5 undefined and gate 2 undefined there too: stays zero
    assert np.all(f[:6, 1] == 0.0)


def test_calibrate_keeps_ratio() -> None:
    f5 = np.array([0.9, 0.3, 0.0])
    f5i = np.array([0.9, 0.1, 0.0])
    p = [np.array([0.0, 0.5, 1.0]), np.array([0.1, 0.5, 1.0])]
    out = t2.calibrate(f5, f5i, p)
    assert np.allclose(out, [0.9, min(0.25 * 3.0, 1.0), 0.0])
