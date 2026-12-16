"""R1's power guard for NEW cards (lane r1-hac-reading-1; CoS rulings (b) and (c) of 2026-12-15).

The rulings (docs/DECISIONS.md, the two newest 2026-12-15 entries; record #614
`research/r1-persistence-map-1.md`, #618 `research/gate-size-persist-1.md`):

- (c) the guard keeps "the lower of two readings": the mean-t reading (i) and the HAC Sharpe
  reading, which replaces reading (ii), the direct Sharpe x sqrt(12). The HAC lag rule is #614
  section 7's option (iv), 12 Bartlett lags (HAC_LAGS; monthly designs only, `hac_sharpe`).
- (b) for a dose with lag-1 autocorrelation >= PERSISTENT_ACF1 (0.5, fixed, not a parameter) the
  bar is the LARGEST of z, the design's own simulated value from a null that keeps the slow part
  of the noise, and the real-null value when one is given (`size_corrected_bar`). The acf1 the
  threshold reads is `powercalib1.pooled_acf1` on the RAW dose grid (`dose_acf1`), not on the
  within-transformed dose; with two-way effects the two can differ, and the raw one is the rule.
- (c)(1) power under the new reading is computed against that bar, never against an
  independent-noise bar: `guard_power_v2` builds the bar from every cell's null first, then takes
  every cell's power against it, and returns the bar it used. `guard_power_v2` is the only public
  route to the new reading; `shortrateuklong1.guard_power` is the old guard, unchanged. The
  helpers `_cell_draws`, `_check_bar`, `_power_at_bar` and `_guard_cell` are private: calling
  these directly bypasses the ruling; cards call guard_power_v2 only.
- Lead choice (review-627, for consistency with W132 / W133, whose carded c was the largest over
  cells): the own value is the largest over ALL cells, slow or not. It is never below ruling (b)'s
  value; for a dose with acf1 below 0.5 it also judges each cell against the largest over cells
  (conservative; no ruling asked for it).
- Hand-over follow-up of #614: the seed-stable 50,000-draw ratio probe is this module's default
  (PROBE_DRAWS), seeded by the run seed. The old guard keeps its 500-draw default and reading (ii),
  so every recorded number reproduces unchanged.

A slow-noise cell is one with w_slow > 0 AND phi_slow > 0 (`is_slow`). The ruling names no minimum
size of the slow part; cards state theirs (the house cell is slow20: w_slow 0.2, phi_slow 0.5).

How to use in a new card (step 1, dose only, synthetic outcomes)::

    import r1guard2 as g2
    res = g2.guard_power_v2(grid, 12, "market", lags, 100_000, cells, seed=seed, workers=3)
    res["guard"]["power"]     # the guard figure: lowest at pooled IR 0.30 over cells, both readings
    res["bar"]["bar"]         # the critical value step 2 is judged against (plus real_null then)
    res["real_null_used"]     # False at step 1 if the real-null value is not known yet

`cells` must include a slow-noise cell (e.g. `shortrateuklong1.CELLS[2]`) when the dose's acf1 is
>= 0.5, or the call raises. A cell marked "stale" needs `stale_rows`. Pass `real_null` when the
real-null value is known; a card that computes it only at step 2 says so (its step-1 power is then
against max(z, own) only) and judges the gate against `size_corrected_bar(...)` with it then.
State on the card that the first PASS under this reading counts only after it has replicated on
separate data (ruling (c)(3)).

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
import r1persist1 as rp  # noqa: E402
import shortrateuklong1 as sr  # noqa: E402

__all__ = [
    "GUARD_IR", "HAC_LAGS", "HAC_PPY", "IRS_POOLED", "MIN_NULL_DRAWS", "PERSISTENT_ACF1",
    "PROBE_DRAWS", "READINGS",
    "dose_acf1", "guard_power_v2", "hac_sharpe", "is_slow", "lowest", "probe_ratios",
    "size_corrected_bar",
]  # fmt: skip
ACF1_TOL = 1e-12  # a bar dict's dose_acf1 must be this dose's to within this
PERSISTENT_ACF1 = 0.5  # ruling (b): fixed 2026-12-15, "not tuned later"; deliberately no argument
PROBE_DRAWS = 50_000  # #614's seed-stable ratio probe (moves the guard by at most 0.4 pp)
# DECISIONS 2026-12-09 (b): at least 100,000 null draws for a guard. With few draws the own value
# (the 1 - 0.10 / 150 quantile) falls below z, so a persistent dose's bar would silently be z
# (invert-627: 20 draws gave own 2.16, bar z, on a dose with acf1 0.92 and the slow20 cell).
MIN_NULL_DRAWS = 100_000
IRS_POOLED = sr.IRS_POOLED  # 0.15 / 0.30 / 0.50
GUARD_IR = 0.30
READINGS = ("mean-t", "HAC Sharpe")
# Lag rule from research/r1-persistence-map-1.md section 7, option "(iv) replaces (ii)" (line 230):
# "Sharpe with a 12-lag long-run variance (Lo 2002)", defined in section 1 (line 72) as "monthly
# mean x 12 / sqrt(12 x 12-lag Bartlett long-run variance of p)" and computed as
# r1persist1.sharpe(..., "iv"): Newey-West Bartlett weights 1 - l / 13, l = 1..12, on the demeaned
# p, normalised by T. #614 mapped monthly designs only, so the reading is defined for ppy 12 only.
HAC_LAGS = 12
HAC_PPY = 12


def is_slow(cell: Mapping[str, Any]) -> bool:
    """A cell whose noise keeps a slow part: a share w_slow > 0 in an AR(1) part whose coefficient
    phi_slow > 0 (phi_slow 0 makes that part white noise). Missing phi_slow is the engine's 0.5."""
    return float(cell.get("w_slow", 0.0)) > 0.0 and float(cell.get("phi_slow", 0.5)) > 0.0


