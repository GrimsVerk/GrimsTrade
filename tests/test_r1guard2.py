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


def test_old_guard_power_defaults_reproduce_pinned_figures() -> None:
    """Computed on main 5eb2e15d before this lane changed any code: the default call is the old
    guard (reading (ii), 500-draw probe) to the last digit."""
    r = sr.guard_power(_grid(), 12, "market", 12, 200, sr.CELLS[2], **KW)
    assert r["ratio_t"] == pytest.approx(1.00062574488532, rel=1e-12)
    assert r["ratio_s"] == pytest.approx(0.9785541555171, rel=1e-12)
    assert r["null_crit"] == pytest.approx(3.7546436491942328, rel=1e-12)
    x = r["readings"][1]
    assert x["pooled_ir"] == 0.30
    assert x["s_mean_t"] == pytest.approx(0.9483183545067173, rel=1e-12)
    assert x["t_power_crit"] == pytest.approx(1 / 60) and x["s_power_crit"] == pytest.approx(1 / 60)
    assert "second_reading" not in r and "bar" not in r  # old output keys unchanged
    explicit = sr.guard_power(
        _grid(), 12, "market", 12, 200, sr.CELLS[2], second_reading="direct", **KW
    )
    assert explicit == r


def test_old_probe_ratios_default_is_direct_sharpe() -> None:
    got = sr.probe_ratios(_grid(), 12, 12, "market", sr.CELLS[2], 200, 99)
    assert got == pytest.approx((0.9899256092718649, 0.882221615911641), rel=1e-12)
    assert sr.probe_ratios(_grid(), 12, 12, "market", sr.CELLS[2], 200, 99, second="direct") == got


def test_old_guard_power_probe_default_stays_500() -> None:
    assert inspect.signature(sr.guard_power).parameters["probe_draws"].default == 500
    assert inspect.signature(sr.guard_power).parameters["second_reading"].default == "direct"


# ------------------------------------------------------------------ the reading switch


def test_hac_reading_shares_mean_t_and_changes_only_the_second_ratio() -> None:
    g = _grid()
    d = sr.probe_ratios(g, 12, 12, "market", sr.CELLS[2], 200, 99, second="direct")
    h = sr.probe_ratios(g, 12, 12, "market", sr.CELLS[2], 200, 99, second="hac")
    assert h[0] == d[0]
    assert h[1] != d[1]
    with pytest.raises(ValueError):
        sr.probe_ratios(g, 12, 12, "market", sr.CELLS[2], 200, 99, second="annual")


def test_hac_sharpe_lower_than_direct_under_slow_noise_and_persistent_dose() -> None:
    """The point of ruling (c): with a slow noise part and a persistent dose the implied portfolio
    is serially correlated, so its long-run variance exceeds its variance and the HAC Sharpe of
    the same plant is lower than the direct Sharpe (same draws for the same seed)."""
    g = _grid(0.9, 600)
    kw = {"w_slow": 0.2, "phi_slow": 0.5}
    d = sr.direct_sharpe(g, 12, "market", 0.30, 200, 3, **kw)
    h = sr.hac_sharpe(g, 12, "market", 0.30, 200, 3, **kw)
    assert h < 0.9 * d


def test_hac_sharpe_close_to_direct_with_independent_noise_and_dose() -> None:
    g = _grid(0.0, 600)
    d = sr.direct_sharpe(g, 12, "market", 0.30, 300, 3)
    h = sr.hac_sharpe(g, 12, "market", 0.30, 300, 3)
    assert h == pytest.approx(d, rel=0.05)


def test_hac_lag_rule_is_section_7s_and_monthly_only() -> None:
    assert sr.HAC_LAGS == 12 and sr.HAC_PPY == 12
    with pytest.raises(ValueError, match="monthly"):
        sr.hac_sharpe(np.ones((20, 1)), 1, "market", 0.30, 10, 1)


def test_guard_power_hac_needs_the_bar_and_direct_refuses_one() -> None:
    g = _grid()
    with pytest.raises(ValueError, match="size-corrected bar"):
        sr.guard_power(g, 12, "market", 12, 200, sr.CELLS[2], second_reading="hac", **KW)
    with pytest.raises(ValueError, match="HAC reading only"):
        sr.guard_power(g, 12, "market", 12, 200, sr.CELLS[2], bar=4.0, **KW)
    with pytest.raises(ValueError):
        sr.guard_power(g, 12, "market", 12, 200, sr.CELLS[2], second_reading="iii", **KW)


def test_guard_power_hac_equals_new_module_cell() -> None:
    g = _grid()
    a = sr.guard_power(g, 12, "market", 12, 200, sr.CELLS[2], second_reading="hac", bar=5.0, **KW)
    b = g2.guard_cell(g, 12, "market", 12, 200, sr.CELLS[2], 5.0, probe_draws=500, **KW)
    assert a == b
    assert a["second_reading"] == "hac" and a["bar"] == 5.0
    assert set(a["readings"][0]) >= {"t_power_bar", "h_power_bar"}
    assert "s_power_crit" not in a["readings"][0]  # old lowest() cannot read it by mistake


# ------------------------------------------------------------------ the threshold constant


def test_threshold_is_a_fixed_constant() -> None:
    assert g2.PERSISTENT_ACF1 == 0.5
    for fn in (g2.size_corrected_bar, g2.guard_power_v2, g2.cell_draws, g2.power_at_bar):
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


# ------------------------------------------------------------------ the bar is the max of three terms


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
    assert high["guard"]["power"] == 0.0
    low = g2.guard_power_v2(g, 12, "market", 12, 200, real_null=0.0, probe_draws=200, **KW)
    assert low["bar"] == base["bar"] | {"terms": base["bar"]["terms"] | {"real_null": 0.0}}
    assert low["guard"] == base["guard"]


def test_power_at_bar_refuses_an_independent_noise_or_lower_bar() -> None:
    cd = g2.cell_draws(_grid(), 12, "market", 12, 200, sr.CELLS[2], probe_draws=200, **KW)
    with pytest.raises(ValueError, match="size-corrected"):
        g2.power_at_bar(cd, cd["null_crit"] - 0.01)
    with pytest.raises(ValueError):
        g2.power_at_bar(cd, sr.Z - 0.01)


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
    for fn in (g2.guard_power_v2, g2.cell_draws, g2.guard_cell):
        ps = inspect.signature(fn).parameters
        assert ps["probe_draws"].default == 50_000
        assert ps["probe_seed"].default is None  # None: the run seed
