"""Offline tests of research/lib/sentimentjoint1.py (calibrated nulls for the two-dose fit)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import sentimenteu1 as se  # type: ignore[import-not-found]  # noqa: E402
import sentimentjoint1 as sj  # type: ignore[import-not-found]  # noqa: E402
from gatepower import dk_fit  # type: ignore[import-not-found]  # noqa: E402

LOCS = ("AT", "BE", "DK")


def _ar1(rng: np.random.Generator, n: int, phi: float = 0.9) -> np.ndarray:
    e = rng.normal(size=n)
    x = np.empty(n)
    x[0] = e[0]
    for i in range(1, n):
        x[i] = phi * x[i - 1] + e[i]
    return x


def _panel(
    beta_i: float, beta_c: float, seed: int = 3, months: int = 150
) -> tuple[list[se.Row], dict[str, dict[int, float]], dict[str, dict[int, float]]]:
    """Synthetic rows with correlated doses; y driven by the doses as asked."""
    rng = np.random.default_rng(seed)
    common = _ar1(rng, months)
    ind: dict[str, dict[int, float]] = {}
    cons: dict[str, dict[int, float]] = {}
    rows: list[se.Row] = []
    for c in LOCS:
        a = common + 0.6 * _ar1(rng, months)
        b = 0.7 * a + 0.7 * _ar1(rng, months)
        ind[c] = {m: float(a[m]) for m in range(months)}
        cons[c] = {m: float(b[m]) for m in range(months)}
        for m in range(months):
            ctl = {k: float(rng.normal()) for k in se.CTRL}
            ctl["cci"] = cons[c][m]
            y = beta_i * a[m] + beta_c * b[m] + rng.normal()
            rows.append((c, m, float(y), ind[c][m], ctl))
    return rows, ind, cons


def test_dk_multi_matches_dk_fit() -> None:
    rows, _, _ = _panel(0.3, -0.2)
    x, y, p = se.design(rows, sj.CTL4)
    got = sj.dk_multi(x, y, p, 12, (sj.COL_I, sj.COL_C))
    for j, (b, t) in zip((sj.COL_I, sj.COL_C), got, strict=True):
        b0, t0 = dk_fit(x, y, p, 12, j)
        assert abs(b - b0) < 1e-10 and abs(t - t0) < 1e-8


def test_project_recovers_slope_and_orthogonal_residual() -> None:
    rng = np.random.default_rng(0)
    other = rng.normal(size=(50, 2))
    target = 1.5 + 0.8 * other + 0.1 * rng.normal(size=(50, 2))
    mask = np.ones((50, 2), bool)
    mask[:5, 1] = False
    a, c, u = sj.project(target, other, mask)
    assert np.all(np.abs(c - 0.8) < 0.05) and np.all(np.abs(a - 1.5) < 0.05)
    assert np.all(u[:5, 1] == 0)
    for j in range(2):
        mk = mask[:, j]
        assert abs(u[mk, j].mean()) < 1e-12
        assert abs(np.dot(u[mk, j], other[mk, j] - other[mk, j].mean())) < 1e-9


def test_zcols_matches_zscore_within() -> None:
    rng = np.random.default_rng(1)
    g = np.array([0, 0, 1, 1, 1, 2, 2])
    v = rng.normal(size=(7, 3))
    z = sj.zcols(v, g, 3)
    names = [LOCS[i] for i in g]
    for s in range(3):
        assert np.allclose(z[:, s], se.zscore_within(v[:, s], names))


def test_readings_and_outcomes_follow_the_card() -> None:
    assert sj.reading(0.05) == "adds beyond the other"
    assert sj.reading(0.08) == "unclear"
    assert sj.reading(0.11) == "does not add beyond the other"
    assert sj.outcome_letter(0.01, 0.5) == "A"
    assert sj.outcome_letter(0.5, 0.01) == "B"
    assert sj.outcome_letter(0.3, 0.4) == "C"
    assert sj.outcome_letter(0.01, 0.02) == "D"
    assert sj.outcome_letter(0.07, 0.5) == "E"
    assert sj.percentile_le(np.array([-3.0, -1.0, np.nan, 2.0]), -1.0) == 2 / 3


def test_joint_null_keeps_identical_doses_identical() -> None:
    # same dose in both slots: one phase per frequency common to all columns and the rank remap
    # give identical surrogates, so the cross-dose link is kept exactly
    rows, ind, _ = _panel(0.0, 0.0, months=80)
    rows = [(c, m, y, d, {**ctl, "cci": d}) for c, m, y, d, ctl in rows]
    panel = sj.Panel(rows)
    gi, mi_ = sj.build_grid(ind, panel.locs, panel.m0, panel.m1)
    from paneldksize1 import shared_phase  # type: ignore[import-not-found]

    sur = shared_phase(
        np.random.default_rng(5), np.hstack([gi, gi]), np.hstack([mi_, mi_]), 4, demeaned=False
    )
    assert np.allclose(sur[:, :3, :], sur[:, 3:, :])
    # each surrogate column is a permutation of the column's own values
    assert np.allclose(np.sort(sur[:, 0, 0]), np.sort(gi[:, 0]))


def test_null_shapes_and_beyond_null_detects_own_effect() -> None:
    rows, ind, cons = _panel(-0.8, 0.0, seed=11)
    panel = sj.Panel(rows)
    gi, mi_ = sj.build_grid(ind, panel.locs, panel.m0, panel.m1)
    gc, mc = sj.build_grid(cons, panel.locs, panel.m0, panel.m1)
    ss = np.random.SeedSequence(1)
    j = sj.chunk_joint(panel, gi, gc, mi_, mc, ss, 30)
    assert j.shape == (30, 4) and not np.isnan(j).any()
    (_, ti), (_, tc) = sj.dk_multi(panel.x, panel.y, panel.p, 12, (sj.COL_I, sj.COL_C))
    ib = sj.chunk_beyond(panel, gi, gc, mi_ & mc, "ind", ss, 30)
    cb = sj.chunk_beyond(panel, gc, gi, mi_ & mc, "cons", ss, 30)
    assert ib.shape == (30,) and cb.shape == (30,)
    # industry truly drives y: its real t is below every 'industry beyond consumer' draw
    assert sj.percentile_le(ib, ti) == 0.0
    # consumer does not: its real t is not in the far lower tail of its own conditional null
    assert sj.percentile_le(cb, tc) > 0.05


def test_chunk_is_deterministic_for_a_seed() -> None:
    rows, ind, cons = _panel(0.0, 0.0, months=60)
    panel = sj.Panel(rows)
    gi, mi_ = sj.build_grid(ind, panel.locs, panel.m0, panel.m1)
    gc, mc = sj.build_grid(cons, panel.locs, panel.m0, panel.m1)
    s = np.random.SeedSequence(sj.SEEDS["joint"]).spawn(sj.N_CHUNKS)[0]
    a = sj.chunk_joint(panel, gi, gc, mi_, mc, s, 5)
    b = sj.chunk_joint(panel, gi, gc, mi_, mc, s, 5)
    assert np.array_equal(a, b)
