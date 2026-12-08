"""Offline tests of research/lib/tallybondindep1_indep.py and tallybondindep1.py: the
independent statistic, the sign convention on a synthetic monthly panel with a known answer, the
fresh joint draw, the side reading of gate-null rows, and the tally pieces."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
ind: Any = importlib.import_module("tallybondindep1_indep")
rep: Any = importlib.import_module("tallybondindep1")
gp: Any = importlib.import_module("gatepower")
t2: Any = importlib.import_module("tally2")


def synth_gate(rng: np.random.Generator, slope: float, n_m: int = 7, n_t: int = 160) -> Any:
    """A monthly panel with a known slope of y(i, m) on the dose D(i, m) (the gate's lag-0
    layout): y = slope D + 0.3 c12 + noise, two controls, rows from month 110 on (so shifted
    calendars up to k = 103 have a dose)."""
    grid = rng.normal(size=(n_t, n_m))
    grid[:5, 2] = np.nan  # a market starting late
    dose = {f"m{j}": {100 + g: float(grid[g, j]) for g in range(n_t) if not np.isnan(grid[g, j])}
            for j in range(n_m)}  # fmt: skip
    rows = []
    for j in range(n_m):
        for g in range(110, n_t):
            c = rng.normal(size=2)
            y = slope * grid[g, j] + 0.3 * c[0] + rng.normal()
            rows.append((f"m{j}", 100 + g, float(y), float(c[0]), float(c[1])))
    return ind.gate_from(rows, dose)


def tt_pass(b: np.ndarray, t: np.ndarray, side: int) -> np.ndarray:
    """rule (d)'s t condition alone (ranks and S switched off)."""
    n = np.ones_like(t, dtype=int)
    out: np.ndarray = ind.rule_d(b, t, n, n, np.zeros_like(t), side, 2)
    return out


def test_sign_known_effect_passes_only_on_its_predicted_side() -> None:
    for slope, side in ((0.5, +1), (-0.5, -1)):
        g = synth_gate(np.random.default_rng(1), slope)
        b, t, n = ind.fit_real(g, 0, lags=3)
        assert n == len(g.rows)
        assert np.sign(b) == np.sign(slope) and abs(t) > 4
        assert tt_pass(np.array([b]), np.array([t]), side)[0]
        assert not tt_pass(np.array([b]), np.array([t]), -side)[0]  # the mirror side fails
        # shifted calendars (independent doses) rank the true t first on its own side only
        plac = np.array([ind.fit_real(g, k, lags=3)[1] for k in ind.SHIFTS_W70])
        assert ind.beyond(np.array(t), plac, side) == 1
        assert ind.beyond(np.array(t), plac, -side) == len(plac) + 1


def test_sign_plant_lands_on_the_predicted_side_and_power_rises() -> None:
    rng = np.random.default_rng(7)
    g = synth_gate(rng, 0.0)  # no real effect
    s = 200
    dz = rng.normal(size=(*g.grid.shape, s))  # drawn doses, independent of y
    s0 = ind.shift_of(g, 0)
    own_t = ind.resid(s0.q, dz[g.m[s0.keep] - g.m0, g.ci[s0.keep], :])
    y_t = ind.resid(s0.q, g.y[s0.keep])
    sd_y = float(np.sqrt((y_t**2).mean()))
    sd_d = np.sqrt((own_t**2).mean(axis=0))
    for side in (+1, -1):
        rates = []
        for r in (0.0, 0.05, 0.20):
            beta = ind.plant_beta(r, sd_y, sd_d, side)
            assert np.all(np.sign(beta) == (side if r > 0 else 0))
            b, t = ind.dk_t(own_t, y_t[:, None] + beta[None] * own_t, s0.per, 3)
            if r > 0:
                assert np.mean(np.sign(b) == side) > 0.95  # fitted b carries the plant's sign
            rates.append(float(tt_pass(b, t, side).mean()))
            if r >= 0.05:  # the mirror side almost never passes once planted
                assert tt_pass(b, t, -side).mean() < 0.01
        assert rates[0] < 0.15 < rates[1] < rates[2]
        assert rates[2] > 0.95


def test_batch_stats_plants_on_the_side_given() -> None:
    """The full per-draw pass: at r 4% the fitted b of every draw carries the side's sign, and
    flipping the side (with y negated) gives exactly the negated b and t and equal ranks."""
    rng = np.random.default_rng(13)
    g = synth_gate(rng, 0.0)
    dz = rng.normal(size=(*g.grid.shape, 6))
    dz[np.isnan(g.grid)] = np.nan
    z = ind.batch_stats(g, dz, +1, ind.SHIFTS_W70[:6], 3, np.random.default_rng(1),
                        np.random.default_rng(2), n_nested=50)  # fmt: skip
    assert np.all(z["b"][-1] > 0)
    gm = ind.gate_from([(c, m, -y, a, b) for c, m, y, a, b in g.rows], g.dose)
    zm = ind.batch_stats(gm, dz, -1, ind.SHIFTS_W70[:6], 3, np.random.default_rng(1),
                         np.random.default_rng(2), n_nested=50)  # fmt: skip
    assert np.max(np.abs(z["t"] + zm["t"])) < 1e-12
    assert np.max(np.abs(z["b"] + zm["b"])) < 1e-12
    assert np.array_equal(z["rS"], zm["rS"])
    assert np.array_equal(z["rI"], zm["rI"])
    assert np.allclose(z["s95"], zm["s95"], equal_nan=True, atol=1e-12)


