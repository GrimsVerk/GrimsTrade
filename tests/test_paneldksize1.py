"""Offline tests for research/lib/paneldksize1.py (lane panel-dk-size-1)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
pd: Any = importlib.import_module("paneldksize1")
g5: Any = importlib.import_module("gatenull5")
hc: Any = importlib.import_module("hhcredit1")


def _toy(seed: int = 3, gap: bool = True) -> tuple[Any, Any, Any, list[Any], dict[str, Any]]:
    """4 markets, staggered starts and (optionally) a common 6-quarter gap in the dose."""
    rng = np.random.default_rng(seed)
    starts = {"AA": 100, "BB": 104, "CC": 112, "DD": 100}
    x = {}
    for c, s in starts.items():
        v = rng.standard_normal(200 - s).cumsum() * 0.3
        x[c] = {
            d: float(a)
            for d, a in zip(range(s, 200), v, strict=True)
            if not (gap and 150 <= d <= 155)
        }
    dose = hc.demean(x)
    rows = []
    for c in sorted(dose):
        for d in sorted(dose[c]):
            if 120 <= d <= 190:
                rows.append((c, d, *(float(v) for v in rng.standard_normal(3))))
    ret = {c: {m: float(rng.standard_normal() * 0.01) for m in range(250, 640)} for c in starts}
    p, grid, rg = pd.build_panel(rows, dose, hc.LAGS, ret)
    return p, grid, rg, rows, dose


def test_vectorised_t_equals_gate_fit_with_gap_and_shifts() -> None:
    p, grid, _, rows, dose = _toy()
    spec = hc.Spec()
    for k in (0, 13, 30):
        b, t, n = hc.fit(rows, dose, spec, k)
        bv, tv = g5.dk_t(p, k, g5.row_values(p, grid[:, :, None], k))
        assert len(g5.sub(p, k).keep) == n
        assert abs(bv[0] - b) < 1e-10
        assert abs(tv[0] - t) < 1e-8


def test_shared_phase_keeps_values_and_shares_phases() -> None:
    p, grid, _, _, _ = _toy(gap=False)
    g = grid.copy()
    g[:, 3] = g[:, 0]  # DD := AA (same span): shared phases give identical surrogates
    out = pd.shared_phase(np.random.default_rng(1), g, p.mask, 5, demeaned=False)
    for m in range(g.shape[1]):
        mk = p.mask[:, m]
        for j in range(5):
            assert np.allclose(np.sort(out[mk, m, j]), np.sort(g[mk, m]))
        assert np.isnan(out[~mk, m, :]).all()
    assert np.allclose(out[:, 0, :][p.mask[:, 0]], out[:, 3, :][p.mask[:, 3]])
    dm = pd.shared_phase(np.random.default_rng(1), g, p.mask, 5)
    assert np.allclose(np.nansum(dm, axis=1), 0.0)


def test_year_perm_moves_whole_years_and_keeps_partial_ones() -> None:
    p, grid, _, _, _ = _toy()
    out = pd.year_perm(np.random.default_rng(2), grid, p.mask, p.q0, 4, 3, demeaned=False)
    for m in range(grid.shape[1]):
        yrs = pd.complete_years(p.mask[:, m], p.q0, 4)
        blocks = {tuple(grid[y * 4 - p.q0 : y * 4 - p.q0 + 4, m]) for y in yrs}
        for j in range(3):
            got = {tuple(out[y * 4 - p.q0 : y * 4 - p.q0 + 4, m, j]) for y in yrs}
            assert got == blocks
            other = p.mask[:, m].copy()
            for y in yrs:
                other[y * 4 - p.q0 : y * 4 - p.q0 + 4] = False
            assert np.array_equal(out[other, m, j], grid[other, m])  # partial years stay
    # AA and DD have the same span: same relabelling
    a = pd.complete_years(p.mask[:, 0], p.q0, 4)
    assert a == pd.complete_years(p.mask[:, 3], p.q0, 4)
    src_a = [out[y * 4 - p.q0, 0, 0] for y in a]
    pos = {grid[y * 4 - p.q0, 0]: y for y in a}
    src_d = [grid[pos[v] * 4 - p.q0, 3] for v in src_a]
    assert np.allclose(src_d, [out[y * 4 - p.q0, 3, 0] for y in a])


def test_feedback_fit_recovers_planted_coefficients() -> None:
    rng = np.random.default_rng(5)
    g, nm = 400, 12
    ret = rng.standard_normal((g, nm)) * 5
    d = np.zeros((g, nm))
    for t in range(2, g):
        d[t] = 1.2 * d[t - 1] - 0.3 * d[t - 2] + 0.05 * ret[t] + 0.02 * ret[t - 1]
        d[t] += 0.1 * rng.standard_normal(nm)
    fb = pd.fit_feedback(d, ret, 2)
    assert abs(fb.a1 - 1.2) < 0.05 and abs(fb.a2 + 0.3) < 0.05
    assert abs(fb.gamma[0] - 0.05) < 0.005 and abs(fb.gamma[1] - 0.02) < 0.005
    assert fb.sigma0 > fb.sigma and fb.r2_gain > 0


def test_feedback_doses_f0_ignores_returns_and_restarts_at_gaps() -> None:
    p, grid, rg, _, _ = _toy()
    fb = pd.Feedback(0.9, 0.0, (1.0,), (0.0,), 0.1, 0.2, 0.0, 0)
    a = pd.feedback_doses(np.random.default_rng(3), grid, p.mask, rg, fb, 2, False)
    b = pd.feedback_doses(np.random.default_rng(3), grid, p.mask, rg * 7, fb, 2, False)
    assert np.allclose(np.nan_to_num(a), np.nan_to_num(b))
    assert np.array_equal(np.isnan(a[:, :, 0]), ~p.mask)
    c = pd.feedback_doses(np.random.default_rng(3), grid, p.mask, rg * 7, fb, 2, True)
    assert not np.allclose(np.nan_to_num(a), np.nan_to_num(c))


def test_rule_rates_on_a_small_example() -> None:
    dr = pd.Draws(
        b=np.array([-1.0, -1.0, -1.0, 1.0]),
        t=np.array([-2.5, -2.5, -1.0, 2.5]),
        shift_t=np.array([[-3.0, 0.0, 0.0], [-3.0, -2.6, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]]),
        surr_t=np.array([[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 3.0]]),
    )
    lo = pd.rule_rates(dr, 2, -1)
    assert lo == {"t": 50.0, "shift": 25.0, "both": 25.0}
    hi = pd.rule_rates(dr, 2, +1)
    assert hi == {"t": 25.0, "shift": 25.0, "both": 25.0}
    assert pd.rule_rates(dr, 1, +1, 3.0)["t"] == 0.0


def test_pooled_acf_matches_hhcredit1() -> None:
    p, grid, _, _, dose = _toy()
    assert abs(pd.pooled_acf(grid[:, :, None], p.mask, 1)[0] - hc.pooled_acf(dose, 1)) < 1e-10
    assert abs(pd.pooled_acf(grid[:, :, None], p.mask, 4)[0] - hc.pooled_acf(dose, 4)) < 1e-10


def test_independent_phases_and_stationary_start() -> None:
    p, grid, rg, _, _ = _toy(gap=False)
    g = grid.copy()
    g[:, 3] = g[:, 0]
    si = pd.shared_phase(np.random.default_rng(1), g, p.mask, 5, demeaned=False, shared=False)
    assert not np.allclose(si[:, 0, :][p.mask[:, 0]], si[:, 3, :][p.mask[:, 3]])
    fb = pd.Feedback(0.9, 0.0, (0.0,), (0.0,), 1.0, 1.0, 0.0, 0)
    x = pd.feedback_doses(np.random.default_rng(4), g, p.mask, rg, fb, 4000, False, True)
    first = x[np.argmax(p.mask[:, 0]), 0, :]
    assert abs(float(np.mean(first))) < 0.1  # no deterministic start
    # two markets defined in that period: demeaning halves the variance
    assert abs(float(np.std(first)) - 1 / np.sqrt(1 - 0.81) * np.sqrt(0.5)) < 0.1


def test_lagged_pair_corr_lines_up_pairs() -> None:
    p, grid, _, _, _ = _toy(gap=False)
    g = grid.copy()
    g[4:, 3] = g[:-4, 0]  # DD(t) = AA(t - 4) where both are defined
    g[:4, 3] = np.nan
    mask = ~np.isnan(g)
    r0 = pd.lagged_pair_corr(g[:, :, None], mask, 0)
    r4 = pd.lagged_pair_corr(g[:, :, None], mask, 4)
    assert r0.shape[0] == 6 and r4.shape[0] == 12
    assert abs(r4[:, 0].max() - 1.0) < 1e-12  # the pair (DD, AA) at lag 4
