"""Offline tests for R1's guard for new cards (research/lib/r1guard2.py) and the reading switch of
shortrateuklong1.guard_power (lane r1-hac-reading-1; CoS rulings (b) and (c) of 2026-12-15).
Synthetic arrays only, fixed seeds."""

from __future__ import annotations

import importlib
import inspect
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
rp: Any = importlib.import_module("r1persist1")
sr: Any = importlib.import_module("shortrateuklong1")
g2: Any = importlib.import_module("r1guard2")

KW: dict[str, Any] = {"draws": 60, "seed": 11}


def _grid(rho: float = 0.7, t: int = 120) -> np.ndarray:
    return np.asarray(rp.ar1(np.random.default_rng(5), t, 1, rho))


# ------------------------------------------------------------------ old behaviour pinned


def test_old_guard_power_reproduces_pinned_figures() -> None:
    """Computed on main 5eb2e15d before this lane changed any code: the old guard (reading (ii),
    500-draw probe) to the last digit; its signature is main's (no reading switch)."""
    r = sr.guard_power(_grid(), 12, "market", 12, 200, sr.CELLS[2], **KW)
    assert r["ratio_t"] == pytest.approx(1.00062574488532, rel=1e-12)
    assert r["ratio_s"] == pytest.approx(0.9785541555171, rel=1e-12)
    assert r["null_crit"] == pytest.approx(3.7546436491942328, rel=1e-12)
    x = r["readings"][1]
    assert x["pooled_ir"] == 0.30
    assert x["s_mean_t"] == pytest.approx(0.9483183545067173, rel=1e-12)
    assert x["t_power_crit"] == pytest.approx(1 / 60) and x["s_power_crit"] == pytest.approx(1 / 60)
    assert "second_reading" not in r and "bar" not in r


def test_old_probe_ratios_reproduce_pinned_figures() -> None:
    got = sr.probe_ratios(_grid(), 12, 12, "market", sr.CELLS[2], 200, 99)
    assert got == pytest.approx((0.9899256092718649, 0.882221615911641), rel=1e-12)


def test_old_guard_has_no_new_reading_and_keeps_its_500_draw_probe() -> None:
    ps = inspect.signature(sr.guard_power).parameters
    assert ps["probe_draws"].default == 500
    assert not set(ps) & {"second_reading", "bar", "second"}
    assert not set(inspect.signature(sr.probe_ratios).parameters) & {"second", "second_reading"}
    assert not hasattr(sr, "hac_sharpe")


# ------------------------------------------------------------------ the reading switch


def test_hac_reading_shares_mean_t_and_changes_only_the_second_ratio() -> None:
    g = _grid()
    d = sr.probe_ratios(g, 12, 12, "market", sr.CELLS[2], 200, 99)
    h = g2.probe_ratios(g, 12, 12, "market", sr.CELLS[2], 200, 99)
    assert h[0] == d[0]
    assert h[1] != d[1]


def test_hac_sharpe_lower_than_direct_under_slow_noise_and_persistent_dose() -> None:
    """The point of ruling (c): with a slow noise part and a persistent dose the implied portfolio
    is serially correlated, so its long-run variance exceeds its variance and the HAC Sharpe of
    the same plant is lower than the direct Sharpe (same draws for the same seed)."""
    g = _grid(0.9, 600)
    kw = {"w_slow": 0.2, "phi_slow": 0.5}
    d = sr.direct_sharpe(g, 12, "market", 0.30, 200, 3, **kw)
    h = g2.hac_sharpe(g, 12, "market", 0.30, 200, 3, **kw)
    assert h < 0.9 * d


def test_hac_sharpe_close_to_direct_with_independent_noise_and_dose() -> None:
    g = _grid(0.0, 600)
    d = sr.direct_sharpe(g, 12, "market", 0.30, 300, 3)
    h = g2.hac_sharpe(g, 12, "market", 0.30, 300, 3)
    assert h == pytest.approx(d, rel=0.05)


def test_hac_lag_rule_is_section_7s_and_monthly_only() -> None:
    assert g2.HAC_LAGS == 12 and g2.HAC_PPY == 12
    with pytest.raises(ValueError, match="monthly"):
        g2.hac_sharpe(np.ones((20, 1)), 1, "market", 0.30, 10, 1)


