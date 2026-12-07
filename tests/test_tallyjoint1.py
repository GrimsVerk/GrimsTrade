"""Offline tests of research/lib/tallyjoint1.py (pure functions on toy grids)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
tj: Any = importlib.import_module("tallyjoint1")
t2: Any = importlib.import_module("tally2")
pdk: Any = importlib.import_module("paneldksize1")


def toy(seed: int, nq: int = 40, nm: int = 4) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    grid = np.cumsum(rng.normal(size=(nq, nm)), axis=0)
    mask = np.ones((nq, nm), dtype=bool)
    mask[:6, 1] = False
    grid[~mask] = np.nan
    return grid, mask


def same(a: np.ndarray, b: np.ndarray) -> bool:
    return bool(
        np.array_equal(np.isnan(a), np.isnan(b))
        and np.allclose(np.nan_to_num(a), np.nan_to_num(b), atol=1e-10)
    )


def test_phase_draw_equals_shared_phase() -> None:
    for nq, dm in ((40, True), (41, False)):
        grid, mask = toy(1, nq)
        th = tj.uniform_phases(np.random.default_rng(5), nq, 7)
        a = tj.phase_draw(grid, mask, th, dm)
        b = pdk.shared_phase(np.random.default_rng(5), grid, mask, 7, demeaned=dm)
        assert same(a, b)


def test_one_gate_on_the_union_span_equals_shared_phase() -> None:
    grid, mask = toy(2)
    th = tj.uniform_phases(np.random.default_rng(3), grid.shape[0], 6)
    z, _ = t2.stack([grid], [mask], [0])
    a = tj.j3(th, [grid], [mask], [0], z, [True])[0]
    b = pdk.shared_phase(np.random.default_rng(3), grid, mask, 6)
    assert same(a, b)


def test_union_span_gate_phase_is_union_phase_plus_fixed_offset() -> None:
    grid, mask = toy(3, 50)
    z = tj.own_z(grid, mask)
    zf = z.copy()
    zf[:6, 1] = 0.3 * z[:6, 0]  # a "filled" input differing from the gate's own on some cells
    th = tj.uniform_phases(np.random.default_rng(4), 50, 9)
    x = tj.union_series(zf, th)
    own = tj.own_phase(x, z)
    d = np.angle(np.exp(1j * (own - th)))[1:-1, 0, :]  # (nf - 2, draws)
    assert np.allclose(d, d[:, :1], atol=1e-9)
    assert np.ptp(th[1:-1, 0, :], axis=1).min() > 0.5  # the phases themselves vary


def test_shorter_gate_keeps_its_own_values_and_cross_correlation() -> None:
    rng = np.random.default_rng(7)
    nq = 160
    common = np.cumsum(rng.normal(size=(nq, 3)), axis=0) * 0.2
    g1 = common + rng.normal(size=(nq, 3)) * 0.3
    g2 = (common + rng.normal(size=(nq, 3)) * 0.3)[40:]
    m1, m2 = np.ones(g1.shape, dtype=bool), np.ones(g2.shape, dtype=bool)
    z, dfd = t2.stack([g1, g2], [m1, m2], [0, 40])
    real = t2.pair_corr(g1[40:] - g1[40:].mean(0), g2 - g2.mean(0))
    cg, cm = [0, 0, 0, 1, 1, 1], ["a", "b", "c", "a", "b", "c"]
    corr = np.array([[1.0, real], [real, 1.0]])
    zf = t2.fill_stack(z, dfd, cg, cm, corr)
    th = tj.uniform_phases(np.random.default_rng(8), nq, 200)
    a, b = tj.j3(th, [g1, g2], [m1, m2], [0, 40], zf, [False, False])
    assert b.shape == (nq - 40, 3, 200)
    for m in range(3):  # rank remap: each market keeps its own values
        assert np.allclose(np.sort(b[:, m, 0]), np.sort(g2[:, m]))
    sim = np.mean([t2.pair_corr(a[40:, :, k], b[:, :, k]) for k in range(200)])
    unpaired = np.mean([t2.pair_corr(a[40:, :, k], b[:, :, (k + 1) % 200]) for k in range(200)])
    assert real > 0.3
    assert sim > 0.5 * real
    assert abs(unpaired) < abs(sim) / 2


def test_smooth_phases_shape_and_ends() -> None:
    th = tj.smooth_phases(np.random.default_rng(1), 40, 5, 1.0)
    assert th.shape == (21, 1, 5)
    assert np.all(th[0] == 0) and np.all(th[-1] == 0)
    d1 = np.abs(np.angle(np.exp(1j * np.diff(th[1:-1, 0, :], axis=0)))).mean()
    u = tj.uniform_phases(np.random.default_rng(1), 40, 5)
    d0 = np.abs(np.angle(np.exp(1j * np.diff(u[1:-1, 0, :], axis=0)))).mean()
    assert d1 < d0  # neighbouring phases co-move


def test_marg_z_and_b_pass() -> None:
    assert tj.marg_z(0.5, 1000, 0.5, 1000) == 0.0
    assert tj.marg_z(0.6, 1000, 0.5, 1000) > 4
    ok, k, lim = tj.b_pass([0.1] * 47 + [2.5])
    assert ok and k == 1 and lim > 2
    assert not tj.b_pass([0.1] * 47 + [3.5])[0]
    assert not tj.b_pass([2.5] * 10 + [0.0] * 38)[0]


def test_curves_main_is_product() -> None:
    rng = np.random.default_rng(2)
    n = 300
    pq = {k: rng.random((len(tj.R2), n)) < 0.1 for k in tj.QUART}
    pj = {k: rng.random((len(tj.R2), n)) < 0.1 for k in tj.JST}
    po = {k: rng.random((len(tj.R1), n)) < 0.1 for k in ("W38", "W39", "W57")}
    po["W50"] = rng.random((len(tj.R2), n)) < 0.1
    cv = tj.curves(pq, pj, po)
    f5 = cv["the five alone, joint"]
    fj = cv["W38 / W39, joint"]
    q57 = 1 - t2.on_fine(po["W57"].mean(axis=1), tj.R1)
    assert np.allclose(cv["main"], f5 * fj * q57)
    assert np.all(cv["S1: W57 bounded with the five"] >= cv["main"] - 1e-12)