def test_partial_r2_of_the_plant() -> None:
    rng = np.random.default_rng(3)
    g = synth_gate(rng, 0.0)
    s0 = ind.shift_of(g, 0)
    d = ind.resid(s0.q, g.grid[g.m[s0.keep] - g.m0, g.ci[s0.keep]])
    sd_y = float(np.sqrt((ind.resid(s0.q, g.y[s0.keep]) ** 2).mean()))
    sd_d = float(np.sqrt((d**2).mean()))
    beta = float(ind.plant_beta(0.04, sd_y, np.array([sd_d]), +1)[0])
    part = (beta * sd_d) ** 2
    assert abs(part / (part + sd_y**2) - 0.04) < 1e-12


def test_dk_t_equals_the_gates_own_statistic() -> None:
    rng = np.random.default_rng(11)
    for lags in (0, 1, 3, 18):
        n, k = 400, 2
        grp = rng.integers(0, 6, n)
        per = np.sort(rng.integers(0, 120, n)) + 24000  # month gaps and repeats
        x = rng.normal(size=n)
        c = rng.normal(size=(n, k))
        dums = (grp[:, None] == np.unique(grp)[None, :]).astype(float)
        y = 0.2 * x + c @ rng.normal(size=k) + rng.normal(size=n)
        b_ref, t_ref = gp.dk_fit(np.column_stack([x, c, dums]), y, per, lags, 0)
        q = ind.basis(np.column_stack([c, dums]))
        b, t = ind.dk_t(ind.resid(q, x), ind.resid(q, y), per, lags)
        assert abs(b[0] - b_ref) < 1e-10 and abs(t[0] - t_ref) < 1e-9


def test_period_sums_fill_empty_periods() -> None:
    sc = np.array([[1.0], [2.0], [4.0], [8.0]])
    g = ind.period_sums(sc, np.array([5, 3, 5, 8]))
    assert g[:, 0].tolist() == [2.0, 0.0, 5.0, 0.0, 0.0, 8.0]


def test_beyond_counts_strictly_on_the_side() -> None:
    plac = np.array([1.0, 2.0, 2.0, -3.0])
    assert ind.beyond(np.array(2.0), plac, +1) == 1
    assert ind.beyond(np.array(2.0), plac, -1) == 3
    assert ind.beyond(np.array(-3.5), plac, -1) == 1
    assert ind.beyond(np.array(-3.5), plac, +1) == 5


def test_fresh_joint_draw_equals_the_generator_on_a_toy_stack() -> None:
    rng = np.random.default_rng(4)
    grids, masks = [], []
    for gi, nm in ((30, 3), (24, 2)):
        gr = rng.normal(size=(gi, nm))
        gr[:4, 0] = np.nan
        grids.append(gr)
        masks.append(~np.isnan(gr))
    offs = [0, 5]
    z, _ = t2.stack(grids, masks, offs)
    ref = t2.joint_phase(np.random.default_rng([1, 2]), grids, masks, offs, 7, z)
    x = ind.phase_draw(np.random.default_rng([1, 2]), z, 7)
    mine = ind.remap_demean(x[5 : 5 + 24, 3:5, :], grids[1], masks[1])
    assert np.array_equal(np.isnan(mine), np.isnan(ref[1]))
    assert np.nanmax(np.abs(mine - ref[1])) < 1e-12


def test_record_side_reads_the_gate_null_row() -> None:
    text = (
        "| W70 `x` (lane) | k | not used | t -2.49 (predicted > 0), rank 41 of 41 | no |\n"
        "| W41n `y` (lane, W41's) | k | not used | t -1.27 (predicted < 0), rank 9 | no |\n"
        "| R76, replication of W76 | k | not used | t +1.25 (predicted > 0), rank 12 | no |\n"
    )
    assert rep.record_side(text, "W70") == (1, -2.49)
    assert rep.record_side(text, "W41n") == (-1, -1.27)
    assert rep.record_side(text, "R76") == (1, 1.25)
    # fitter's side: predicted positive with record t -2.49 -> adapter t +2.49
    assert rep.side_ok(+2.49, 1, -2.49) and not rep.side_ok(-2.49, 1, -2.49)
    assert rep.side_ok(-1.27, -1, -1.27)


def test_w70_side_constant_matches_the_gate_null_record() -> None:
    """B's hard-coded side for W70 is the one gate-null.md records (a flipped constant fails)."""
    text = (Path(__file__).resolve().parents[1] / "research" / "gate-null.md").read_text()
    side, rec_t = rep.record_side(text, "W70")
    assert side == ind.SIDE_W70 == 1
    assert rec_t < 0  # the real W70 lies against its prediction (the card's reading)


def test_tally_pieces() -> None:
    p1 = np.array([[False, False, True, False], [True, True, True, False]])
    p2 = np.array([[False, True, False, False], [True, True, True, True]])
    assert ind.all_fail_share([p1, p2]).tolist() == [0.5, 0.0]
    f = ind.to_fine([1.0, 0.0], [0.0, 0.04])
    assert f[0] == 1.0 and f[-1] == 0.0
    assert abs(f[100] - 0.5) < 1e-12  # r 1%: sqrt(r) half way to sqrt(4%)
    assert ind.first_under(f, 0.5) == 0.0101
    assert math.isinf(ind.first_under(np.ones(len(ind.FINE)), 0.5))