def test_guard_cell_takes_a_validated_bar_dict() -> None:
    g = _grid()
    cd = g2.cell_draws(g, 12, "market", 12, 200, sr.CELLS[2], probe_draws=200, **KW)
    bar = g2.size_corrected_bar(cd["dose_acf1"], 5.0)
    a = g2.guard_cell(g, 12, "market", 12, 200, sr.CELLS[2], bar, probe_draws=200, **KW)
    assert a == g2.power_at_bar(cd, bar)
    assert a["second_reading"] == "hac" and a["bar"] == 5.0 and a["real_null_used"] is False
    assert set(a["readings"][0]) >= {"t_power_bar", "h_power_bar"}
    assert "s_power_crit" not in a["readings"][0]  # the old lowest() cannot read it by mistake
    with pytest.raises(TypeError):
        g2.power_at_bar(cd, 5.0)


# ------------------------------------------------------------------ the threshold constant


def test_threshold_is_a_fixed_constant() -> None:
    assert g2.PERSISTENT_ACF1 == 0.5
    for fn in (
        g2.size_corrected_bar,
        g2.guard_power_v2,
        g2.cell_draws,
        g2.power_at_bar,
        g2.guard_cell,
    ):
        names = set(inspect.signature(fn).parameters)
        assert not names & {"threshold", "acf1_threshold", "persistent_acf1", "persistent"}


def test_threshold_boundary() -> None:
    lo = g2.size_corrected_bar(0.4999, None, 3.3)
    assert not lo["persistent"] and lo["bar"] == pytest.approx(3.3)
    with pytest.raises(ValueError, match="slow part"):
        g2.size_corrected_bar(0.5, None, 3.3)
    hi = g2.size_corrected_bar(0.5, 3.6, 3.3)
    assert hi["persistent"] and hi["threshold"] == 0.5
    with pytest.raises(ValueError):
        g2.size_corrected_bar(float("nan"), 3.6)
    with pytest.raises(ValueError):
        g2.size_corrected_bar(0.1, None, None)


# ------------------------------------------------------------------ bar = max of three terms


@pytest.mark.parametrize(
    ("own_slow", "own_other", "real_null", "bar", "binds"),
    [
        (3.0, 2.9, None, sr.Z, "z"),
        (3.0, 2.9, 3.1, sr.Z, "z"),
        (3.6, 3.3, 3.4, 3.6, "own"),
        (3.3, 3.7, 3.4, 3.7, "own"),
        (3.6, 3.3, 4.1, 4.1, "real_null"),
    ],
)
def test_bar_is_the_largest_of_z_own_and_real_null(
    own_slow: float, own_other: float, real_null: float | None, bar: float, binds: str
) -> None:
    r = g2.size_corrected_bar(0.8, own_slow, own_other, real_null)
    assert r["bar"] == pytest.approx(bar)
    assert r["binds"] == binds
    given = [v for v in r["terms"].values() if v is not None]
    assert r["bar"] == max(given) and r["terms"]["z"] == sr.Z


# ------------------------------------------------------------------ power uses the corrected bar


def test_v2_takes_every_cells_power_against_the_one_corrected_bar() -> None:
    g = _grid()
    r = g2.guard_power_v2(g, 12, "market", 12, 200, probe_draws=200, **KW)
    crits = {c["cell"]: c["null_crit"] for c in r["cells"]}
    assert r["dose_acf1"] >= g2.PERSISTENT_ACF1 and r["bar"]["persistent"]
    assert r["bar"]["own_slow"] == crits["slow20"]
    assert r["bar"]["bar"] == pytest.approx(max(sr.Z, *crits.values()))
    for c in r["cells"]:
        assert c["bar"] == r["bar"]["bar"]
    # recompute one cell's power from its raw draws against the bar
    cd = g2.cell_draws(g, 12, "market", 12, 200, sr.CELLS[0], probe_draws=200, **KW)
    want = float((np.asarray(cd["t_draws"])[2] >= r["bar"]["bar"]).mean())
    assert r["cells"][0]["readings"][1]["t_power_bar"] == want
    assert r["guard"]["power"] == min(
        min(x["t_power_bar"], x["h_power_bar"])
        for c in r["cells"]
        for x in c["readings"]
        if x["pooled_ir"] == 0.30
    )