def dose_acf1(dose: np.ndarray) -> float:
    """The measure ruling (b)'s threshold reads: `powercalib1.pooled_acf1` on the raw dose grid."""
    x = np.asarray(dose, dtype=float)
    return pc.pooled_acf1(x, np.isfinite(x))


def size_corrected_bar(
    dose_acf1: float,
    own_slow: float | None,
    own_other: float | None = None,
    real_null: float | None = None,
) -> dict[str, Any]:
    """Ruling (b): the bar a gate is judged against, and power is computed against.

    dose_acf1: the dose's lag-1 autocorrelation (`dose_acf1`). own_slow: the design's own simulated
    null value at the bar quantile from cells whose noise keeps a slow part (the largest over them);
    own_other: the same from the other cells. real_null: the real-null critical value, when given.
    The bar is the largest of z, the own values and the real-null value. With dose_acf1 >=
    PERSISTENT_ACF1 a slow-noise own value is required (ValueError without it). Every value given
    must be a finite number: a NaN would otherwise drop out of the max silently (invert-627)."""
    if not math.isfinite(dose_acf1):
        raise ValueError("dose_acf1 must be finite")
    for name, v in (("own_slow", own_slow), ("own_other", own_other), ("real_null", real_null)):
        if v is not None and not math.isfinite(float(v)):
            raise ValueError(f"{name} must be a finite number when given, not {v!r}")
    persistent = dose_acf1 >= PERSISTENT_ACF1
    if persistent and own_slow is None:
        raise ValueError(
            f"dose acf1 {dose_acf1:.3f} >= {PERSISTENT_ACF1}: the own value must come from a null "
            "that keeps the slow part of the noise (a cell with w_slow > 0 and phi_slow > 0)"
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
        "real_null": real_null,
        "real_null_used": real_null is not None,
        "dose_acf1": float(dose_acf1),
        "persistent": bool(persistent),
        "threshold": PERSISTENT_ACF1,
    }


def hac_sharpe(
    dose: np.ndarray, ppy: int, effects: str, per_market_ir: float, draws: int, seed: int,
    eg: float = 0.40, df: float | None = None, w_slow: float = 0.0, phi_slow: float = 0.5,
    batch: int = 100,
) -> float:  # fmt: skip
    """As `shortrateuklong1.direct_sharpe` (the same draws for the same seed), but each draw's
    implied portfolio p is annualised by its HAC long-run variance: mean(p) / sqrt(LRV_12(p)) x
    sqrt(12), LRV_12 the Newey-West Bartlett long-run variance with HAC_LAGS lags
    (`r1persist1.bartlett_lrv`). As in direct_sharpe, months where no market has a dose are
    dropped before p is formed, so the 12 lags span gaps in the data (e.g. a leg in two spans);
    a card whose grid has such gaps says so."""
    if ppy != HAC_PPY:
        raise ValueError(
            f"the HAC reading is defined for monthly designs only (ppy {HAC_PPY}, {HAC_LAGS} lags, "
            f"r1-persistence-map-1 section 7); ppy {ppy} needs a ruling first"
        )
    x = np.asarray(dose, dtype=float)
    mask = np.isfinite(x)
    tt, mm = x.shape
    rng = np.random.default_rng([seed, tt, mm, 7])
    cell = pc.Cell("helper", eg, 0.0, df, w_slow, phi_slow)
    sig = pc.noise_sd(pc.synth_noise(rng, tt, mm, 100, cell, ppy), mask, effects)
    beta = per_market_ir / math.sqrt(ppy) * sig
    d0 = pc.within(np.where(mask, x, 0.0)[:, :, None], mask, effects)
    d0 = d0 / np.sqrt((d0 * d0).sum() / mask.sum())
    rows = mask.any(axis=1)
    out = []
    for start in range(0, draws, batch):
        s = min(batch, draws - start)
        e = pc.synth_noise(rng, tt, mm, s, cell, ppy)
        y = beta * d0 + np.where(mask[:, :, None], e, 0.0)
        p = (d0 * y).sum(axis=1)[rows]  # (T_rows, s)
        pd = p - p.mean(axis=0)
        lrv = rp.bartlett_lrv(pd, pd, HAC_LAGS)
        out.append(p.mean(axis=0) / np.sqrt(lrv) * math.sqrt(ppy))
    return float(np.concatenate(out).mean())


