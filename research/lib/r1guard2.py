"""R1's power guard for NEW cards (lane r1-hac-reading-1; CoS rulings (b) and (c) of 2026-12-15).

The rulings (docs/DECISIONS.md, the two newest 2026-12-15 entries; record #614
`research/r1-persistence-map-1.md`, #618 `research/gate-size-persist-1.md`):

- (c) the guard keeps "the lower of two readings": the mean-t reading (i) and the HAC Sharpe
  reading, which replaces reading (ii), the direct Sharpe x sqrt(12). The HAC lag rule is #614
  section 7's option (iv), 12 Bartlett lags (`shortrateuklong1.HAC_LAGS`; monthly designs only).
- (b) for a dose with lag-1 autocorrelation >= PERSISTENT_ACF1 (0.5, fixed, not a parameter) the
  bar is the LARGEST of z, the design's own simulated value from a null that keeps the slow part
  of the noise, and the real-null value when one is given (`size_corrected_bar`).
- (c)(1) power under the new reading is computed against that bar, never against an
  independent-noise bar: `guard_power_v2` builds the bar from every cell's null first, then takes
  every cell's power against it, and returns the bar it used.
- Hand-over follow-up of #614: the seed-stable 50,000-draw ratio probe is this entry point's
  default (PROBE_DRAWS), seeded by the run seed. The old `shortrateuklong1.guard_power` keeps its
  500-draw default and reading (ii), so every recorded number reproduces unchanged.

How to use in a new card (step 1, dose only, synthetic outcomes)::

    import r1guard2 as g2
    res = g2.guard_power_v2(grid, 12, "market", lags, 100_000, cells, seed=seed, workers=3)
    res["guard"]["power"]     # the guard figure: lowest at pooled IR 0.30 over cells, both readings
    res["bar"]["bar"]         # the critical value step 2 is judged against (plus real_null then)

`cells` must include a slow-noise cell (w_slow > 0, e.g. `shortrateuklong1.CELLS[2]`) when the
dose's acf1 is >= 0.5, or the call raises. A cell marked "stale" needs `stale_rows`. Pass
`real_null` when the real-null value is known; a card that computes it only at step 2 says so and
judges the gate against `size_corrected_bar(...)` with it then. State on the card that the first
PASS under this reading counts only after it has replicated on separate data (ruling (c)(3)).

Offline tests: tests/test_r1guard2.py.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import powercalib1 as pc  # noqa: E402
import shortrateuklong1 as sr  # noqa: E402

PERSISTENT_ACF1 = 0.5  # ruling (b): fixed 2026-12-15, "not tuned later"; deliberately no argument
PROBE_DRAWS = 50_000  # #614's seed-stable ratio probe (moves the guard by at most 0.4 pp)
IRS_POOLED = sr.IRS_POOLED  # 0.15 / 0.30 / 0.50
GUARD_IR = 0.30
READINGS = ("mean-t", "HAC Sharpe")


def is_slow(cell: Mapping[str, Any]) -> bool:
    """A cell whose noise keeps a slow part (a share w_slow > 0 in a slow AR(1) part)."""
    return float(cell.get("w_slow", 0.0)) > 0.0


def size_corrected_bar(
    dose_acf1: float,
    own_slow: float | None,
    own_other: float | None = None,
    real_null: float | None = None,
) -> dict[str, Any]:
    """Ruling (b): the bar a gate is judged against, and power is computed against.

    dose_acf1: the dose's lag-1 autocorrelation (`powercalib1.pooled_acf1`). own_slow: the
    design's own simulated null value at the bar quantile from cells whose noise keeps a slow part
    (the largest over them); own_other: the same from the other cells (R1's floor already takes
    every cell). real_null: the real-null critical value, when given. The bar is the largest of z,
    the own value(s) and the real-null value. With dose_acf1 >= PERSISTENT_ACF1 a slow-noise own
    value is required (ValueError without it). The threshold is the module constant only."""
    if not math.isfinite(dose_acf1):
        raise ValueError("dose_acf1 must be finite")
    persistent = dose_acf1 >= PERSISTENT_ACF1
    if persistent and own_slow is None:
        raise ValueError(
            f"dose acf1 {dose_acf1:.3f} >= {PERSISTENT_ACF1}: the own value must come from a null "
            "that keeps the slow part of the noise (a cell with w_slow > 0)"
        )
    owns = [v for v in (own_slow, own_other) if v is not None]
    if not owns:
        raise ValueError("R1 needs the design's own simulated null value (at least one cell)")
    terms: dict[str, float | None] = {"z": sr.Z, "own": max(owns), "real_null": real_null}
    given = {k: float(v) for k, v in terms.items() if v is not None}
    binds = max(given, key=lambda k: given[k])
    return {
        "bar": given[binds],
        "binds": binds,
        "terms": terms,
        "own_slow": own_slow,
        "own_other": own_other,
        "dose_acf1": float(dose_acf1),
        "persistent": bool(persistent),
        "threshold": PERSISTENT_ACF1,
    }


def dose_acf1(dose: np.ndarray) -> float:
    x = np.asarray(dose, dtype=float)
    return pc.pooled_acf1(x, np.isfinite(x))


def cell_draws(
    dose: np.ndarray, ppy: int, effects: str, lags: int, null_draws: int, cell: Mapping[str, Any],
    draws: int = sr.DRAWS, seed: int = sr.SEED, probe_draws: int = PROBE_DRAWS,
    probe_seed: int | None = None,
) -> dict[str, Any]:  # fmt: skip
    """One cell's raw material, NO power: the two plant ratios (mean-t and HAC Sharpe, probe of
    `probe_draws` draws seeded by probe_seed, None: seed), the cell's own simulated null value
    (`null_draws` draws at 0.10 / MECHANISMS) and the true-calendar t draws per plant, on the same
    streams as `shortrateuklong1.guard_power` (only the second plant ratio differs). The stale
    cell's noise switch (`cabinetuklong1.set_stale`) is the caller's, as for guard_power."""
    if null_draws <= 0:
        raise ValueError("the guard needs the design's own simulated null value (null_draws > 0)")
    kw = sr._cell_kw(ppy, lags, effects, cell)
    ps = seed if probe_seed is None else probe_seed
    ratio_t, ratio_h = sr.probe_ratios(
        dose, ppy, lags, effects, cell, probe_draws, ps, second="hac"
    )
    irs = (0.0, *(v / ratio_t for v in IRS_POOLED), *(v / ratio_h for v in IRS_POOLED))
    res = pc.design_power(
        dose, irs=irs, draws=draws, seed=seed, null_draws=null_draws, keep_t=True, **kw
    )
    return {
        "cell": cell["name"],
        "slow": is_slow(cell),
        "ratio_t": ratio_t,
        "ratio_h": ratio_h,
        "null_crit": res["null_crit"],
        "years": res["dose"]["years"],
        "rows_n": int(np.isfinite(np.asarray(dose, dtype=float)).sum()),
        "irs": irs,
        "mean_t": [r["mean_t"] for r in res["rows"]],
        "t_draws": res["t_draws"],
        "probe_draws": probe_draws,
        "probe_seed": ps,
    }


def power_at_bar(cd: Mapping[str, Any], bar: float) -> dict[str, Any]:
    """One cell's power by both readings at pooled IR 0.15 / 0.30 / 0.50 against `bar`. Refuses a
    bar below z or below this cell's own null value: that is not a size-corrected bar."""
    floor = max(sr.Z, float(cd["null_crit"]))
    if bar < floor - 1e-12:
        raise ValueError(
            f"bar {bar:.4f} is below this cell's floor {floor:.4f} (max of z and its own null "
            "value): power is taken against the size-corrected bar only"
        )
    t = np.asarray(cd["t_draws"])
    n = len(IRS_POOLED)
    keep = ("cell", "slow", "ratio_t", "ratio_h", "null_crit", "years", "rows_n", "probe_draws",
            "probe_seed")  # fmt: skip
    out: dict[str, Any] = {k: cd[k] for k in keep}
    out["second_reading"] = "hac"
    out["bar"] = float(bar)
    out["readings"] = []
    for j, ir in enumerate(IRS_POOLED):
        a, b = 1 + j, 1 + n + j
        out["readings"].append({"pooled_ir": ir,
                                "t_per_market_ir": cd["irs"][a], "t_mean_t": cd["mean_t"][a],
                                "t_power_bar": float((t[a] >= bar).mean()),
                                "h_per_market_ir": cd["irs"][b], "h_mean_t": cd["mean_t"][b],
                                "h_power_bar": float((t[b] >= bar).mean())})  # fmt: skip
    return out


