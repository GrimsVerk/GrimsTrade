"""Offline tests of research/lib/tallyjoint2_indep.py: the independent statistic, the sign
convention on synthetic panels with a known answer, and the tally pieces."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
ind: Any = importlib.import_module("tallyjoint2_indep")
gp: Any = importlib.import_module("gatepower")


def synth_gate(rng: np.random.Generator, slope: float, n_m: int = 8, n_y: int = 40) -> Any:
    """A panel with a known slope of y(i, t + 1) on the dose D(i, t): y = slope D + noise."""
    grid = rng.normal(size=(n_y, n_m))
    mask = np.ones_like(grid, dtype=bool)
    ci, t, t1, y, ctrl = [], [], [], [], []
    for m in range(n_m):
        for yr in range(3, n_y):  # dose year yr (grid row), outcome year yr + 1
            ci.append(m)
            t.append(yr)
            t1.append(yr + 1)
            c = rng.normal(size=2)
            ctrl.append(c)
            y.append(slope * grid[yr, m] + 0.3 * c[0] + rng.normal())
    return ind.Gate(countries=[f"m{m}" for m in range(n_m)], y0=0, grid=grid, mask=mask,
                    ci=np.array(ci), t=np.array(t), t1=np.array(t1), y=np.array(y),
                    ctrl=np.array(ctrl), rows=[], dpanel={}, dose={})  # fmt: skip


def fit0(g: Any, y: np.ndarray, dz: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    s0 = ind.shift_of(g, 0)
    x = dz[g.t[s0.keep] - g.y0, g.ci[s0.keep]]
    b, t = ind.dk_t(x, y[s0.keep][:, None] if y.ndim == 1 else y, s0.m, s0.per, 2)
    return b, t


def tt_pass(b: np.ndarray, t: np.ndarray, side: int) -> np.ndarray:
    """rule (d)'s t condition alone (ranks and S switched off)."""
    n = np.ones_like(t, dtype=int)
    out: np.ndarray = ind.rule_d(b, t, n, n, np.zeros_like(t), side, 2)
    return out


def test_sign_known_effect_passes_only_on_its_predicted_side() -> None:
    for slope, side in ((0.6, +1), (-0.6, -1)):
        g = synth_gate(np.random.default_rng(1), slope)
        b, t = fit0(g, g.y, g.grid[:, :, None])
        assert np.sign(b[0]) == np.sign(slope) and abs(t[0]) > 4
        assert tt_pass(b, t, side)[0]
        assert not tt_pass(b, t, -side)[0]  # the mirror side must fail


def test_sign_plant_lands_on_the_predicted_side_and_power_rises() -> None:
    rng = np.random.default_rng(7)
    g = synth_gate(rng, 0.0)  # no real effect
    s = 200
    dz = rng.normal(size=(*g.grid.shape, s))  # drawn doses, independent of y
    s0 = ind.shift_of(g, 0)
    own = dz[g.t[s0.keep] - g.y0, g.ci[s0.keep], :]
    sd_y = float(np.sqrt(((s0.m @ g.y[s0.keep]) ** 2).mean()))
    sd_d = np.sqrt(((s0.m @ own) ** 2).mean(axis=0))
    for side in (+1, -1):
        rates = []
        for r in (0.0, 0.05, 0.20):
            beta = ind.plant_beta(r, sd_y, sd_d, side)
            assert np.all(np.sign(beta) == (side if r > 0 else 0))
            b, t = ind.dk_t(own, g.y[s0.keep][:, None] + beta[None] * own, s0.m, s0.per, 2)
            if r > 0:
                assert np.mean(np.sign(b) == side) > 0.95  # fitted b carries the plant's sign
            rates.append(float(tt_pass(b, t, side).mean()))
            if r >= 0.05:  # mirror side almost never passes once planted
                assert tt_pass(b, t, -side).mean() < 0.01
        assert rates[0] < 0.10 < rates[1] < rates[2]
        assert rates[2] > 0.95


def test_partial_r2_of_the_plant() -> None:
    """beta from plant_beta gives the planted term partial R^2 r against the residual SD."""
    rng = np.random.default_rng(3)
    g = synth_gate(rng, 0.0, n_m=20, n_y=80)
    s0 = ind.shift_of(g, 0)
    d = g.grid[g.t[s0.keep] - g.y0, g.ci[s0.keep]]
    sd_y = float(np.sqrt(((s0.m @ g.y[s0.keep]) ** 2).mean()))
    sd_d = float(np.sqrt(((s0.m @ d) ** 2).mean()))
    beta = float(ind.plant_beta(0.04, sd_y, np.array([sd_d]), -1)[0])
    part = (beta * sd_d) ** 2
    assert abs(part / (part + sd_y**2) - 0.04) < 1e-12


