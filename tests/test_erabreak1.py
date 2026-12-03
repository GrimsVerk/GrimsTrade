"""Offline tests for research/lib/erabreak1.py (lane era-break-1)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import erabreak1 as eb  # type: ignore[import-not-found]  # noqa: E402
import sizepost1950 as sp  # type: ignore[import-not-found]  # noqa: E402
import wide41 as w41  # type: ignore[import-not-found]  # noqa: E402


def _design(seed: int = 0, est: float = 0.03) -> sp.Design:
    rng = np.random.default_rng(seed)
    world = {y: float(rng.normal(0, 0.15)) for y in range(1940, 2022)}
    gbar = {y: float(rng.normal(0.02, 0.03)) for y in range(1900, 2022)}
    return sp.build_design("O71", 71, (1951, 2016), est, 3, (1951, 2016),
                           ((1951, 1983), (1984, 2016)), w41.window_mean(world),
                           w41.controls(world, gbar))  # fmt: skip


def test_dummy_is_left_out_when_one_side_has_too_few_rows() -> None:
    d = _design()
    assert eb.with_dummy(d.true, 1980).z.shape[1] == d.true.z.shape[1] + 1
    late = [r for r in d.cal if eb.with_dummy(r, 1980) is r]
    # dose years t - k >= 1980 on rows t <= 2016: fewer than 5 rows once k >= 33
    assert [r.k for r in late] == list(range(33, 43))
    assert all(eb.with_dummy(r, 1973) is not r for r in d.cal if r.k <= 39)


def test_dummy_absorbs_a_pure_dose_step_in_true_and_calendar_fits() -> None:
    d = _design()
    rng = np.random.default_rng(1)
    x0 = d.gate[0] - sp.MAXK
    years = np.arange(x0, d.gate[1] + 1)
    x = rng.standard_normal((len(years), 3))
    xs = x + 1.5 * (years >= 1980)[:, None]
    for r in [d.true, *d.cal[::5]]:
        rd = eb.with_dummy(r, 1980)
        if rd is r:
            continue
        np.testing.assert_allclose(sp.t_stats(rd, xs, x0, 3), sp.t_stats(rd, x, x0, 3),
                                   rtol=1e-8)  # fmt: skip
    # without the dummy the step moves the t
    assert not np.allclose(sp.t_stats(d.true, xs, x0, 3), sp.t_stats(d.true, x, x0, 3))


def test_none_reproduces_sizepost1950_on_no_step_cells() -> None:
    d = _design()
    for size in (0.0, 1.0):
        old = sp.run_cell(d, sp.Cell("O71", 0.7, 0.0, size, 60), batch=30)
        new = eb.run_cell(d, eb.Cell("O71", 0.7, 0, size, 60), batch=30)
        for rule in eb.RULES:
            for sg in ("-1", "+1"):
                assert old[f"{rule}_{sg}"] == new[f"none:{rule}_{sg}"]
        assert old["T2"] == new["none:T2"]
        if size > 0:
            assert "cost:d1980:B" in new


def test_step_cells_get_their_own_seed_and_a_step() -> None:
    d = _design()
    assert eb.seed(d, eb.Cell("O71", 0.7, 0)) == [sp.SEED, 71, 70, 0, 0]
    assert eb.seed(d, eb.Cell("O71", 0.7, 1973, 2.0)) == [sp.SEED, 71, 70, 15, 20, 1973]
    years = np.arange(1960, 1990)
    a = eb.ar1_step_year(np.random.default_rng(0), years, 2, 0.5, 1.5, 1980)
    b = eb.ar1_step_year(np.random.default_rng(0), years, 2, 0.5, 1.5, 0)
    np.testing.assert_allclose(a - b, 1.5 * (years >= 1980)[:, None] * np.ones((1, 2)))


def _rows(bad_none: float, bad_dum: float, cost: float) -> list[tuple[eb.Cell, dict[str, float]]]:
    """One design: every rate 3%, except NONE (and D80) on the 1980 step cells, favoured b > 0."""
    rows: list[tuple[eb.Cell, dict[str, float]]] = []
    for y in (0, *eb.BREAKS):
        for phi in sp.PHIS:
            o = {"n": 2000.0}
            for m in eb.MODES:
                for r in ("B", "SQ"):
                    for sg in ("-1", "+1"):
                        o[f"{m}:{r}_{sg}"] = 3.0
            if y == 1980:
                o["none:B_+1"] = o["none:SQ_+1"] = bad_none
                o["d1980:B_+1"] = o["d1980:SQ_+1"] = bad_dum
            rows.append((eb.Cell("O62", phi, y), o))
    for phi in sp.PHIS:
        p = {"n": 1000.0}
        for m in eb.MODES[1:]:
            for r in ("B", "SQ"):
                p[f"cost:{m}:{r}"] = cost
                p[f"cost_se:{m}:{r}"] = 1.0
        rows.append((eb.Cell("O62", phi, 0, 1.0, 1000), p))
    return rows


def test_reading_rule_labels() -> None:
    fav = {("O62", 1973): 1, ("O62", 1980): 1}
    res = eb.assess(_rows(9.0, 3.0, 1.0), fav)
    assert res["1973"]["verdict"] == "no danger"
    assert res["1980"]["verdict"] == "dangerous, DUM fixes, cheap"
    res = eb.assess(_rows(9.0, 3.0, 6.0), fav)
    assert res["1980"]["verdict"] == "dangerous, DUM fixes with a material cost"
    res = eb.assess(_rows(9.0, 8.0, 1.0), fav)
    assert res["1980"]["verdict"] == "dangerous, DUM does not fix"
    # a dummy that lifts a sized cell over the line is reported
    rows = _rows(3.0, 9.0, 1.0)
    res = eb.assess(rows, fav)
    assert res["1980"]["verdict"] == "no danger"
    assert len(res["1980"]["lifted"]) == 12