def guard_cell(
    dose: np.ndarray, ppy: int, effects: str, lags: int, null_draws: int, cell: Mapping[str, Any],
    bar: float, draws: int = sr.DRAWS, seed: int = sr.SEED, probe_draws: int = PROBE_DRAWS,
    probe_seed: int | None = None,
) -> dict[str, Any]:  # fmt: skip
    """One cell against a bar fixed beforehand (e.g. pinned on a card); as
    `shortrateuklong1.guard_power(..., second_reading="hac", bar=bar)` with this module's probe."""
    cd = cell_draws(
        dose, ppy, effects, lags, null_draws, cell, draws, seed, probe_draws, probe_seed
    )
    return power_at_bar(cd, bar)


def lowest(cells: Sequence[Mapping[str, Any]], ir: float = GUARD_IR) -> dict[str, Any]:
    """The guard figure: the lowest power at pooled IR `ir` over cells and both readings."""
    best: dict[str, Any] = {"power": 2.0}
    for c in cells:
        for x in c["readings"]:
            if abs(x["pooled_ir"] - ir) > 1e-12:
                continue
            for key, lab in (("t_power_bar", READINGS[0]), ("h_power_bar", READINGS[1])):
                if x[key] < best["power"]:
                    best = {"power": x[key], "cell": c["cell"], "reading": lab}
    return best