def test_dk_t_equals_the_gates_own_statistic() -> None:
    rng = np.random.default_rng(11)
    for lags in (0, 1, 2, 3):
        n, k = 150, 3
        grp = rng.integers(0, 5, n)
        per = np.sort(rng.integers(0, 30, n)) + 1900  # gaps and repeats in periods
        x = rng.normal(size=n)
        c = rng.normal(size=(n, k))
        dums = (grp[:, None] == np.unique(grp)[None, :]).astype(float)
        y = 0.2 * x + c @ rng.normal(size=k) + rng.normal(size=n)
        full = np.column_stack([x, c, dums])
        b_ref, t_ref = gp.dk_fit(full, y, per, lags, 0)
        b, t = ind.dk_t(x, y, ind.resid_maker(np.column_stack([c, dums])), per, lags)
        assert abs(b[0] - b_ref) < 1e-10 and abs(t[0] - t_ref) < 1e-9


def test_dk_t_is_odd_in_y() -> None:
    rng = np.random.default_rng(5)
    g = synth_gate(rng, 0.3)
    b, t = fit0(g, g.y, g.grid[:, :, None])
    bm, tm = fit0(g, -g.y, g.grid[:, :, None])
    assert abs(b[0] + bm[0]) < 1e-12 and abs(t[0] + tm[0]) < 1e-12


def test_beyond_counts_on_the_predicted_side() -> None:
    plac = np.array([-3.0, -1.0, 0.5, 2.5])
    assert ind.beyond(np.array(-2.0), plac, -1) == 2  # one placebo below -2
    assert ind.beyond(np.array(-2.0), plac, +1) == 4  # three above
    assert ind.beyond(np.array(2.0), plac, +1) == 2


def test_rule_d_needs_every_condition() -> None:
    b, t = np.array([[-1.0]]), np.array([[-2.5]])
    one = np.array([[1]])
    s95 = np.array([[2.0]])
    assert ind.rule_d(b, t, one, one, s95, -1, 2)[0, 0]
    assert not ind.rule_d(b, t, one, one, s95, +1, 2)[0, 0]
    assert not ind.rule_d(b, t, one * 3, one, s95, -1, 2)[0, 0]
    assert not ind.rule_d(b, t, one, one * 0, s95, -1, 2)[0, 0]
    assert not ind.rule_d(b, t, one, one, np.array([[2.6]]), -1, 2)[0, 0]
    assert not ind.rule_d(b, t, one, one, np.array([[np.nan]]), -1, 2)[0, 0]


def test_tally_pieces() -> None:
    p1 = np.array([[False, False, True, False], [True, True, True, False]])
    p2 = np.array([[False, True, False, False], [True, False, False, False]])
    assert np.allclose(ind.all_fail_share([p1, p2]), [0.5, 0.25])
    assert np.allclose(ind.fail_rate(p1), [0.75, 0.25])
    grid = (0.0, 0.01, 0.04)
    f = ind.to_fine([1.0, 0.5, 0.0], grid)
    assert f[0] == 1.0 and abs(f[100] - 0.5) < 1e-12 and f[400] == 0.0
    assert abs(f[25] - 0.75) < 1e-12  # sqrt(0.0025) is half way to sqrt(0.01)
    assert np.allclose(f, np.interp(np.sqrt(ind.FINE), np.sqrt(grid), [1.0, 0.5, 0.0]))
    assert ind.first_under(f, 0.75) == 0.0026
    assert math.isinf(ind.first_under(f, -1.0))


def test_j3_draw_keeps_each_markets_values() -> None:
    rng = np.random.default_rng(2)
    grid = rng.normal(size=(30, 3))
    grid[:5, 2] = np.nan
    mask = ~np.isnan(grid)
    stack = np.nan_to_num(grid - np.nanmean(grid, axis=0))
    th = ind.smoothed_phases(np.random.default_rng(4), 30, 6, 2.0)
    assert th.shape == (16, 6) and np.all(th[0] == 0) and np.all(th[-1] == 0)
    dz = ind.j3_draw(stack, th, 0, 0, grid, mask)
    for m in range(3):
        for j in range(6):
            assert np.allclose(np.sort(dz[mask[:, m], m, j]), np.sort(grid[mask[:, m], m]))
    assert np.all(np.isnan(dz[:5, 2]))
