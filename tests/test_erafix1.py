"""Offline tests for research/lib/erafix1.py (lane era-fix-1)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import annualsize1 as a  # type: ignore[import-not-found]  # noqa: E402
import erafix1 as e  # type: ignore[import-not-found]  # noqa: E402
import wide41 as w41  # type: ignore[import-not-found]  # noqa: E402


def _design(seed: int = 0, name: str = "O69", sign: int = 1) -> a.Design:
    """Annual outcome with a WWI and WWII gap and an era shift, W69's gate span."""
    rng = np.random.default_rng(seed)
    years = [y for y in range(1878, 1985) if not (1914 <= y <= 1918 or 1940 <= y <= 1946)]
    world = {y: float(rng.normal(0, 0.1) + 0.1 * (y >= 1914)) for y in years}
    gbar = {y: float(rng.normal(0.02, 0.03)) for y in range(1870, 1990)}
    return a.build_design(name, sign, (1880, 1934), 0.02 * sign, w41.window_mean(world),
                          w41.controls(world, gbar))  # fmt: skip


def test_none_mode_is_annualsize1s_draw_stats_on_the_same_random_stream() -> None:
    d = _design()
    years = np.arange(1880, a.LAST_DOSE + 1)
    x = a.ar1_step(np.random.default_rng(5), years, 6, 0.9, 1.5)
    old = a.draw_stats(d, x, 1880, np.random.default_rng(7), 0.03)
    new = e.draw_stats_modes(d, x, 1880, np.random.default_rng(7), 0.03)["none"]
    for k in ("t0", "tf", "ti"):
        np.testing.assert_array_equal(old[k], new[k])


def test_both_remedies_remove_a_pure_1914_dose_step_from_true_and_forward_fits() -> None:
    d = _design(1)
    years = np.arange(1880, a.LAST_DOSE + 1)
    x = a.ar1_step(np.random.default_rng(2), years, 5, 0.8, 0.0)
    xs = x + 3.0 * (years >= 1914)[:, None]
    for m in ("dum", "dem"):
        for r in [d.true, *d.fwd[::9]]:
            np.testing.assert_allclose(e.t_mode(r, xs, 1880, m), e.t_mode(r, x, 1880, m),
                                       rtol=1e-8, atol=1e-10)  # fmt: skip
    # without a remedy the step changes the true t
    assert not np.allclose(e.t_mode(d.true, xs, 1880, "none"), e.t_mode(d.true, x, 1880, "none"))


def test_dummy_mode_equals_the_fit_with_the_era_dummy_among_the_controls() -> None:
    d = _design(3)
    years = np.arange(1880, a.LAST_DOSE + 1)
    x = a.ar1_step(np.random.default_rng(4), years, 3, 0.7, 0.0)
    r = d.fwd[5]
    g = (r.t >= 1914).astype(float)
    _, t = a.gatenull4.nw_t_cols(r.y, np.column_stack([r.z, g]), x[r.t - 1880], r.period, 3)
    np.testing.assert_allclose(e.t_mode(r, x, 1880, "dum"), t)


def test_demean_within_zeroes_both_group_means() -> None:
    v = np.arange(12.0).reshape(6, 2) ** 2
    g = np.array([True, True, False, False, False, True])
    out = e.demean_within(v, g)
    np.testing.assert_allclose(out[g].mean(axis=0), 0, atol=1e-12)
    np.testing.assert_allclose(out[~g].mean(axis=0), 0, atol=1e-12)


def test_run_cell_none_reproduces_annualsize1_and_power_costs_are_paired() -> None:
    d = _design(6)
    cell = a.Cell("O69", "ar", 0.8, 1.5, 0.0, 30)
    old = a.run_cell(d, cell, batch=10)
    new = e.run_cell(d, cell, batch=10)
    for k in [f"{r}_{s:+d}" for r in e.RULES for s in (-1, 1)] + ["T2"]:
        assert new[f"none:{k}"] == old[k]
    pw = e.run_cell(d, a.Cell("O69", "ar", 0.8, 0.0, 3.0, 30), batch=10)
    for m in ("dum", "dem"):
        assert abs(pw[f"cost:{m}:B"] - (pw["none:B_+1"] - pw[f"{m}:B_+1"])) < 1e-9


def test_pick_prefers_the_higher_level_then_dum_within_two_points() -> None:
    every = "proposed for every pre-1939 JST world gate"
    flag = "proposed only for gates with the 1914 FLAG (easy side)"
    no = "not proposed (flagged gates stay kill-only)"
    assert e.pick([{"mode": "dum", "reading": flag, "worst_cost": 1.0},
                   {"mode": "dem", "reading": every, "worst_cost": 4.0}]) == "DEM"  # fmt: skip
    assert e.pick([{"mode": "dum", "reading": flag, "worst_cost": 9.0},
                   {"mode": "dem", "reading": flag, "worst_cost": 7.5}]) == "DUM"  # fmt: skip
    assert e.pick([{"mode": "dum", "reading": flag, "worst_cost": 9.0},
                   {"mode": "dem", "reading": flag, "worst_cost": 6.0}]) == "DEM"  # fmt: skip
    none = [{"mode": m, "reading": no, "worst_cost": 0.0} for m in ("dum", "dem")]
    assert e.pick(none) == "neither remedy"