def probe_ratios(
    dose: np.ndarray, ppy: int, lags: int, effects: str, cell: Mapping[str, Any],
    probe_draws: int = PROBE_DRAWS, probe_seed: int = sr.SEED,
) -> tuple[float, float]:  # fmt: skip
    """The two plant ratios at per-market IR 0.30: mean-t yardstick / 0.30 (as
    `shortrateuklong1.probe_ratios`, seed probe_seed + 1) and HAC Sharpe / 0.30 (seed
    probe_seed + 2, the draws the old guard used for the direct Sharpe)."""
    kw = sr._cell_kw(ppy, lags, effects, cell)
    probe = pc.design_power(dose, irs=(0.0, 0.30), draws=probe_draws, seed=probe_seed + 1, **kw)
    ratio_t = probe["rows"][1]["yardstick_ir"] / 0.30
    sk = {k: kw[k] for k in ("eg", "df", "w_slow", "phi_slow")}
    ratio_h = hac_sharpe(dose, ppy, effects, 0.30, probe_draws, probe_seed + 2, **sk) / 0.30
    return float(ratio_t), float(ratio_h)


def _cell_draws(
    dose: np.ndarray, ppy: int, effects: str, lags: int, null_draws: int, cell: Mapping[str, Any],
    draws: int = sr.DRAWS, seed: int = sr.SEED, probe_draws: int = PROBE_DRAWS,
    probe_seed: int | None = None,
) -> dict[str, Any]:  # fmt: skip
    """Private (calling it directly bypasses the ruling; cards call guard_power_v2 only). One
    cell's raw material, NO power: the two plant ratios (`probe_ratios`, probe seed None:
    the run seed), the cell's own simulated null value (`null_draws` draws at 0.10 / MECHANISMS),
    the dose's acf1 and the true-calendar t draws per plant, on the old guard's streams (only the
    second plant ratio differs). The stale cell's noise switch is the caller's (`guard_power_v2`
    handles it)."""
    if null_draws <= 0:
        raise ValueError("the guard needs the design's own simulated null value (null_draws > 0)")
    kw = sr._cell_kw(ppy, lags, effects, cell)
    ps = seed if probe_seed is None else probe_seed
    ratio_t, ratio_h = probe_ratios(dose, ppy, lags, effects, cell, probe_draws, ps)
    irs = (0.0, *(v / ratio_t for v in IRS_POOLED), *(v / ratio_h for v in IRS_POOLED))
    res = pc.design_power(
        dose, irs=irs, draws=draws, seed=seed, null_draws=null_draws, keep_t=True, **kw
    )
    return {
        "cell": cell["name"],
        "slow": is_slow(cell),
        "dose_acf1": dose_acf1(dose),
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


def _check_bar(cd: Mapping[str, Any], bar: Mapping[str, Any]) -> float:
    """Private (calling it directly bypasses the ruling; cards call guard_power_v2 only). Validate
    a `size_corrected_bar` dict for one cell's draws and return the bar value. Raises if the dict's
    dose_acf1 is not this dose's, if its bar is not the max of z and its own_slow, own_other and
    real_null fields, if its persistent flag differs from dose_acf1(dose) >= PERSISTENT_ACF1, if
    a persistent dose's bar has no slow-noise own value, or if the bar is below z or this cell's
    own value."""
    if not isinstance(bar, Mapping):
        raise TypeError("bar must be the dict size_corrected_bar returns, not a number")
    acf = bar.get("dose_acf1")
    if acf is None or not abs(float(acf) - float(cd["dose_acf1"])) <= ACF1_TOL:
        raise ValueError(
            f"bar's dose_acf1 {acf} is not this dose's raw-grid pooled_acf1 {cd['dose_acf1']!r}"
        )
    terms = [sr.Z, *(bar.get(k) for k in ("own_slow", "own_other", "real_null"))]
    want_bar = max(float(v) for v in terms if v is not None)
    if float(bar["bar"]) != want_bar:
        raise ValueError(
            f"bar {bar['bar']} is not max(z, own_slow, own_other, real_null) = {want_bar} from "
            "the dict's own fields"
        )
    want = cd["dose_acf1"] >= PERSISTENT_ACF1
    if bool(bar.get("persistent")) != want:
        raise ValueError(
            f"bar's persistent flag {bar.get('persistent')} does not match the dose "
            f"(acf1 {cd['dose_acf1']:.3f}, threshold {PERSISTENT_ACF1})"
        )
    if want and bar.get("own_slow") is None:
        raise ValueError("persistent dose: the bar needs an own value from a slow-noise null")
    b = float(bar["bar"])
    floor = max(sr.Z, float(cd["null_crit"]))
    if b < floor - 1e-12:
        raise ValueError(f"bar {b:.4f} is below this cell's floor {floor:.4f} (z, own value)")
    return b


def _power_at_bar(cd: Mapping[str, Any], bar: Mapping[str, Any]) -> dict[str, Any]:
    """Private (calling it directly bypasses the ruling; cards call guard_power_v2 only). One
    cell's power by both readings at pooled IR 0.15 / 0.30 / 0.50 against the bar of a
    `size_corrected_bar` dict, validated by `_check_bar`."""
    b = _check_bar(cd, bar)
    t = np.asarray(cd["t_draws"])
    n = len(IRS_POOLED)
    keep = ("cell", "slow", "dose_acf1", "ratio_t", "ratio_h", "null_crit", "years", "rows_n",
            "probe_draws", "probe_seed")  # fmt: skip
    out: dict[str, Any] = {k: cd[k] for k in keep}
    out["second_reading"] = "hac"
    out["bar"] = b
    out["real_null_used"] = bool(bar.get("real_null_used", False))
    out["readings"] = []
    for j, ir in enumerate(IRS_POOLED):
        a, h = 1 + j, 1 + n + j
        out["readings"].append({"pooled_ir": ir,
                                "t_per_market_ir": cd["irs"][a], "t_mean_t": cd["mean_t"][a],
                                "t_power_bar": float((t[a] >= b).mean()),
                                "h_per_market_ir": cd["irs"][h], "h_mean_t": cd["mean_t"][h],
                                "h_power_bar": float((t[h] >= b).mean())})  # fmt: skip
    return out


def _guard_cell(
    dose: np.ndarray, ppy: int, effects: str, lags: int, null_draws: int, cell: Mapping[str, Any],
    bar: Mapping[str, Any], draws: int = sr.DRAWS, seed: int = sr.SEED,
    probe_draws: int = PROBE_DRAWS, probe_seed: int | None = None,
) -> dict[str, Any]:  # fmt: skip
    """Private (calling it directly bypasses the ruling; cards call guard_power_v2 only). One
    cell against a bar fixed beforehand (a `size_corrected_bar` dict, e.g. rebuilt from the
    values pinned on a card), validated against this dose by `_check_bar`."""
    cd = _cell_draws(
        dose, ppy, effects, lags, null_draws, cell, draws, seed, probe_draws, probe_seed
    )
    return _power_at_bar(cd, bar)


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
        return _cell_draws(dose, ppy, effects, lags, nd, cell, draws, seed, pdr, pse)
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
    bar. Simulates every cell's null and draws (`_cell_draws`, in `workers` processes, set
    explicitly), builds the bar (`size_corrected_bar`: z, the largest own value over all cells
    with the slow-noise cells' value required for a persistent dose, `real_null`), then takes
    every cell's power against that one bar. Returns the dose acf1, the bar with its terms,
    `real_null_used`, every cell's readings, and `guard`: the lowest power at pooled IR 0.30 (the
    figure the 0.70 floor reads). null_draws must be at least MIN_NULL_DRAWS (100,000)."""
    if null_draws < MIN_NULL_DRAWS:
        raise ValueError(
            f"null_draws {null_draws}: a guard needs at least {MIN_NULL_DRAWS:,} null draws "
            "(DECISIONS 2026-12-09 (b)); fewer let the own value fall below z unseen"
        )
    if real_null is not None and not math.isfinite(float(real_null)):
        raise ValueError(f"real_null must be a finite number when given, not {real_null!r}")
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
    per_cell = [_power_at_bar(r, bar) for r in raw]
    return {
        "second_reading": "hac",
        "hac_lags": HAC_LAGS,
        "readings": list(READINGS),
        "dose_acf1": acf1,
        "bar": bar,
        "real_null_used": bar["real_null_used"],
        "cells": per_cell,
        "guard": lowest(per_cell),
        "draws": draws,
        "seed": seed,
        "null_draws": null_draws,
        "probe_draws": probe_draws,
        "probe_seed": seed if probe_seed is None else probe_seed,
    }