def _cell_job(args: tuple[Any, ...]) -> dict[str, Any]:
    dose, ppy, effects, lags, nd, cell, draws, seed, pdr, pse, stale_rows = args
    stale = bool(cell.get("stale"))
    if stale:
        import cabinetuklong1 as cab

        cab.set_stale(stale_rows)
    try:
        return cell_draws(dose, ppy, effects, lags, nd, cell, draws, seed, pdr, pse)
    finally:
        if stale:
            cab.set_stale(None)


def guard_power_v2(
    dose: np.ndarray, ppy: int, effects: str, lags: int, null_draws: int,
    cells: Sequence[Mapping[str, Any]] = sr.CELLS, real_null: float | None = None,
    draws: int = sr.DRAWS, seed: int = sr.SEED, probe_draws: int = PROBE_DRAWS,
    probe_seed: int | None = None, stale_rows: np.ndarray | None = None, workers: int = 1,
) -> dict[str, Any]:  # fmt: skip
    """R1's guard for new cards: mean-t and HAC Sharpe readings, power against the size-corrected
    bar. Simulates every cell's null and draws (`cell_draws`, in `workers` processes, set
    explicitly), builds the bar (`size_corrected_bar`: z, the largest own value over the cells
    with the slow-noise cells' value required for a persistent dose, `real_null`), then takes
    every cell's power against that one bar. Returns the dose acf1, the bar with its terms,
    every cell's readings, and `guard`: the lowest power at pooled IR 0.30 (the figure the 0.70
    floor reads)."""
    if not cells:
        raise ValueError("at least one noise cell")
    if any(c.get("stale") for c in cells) and stale_rows is None:
        raise ValueError("a stale cell needs stale_rows (bool mask over the grid)")
    acf1 = dose_acf1(dose)
    jobs = [
        (dose, ppy, effects, lags, null_draws, dict(c), draws, seed, probe_draws, probe_seed,
         stale_rows)
        for c in cells
    ]  # fmt: skip
    if workers > 1:  # pragma: no cover - processes
        from multiprocessing import get_context

        with get_context("spawn").Pool(min(workers, len(jobs))) as pool:
            raw = pool.map(_cell_job, jobs, chunksize=1)
    else:
        raw = [_cell_job(j) for j in jobs]
    slow = [r["null_crit"] for r in raw if r["slow"]]
    other = [r["null_crit"] for r in raw if not r["slow"]]
    bar = size_corrected_bar(
        acf1, max(slow) if slow else None, max(other) if other else None, real_null
    )
    per_cell = [power_at_bar(r, bar["bar"]) for r in raw]
    return {
        "second_reading": "hac",
        "hac_lags": sr.HAC_LAGS,
        "readings": list(READINGS),
        "dose_acf1": acf1,
        "bar": bar,
        "cells": per_cell,
        "guard": lowest(per_cell),
        "draws": draws,
        "seed": seed,
        "null_draws": null_draws,
        "probe_draws": probe_draws,
        "probe_seed": seed if probe_seed is None else probe_seed,
    }