def test_v2_power_follows_the_bar_not_the_cells_own_value() -> None:
    """A real-null value that raises the bar lowers the power; at a very high bar power is 0."""
    g = _grid()
    base = g2.guard_power_v2(g, 12, "market", 12, 200, probe_draws=200, **KW)
    high = g2.guard_power_v2(g, 12, "market", 12, 200, real_null=50.0, probe_draws=200, **KW)
    assert high["bar"]["binds"] == "real_null" and high["bar"]["bar"] == 50.0
    assert high["real_null_used"] and not base["real_null_used"]
    assert high["guard"]["power"] == 0.0
    low = g2.guard_power_v2(g, 12, "market", 12, 200, real_null=0.0, probe_draws=200, **KW)
    assert low["bar"] == base["bar"] | {
        "terms": base["bar"]["terms"] | {"real_null": 0.0},
        "real_null_used": True,
    }
    assert low["guard"] == base["guard"]


def test_power_at_bar_refuses_a_bar_below_the_cells_floor() -> None:
    cd = g2.cell_draws(_grid(), 12, "market", 12, 200, sr.CELLS[2], probe_draws=200, **KW)
    low = g2.size_corrected_bar(cd["dose_acf1"], cd["null_crit"]) | {"bar": cd["null_crit"] - 0.01}
    with pytest.raises(ValueError, match="floor"):
        g2.power_at_bar(cd, low)
    with pytest.raises(ValueError, match="floor"):
        g2.power_at_bar(cd, g2.size_corrected_bar(cd["dose_acf1"], 4.0) | {"bar": sr.Z - 0.01})


def test_reviewer_break_case_independent_noise_bar_on_persistent_dose_raises() -> None:
    """review-627: acf1 0.72, the Gaussian cell's own value as the bar, no slow cell."""
    g = _grid()
    cd = g2.cell_draws(g, 12, "market", 12, 200, sr.CELLS[0], probe_draws=200, **KW)
    assert cd["dose_acf1"] == pytest.approx(0.72, abs=0.01)
    own = cd["null_crit"]
    with pytest.raises(ValueError, match="slow part"):  # honest dict: no slow value
        g2.size_corrected_bar(cd["dose_acf1"], None, own)
    lied = g2.size_corrected_bar(0.1, None, own)  # dict built on a false acf1
    with pytest.raises(ValueError, match="persistent flag"):
        g2.power_at_bar(cd, lied)
    with pytest.raises(ValueError, match="persistent flag"):
        g2.guard_cell(g, 12, "market", 12, 200, sr.CELLS[0], lied, probe_draws=200, **KW)
    forged = lied | {"persistent": True}  # flag set by hand, still no slow value
    with pytest.raises(ValueError, match="slow-noise"):
        g2.power_at_bar(cd, forged)


def test_a_slow_cell_needs_a_positive_phi() -> None:
    assert g2.is_slow(sr.CELLS[2])
    assert not g2.is_slow({"name": "x", "w_slow": 0.2, "phi_slow": 0.0})
    assert not g2.is_slow(sr.CELLS[0])
    cells = (sr.CELLS[0], {"name": "white", "df": None, "w_slow": 0.2, "phi_slow": 0.0})
    with pytest.raises(ValueError, match="slow part"):
        g2.guard_power_v2(_grid(), 12, "market", 12, 200, cells, probe_draws=200, **KW)


def test_v2_persistent_dose_without_a_slow_cell_raises() -> None:
    with pytest.raises(ValueError, match="slow part"):
        g2.guard_power_v2(_grid(), 12, "market", 12, 200, sr.CELLS[:2], probe_draws=200, **KW)


def test_v2_short_memory_dose_needs_no_slow_cell() -> None:
    r = g2.guard_power_v2(_grid(0.0), 12, "market", 12, 200, sr.CELLS[:2], probe_draws=200, **KW)
    assert not r["bar"]["persistent"] and r["bar"]["own_slow"] is None


def test_v2_stale_cell_needs_its_rows() -> None:
    with pytest.raises(ValueError, match="stale_rows"):
        g2.guard_power_v2(_grid(), 12, "market", 12, 200, ({"name": "stale", "stale": True},))


# ------------------------------------------------------------------ the seed-stable probe default


def test_v2_defaults_to_the_seed_stable_probe() -> None:
    assert g2.PROBE_DRAWS == 50_000
    assert inspect.signature(g2.probe_ratios).parameters["probe_draws"].default == 50_000
    for fn in (g2.guard_power_v2, g2.cell_draws, g2.guard_cell):
        ps = inspect.signature(fn).parameters
        assert ps["probe_draws"].default == 50_000
        assert ps["probe_seed"].default is None  # None: the run seed
