# ruff: noqa: E501  (long table rows)
"""Lane power-calib-1: does the analytic power formula P = Phi(IR x sqrt(N_eff) / 1.08 - z) predict
what our panel gates really find? Card: research/cards/power-calib-1.md (pushed before any number).

Synthetic panels only: no market data, no cache, no outcome of any gate. A known IR is planted in
balanced panels shaped like R106 / W125 / W126 / W127 / W128 (markets, years, dose rho and c, period
effects, house DK t and lags, earlier-dose shifts, the #284 kill condition), and the rejection rate is
measured against the formula the cards use.

IR (card): the annual Sharpe, in one market, of a position equal to the standardized dose as it
enters the fit (after the design's effects), against the outcome's residual noise. Planted per
period: y = s x sigma_e x d~ + e, s = IR / sqrt(periods per year).

    uv run python -I research/lib/powercalib1.py run      # -> results/power-calib-1.json (2 processes)
    uv run python -I research/lib/powercalib1.py report   # -> results/power-calib-1.md

`design_power(dose, ...)` is the helper a card can call on its own dose grid (dose only: synthetic
noise, never an outcome, never a gate's t). Offline tests: tests/test_powercalib1.py.
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

RESULTS = Path(__file__).resolve().parents[1] / "results"
ND = NormalDist()
MECHANISMS = 150  # research/gate-null.md on main 24681687
Z = ND.inv_cdf(1 - 0.10 / MECHANISMS)  # 3.209
K = 1.08  # power-map-1's SE inflation, as every card uses it
IRS = (0.0, 0.15, 0.30, 0.50)
SEED = 4242
DRAWS = 1000
WORKERS = 2

# ------------------------------------------------------------------ the analytic formula


def formula_power(ir: float, n_eff: float, z: float = Z, k: float = K) -> float:
    """P = Phi(IR x sqrt(N_eff) / k - z)."""
    return ND.cdf(ir * math.sqrt(max(n_eff, 0.0)) / k - z)


def formula_n_eff(rows: float, rho: float, years: float, m_eff: float) -> float:
    """N_eff = min(rows x (1 - rho) / (1 + rho), years x M_eff)."""
    cap = rows * (1.0 - rho) / (1.0 + rho)
    return min(cap, years * m_eff)


def m_eff_mean_corr(m: float, c: float) -> float:
    """M / (1 + (M - 1) c), c clipped at 0 (a negative mean correlation never buys more than M)."""
    return m / (1.0 + (m - 1.0) * max(c, 0.0))


def participation_ratio(corr: np.ndarray) -> float:
    """(trace C)^2 / sum C_ij^2 of a correlation matrix (NaN entries ignored)."""
    c = np.nan_to_num(corr, nan=0.0)
    return float(np.trace(c) ** 2 / (c * c).sum())


# ------------------------------------------------------------------ panel algebra (masked)


def within(
    x: np.ndarray, mask: np.ndarray, effects: str, tol: float = 1e-11, max_iter: int = 500
) -> np.ndarray:
    """x (T, M, S) -> minus market means ("market") or two-way demeaned ("two-way", alternating
    projections, exact in one pass on a balanced mask), on the rows of mask (T, M); 0 elsewhere."""
    m3 = mask[:, :, None]
    out = np.where(m3, x, 0.0)
    cnt_i = np.maximum(mask.sum(axis=0), 1)[None, :, None]
    cnt_t = np.maximum(mask.sum(axis=1), 1)[:, None, None]
    out = np.where(m3, out - out.sum(axis=0, keepdims=True) / cnt_i, 0.0)
    if effects == "market":
        return out
    if effects != "two-way":
        raise ValueError(f"effects: {effects!r}")
    for _ in range(max_iter):
        pm = out.sum(axis=1, keepdims=True) / cnt_t
        out = np.where(m3, out - pm, 0.0)
        mm = out.sum(axis=0, keepdims=True) / cnt_i
        out = np.where(m3, out - mm, 0.0)
        if max(float(np.abs(pm).max()), float(np.abs(mm).max())) < tol:
            break
    return out


def dk_bt(z: np.ndarray, y: np.ndarray, lags: int) -> tuple[np.ndarray, np.ndarray]:
    """(b, t) per draw of the within-transformed y (T, M, S) on the within-transformed z (T, M, S),
    Driscoll-Kraay by period, Bartlett lags, no small-sample factor (gatenull5.dk_t's formula)."""
    sxx = (z * z).sum(axis=(0, 1))
    b = (z * y).sum(axis=(0, 1)) / sxx
    g = (z * (y - z * b)).sum(axis=1)  # (T, S)
    v = (g * g).sum(axis=0)
    for lag in range(1, lags + 1):
        v = v + 2 * (1 - lag / (lags + 1)) * (g[lag:] * g[:-lag]).sum(axis=0)
    t = np.where(v > 0, b * sxx / np.sqrt(np.where(v > 0, v, 1.0)), np.nan)
    return b, t


def calendars_bt(
    doses: Sequence[np.ndarray],
    masks: Sequence[np.ndarray],
    e: np.ndarray,
    betas: Sequence[float],
    effects: str,
    lags: int,
) -> tuple[np.ndarray, np.ndarray]:
    """(b, t), each (len(betas), S, len(doses)). doses[0] is the true calendar's raw dose, the rest
    earlier-dose calendars (T, M, S or 1); masks[j] the rows of calendar j (a subset of masks[0]).
    The plant: y = beta x d~ + e on masks[0]'s rows, d~ the true entering dose at unit SD per draw."""
    m0 = masks[0]
    d0 = within(doses[0], m0, effects)
    n0 = m0.sum()
    d0 = d0 / np.sqrt((d0 * d0).sum(axis=(0, 1), keepdims=True) / n0)
    s = max(e.shape[2], d0.shape[2])
    nb, nk = len(betas), len(doses)
    bs = np.empty((nb, s, nk))
    ts = np.empty((nb, s, nk))
    cache: dict[bytes, tuple[np.ndarray, np.ndarray]] = {}
    for j, (x, mk) in enumerate(zip(doses, masks, strict=True)):
        key = np.packbits(mk).tobytes()
        if key not in cache:
            cache[key] = (within(d0, mk, effects), within(e, mk, effects))
        a, ee = cache[key]
        zz = within(x, mk, effects)
        for i, beta in enumerate(betas):
            b, t = dk_bt(zz, beta * a + ee, lags)
            bs[i, :, j] = b
            ts[i, :, j] = t
    return bs, ts


# ------------------------------------------------------------------ dose statistics (formula inputs)


def pooled_acf1(x: np.ndarray, mask: np.ndarray) -> float:
    """Pooled within-market lag-1 autocorrelation of a dose grid (T, M): each market demeaned over
    its defined periods, pairs where both periods are defined."""
    num = den = 0.0
    for j in range(x.shape[1]):
        mk = mask[:, j]
        if mk.sum() < 3:
            continue
        v = np.where(mk, x[:, j] - x[mk, j].mean(), 0.0)
        both = mk[1:] & mk[:-1]
        num += float((v[1:] * v[:-1] * both).sum())
        den += float((v * v).sum())
    return num / den if den > 0 else math.nan


def corr_matrix(x: np.ndarray, mask: np.ndarray, min_common: int = 20) -> np.ndarray:
    """Pairwise correlations of the markets' doses on their common periods (NaN if fewer than
    min_common); 1 on the diagonal."""
    nm = x.shape[1]
    c = np.full((nm, nm), np.nan)
    for a in range(nm):
        c[a, a] = 1.0
        for b in range(a + 1, nm):
            both = mask[:, a] & mask[:, b]
            if both.sum() < min_common:
                continue
            u = x[both, a] - x[both, a].mean()
            w = x[both, b] - x[both, b].mean()
            den = math.sqrt(float((u * u).sum() * (w * w).sum()))
            c[a, b] = c[b, a] = float((u * w).sum()) / den if den > 0 else math.nan
    return c


@dataclass
class DoseStats:
    rows: int
    years: float
    m: int
    rho_raw: float
    c_raw: float
    rho_in: float  # entering dose (after the design's effects)
    pr_in: float  # participation ratio of the entering dose's correlation matrix

    def n_eff_f1(self) -> float:
        """Method F1 (W125 / W127 / W128 / R106 cards): raw rho, raw mean pairwise c."""
        return formula_n_eff(
            self.rows, self.rho_raw, self.years, m_eff_mean_corr(self.m, self.c_raw)
        )

    def n_eff_f2(self) -> float:
        """Method F2 (W126 card): entering rho, participation ratio of the entering dose."""
        return formula_n_eff(self.rows, self.rho_in, self.years, self.pr_in)


def dose_stats(x: np.ndarray, mask: np.ndarray, ppy: int, effects: str) -> DoseStats:
    """The card methods' inputs from one dose grid (T, M), NaN / mask where missing."""
    xr = np.where(mask, x, 0.0)
    xi = within(xr[:, :, None], mask, effects)[:, :, 0]
    c = corr_matrix(xr, mask)
    iu = np.triu_indices(c.shape[0], 1)
    cr = float(np.nanmean(c[iu])) if len(iu[0]) else 0.0
    ci = corr_matrix(xi, mask)
    years = len(np.flatnonzero(mask.any(axis=1))) / ppy
    return DoseStats(int(mask.sum()), years, int(mask.any(axis=0).sum()), pooled_acf1(xr, mask), cr,
                     pooled_acf1(xi, mask), participation_ratio(ci))  # fmt: skip


# ------------------------------------------------------------------ synthetic worlds


def ar1(rng: np.random.Generator, n: int, shape: tuple[int, ...], rho: float) -> np.ndarray:
    """(n, *shape) unit-variance stationary AR(1) paths."""
    out = np.empty((n, *shape))
    out[0] = rng.standard_normal(shape)
    sd = math.sqrt(1 - rho * rho)
    eps = rng.standard_normal((n, *shape))
    for t in range(1, n):
        out[t] = rho * out[t - 1] + sd * eps[t]
    return out


def innovations(rng: np.random.Generator, shape: tuple[int, ...], df: float | None) -> np.ndarray:
    """Unit-variance Gaussian, or Student-t(df) scaled to unit variance."""
    if df is None:
        return rng.standard_normal(shape)
    return rng.standard_t(df, shape) / math.sqrt(df / (df - 2))


def blocks_of(m: int) -> np.ndarray:
    nb = 4 if m >= 40 else 2
    return np.arange(m) * nb // m


@dataclass(frozen=True)
class Shape:
    name: str
    like: str
    ppy: int
    t: int
    m: int
    lags: int
    effects: str
    rho: float
    cg: float
    cb: float
    shifts: tuple[int, ...]
    rank_need: int
    batch: int = 50


@dataclass(frozen=True)
class Cell:
    name: str
    eg: float
    eb: float
    df: float | None = None
    w_slow: float = (
        0.0  # post hoc (after the smoke run): share of noise variance in a slow AR(1) part
    )
    phi_slow: float = 0.5  # its annual autocorrelation (per period phi ** (1 / ppy))


SHAPES = (
    Shape("S106", "R106", 1, 88, 12, 2, "market", 0.59, 0.20, 0.20, tuple(range(5, 45)), 2),
    Shape("S125", "W125", 1, 125, 13, 2, "two-way", 0.75, 0.20, 0.20, tuple(range(5, 45)), 2),
    Shape(
        "S126",
        "W126",
        12,
        357,
        49,
        12,
        "two-way",
        0.84,
        0.25,
        0.25,
        tuple(range(25, 104, 2)),
        2,
        10,
    ),
    Shape("S127", "W127", 1, 24, 49, 2, "two-way", 0.39, 0.10, 0.15, tuple(range(6, 26)), 1),
    Shape("S128", "W128", 1, 109, 7, 2, "two-way", 0.56, 0.10, 0.15, tuple(range(5, 45)), 2),
)
CELLS = (Cell("base", 0.40, 0.10), Cell("iid", 0.40, 0.0), Cell("fat", 0.40, 0.10, 4.0))
# post hoc cells (added after the timing smoke run, before the full run; record says so): outcome
# noise with a slow part, the one feature that makes dose persistence cost information
SLOW = (Cell("slow20", 0.40, 0.10, None, 0.20, 0.5), Cell("slow40", 0.40, 0.10, None, 0.40, 0.7))
EXTRA = {"S106": (Cell("eg50", 0.50, 0.10),)}


def cells_of(sh: Shape) -> tuple[Cell, ...]:
    return CELLS + EXTRA.get(sh.name, ()) + SLOW


def synth_dose(rng: np.random.Generator, sh: Shape, s: int) -> np.ndarray:
    """(T + max shift, M, S) raw doses: sqrt(cg) g + sqrt(cb) b(block) + sqrt(1 - cg - cb) u."""
    n = sh.t + max(sh.shifts)
    blk = blocks_of(sh.m)
    g = ar1(rng, n, (1, s), sh.rho)
    b = ar1(rng, n, (int(blk.max()) + 1, s), sh.rho)[:, blk, :]
    u = ar1(rng, n, (sh.m, s), sh.rho)
    return math.sqrt(sh.cg) * g + math.sqrt(sh.cb) * b + math.sqrt(1 - sh.cg - sh.cb) * u


def synth_noise(
    rng: np.random.Generator, t: int, m: int, s: int, cell: Cell, ppy: int = 1
) -> np.ndarray:
    """(T, M, S) outcome noise: sqrt(eg) G + sqrt(eb) B(block) + sqrt(1 - eg - eb) v, serially
    independent; with w_slow > 0 a share w_slow of the variance is the same structure built from
    AR(1) paths (annual autocorrelation phi_slow)."""
    blk = blocks_of(m)
    g = innovations(rng, (t, 1, s), cell.df)
    b = innovations(rng, (t, int(blk.max()) + 1, s), cell.df)[:, blk, :]
    v = innovations(rng, (t, m, s), cell.df)
    out = math.sqrt(cell.eg) * g + math.sqrt(cell.eb) * b + math.sqrt(1 - cell.eg - cell.eb) * v
    if cell.w_slow <= 0:
        return out
    ph = cell.phi_slow ** (1.0 / ppy)
    gs = ar1(rng, t, (1, s), ph)
    bs = ar1(rng, t, (int(blk.max()) + 1, s), ph)[:, blk, :]
    vs = ar1(rng, t, (m, s), ph)
    slow = math.sqrt(cell.eg) * gs + math.sqrt(cell.eb) * bs + math.sqrt(1 - cell.eg - cell.eb) * vs
    return math.sqrt(1 - cell.w_slow) * out + math.sqrt(cell.w_slow) * slow


def noise_sd(e: np.ndarray, mask: np.ndarray, effects: str) -> float:
    """SD of the entering noise, pooled over draws."""
    ee = within(e, mask, effects)
    return float(np.sqrt((ee * ee).sum() / (mask.sum() * e.shape[2])))


# ------------------------------------------------------------------ rules


def rank_pred(t: np.ndarray, shift_t: np.ndarray) -> np.ndarray:
    """1 + shifted t's strictly above the true t (predicted side b > 0)."""
    return 1 + (shift_t > t[..., None]).sum(axis=-1)


def rule_a(t: np.ndarray, z: float = Z) -> np.ndarray:
    return t >= z


def rule_b(
    b: np.ndarray, t: np.ndarray, shift_t: np.ndarray, need: int, q95: float, q95abs: float
) -> np.ndarray:
    """The gates' kill-only rule on the predicted side: t >= 2, b > 0, rank <= need, and #284 (t
    above the null's 95% quantile and |t| above its 95% |t| quantile)."""
    return (t >= 2) & (b > 0) & (rank_pred(t, shift_t) <= need) & (t > q95) & (np.abs(t) > q95abs)


# ------------------------------------------------------------------ one cell


@dataclass
class CellResult:
    shape: str
    cell: str
    draws: int
    irs: list[float]
    stats: dict[str, float]
    n_eff_f1: float
    n_eff_f2: float
    formula_f1: list[float]
    formula_f2: list[float]
    power_a: list[float]
    power_b: list[float]
    power_t2: list[float]
    mean_t: list[float]
    sd_t: list[float]
    oracle_t: list[float]
    null_q95: float
    null_q95abs: float
    null_sd: float
    yardstick_ir: list[float] = field(default_factory=list)
    implied_n_eff: list[float] = field(default_factory=list)


def run_cell(
    si: int, ci: int, draws: int = DRAWS, irs: Sequence[float] = IRS, cell: Cell | None = None
) -> CellResult:
    sh = SHAPES[si]
    cell = cells_of(sh)[ci] if cell is None else cell
    rng = np.random.default_rng([SEED, si, ci])
    mask = np.ones((sh.t, sh.m), dtype=bool)
    # pilot: sigma_e pooled over 100 IR-0 noise draws (no dose needed)
    sig = noise_sd(synth_noise(rng, sh.t, sh.m, 100, cell, sh.ppy), mask, sh.effects)
    s_per = [ir / math.sqrt(sh.ppy) for ir in irs]
    betas = [sp * sig for sp in s_per]
    mx = max(sh.shifts)
    bs, ts, st = [], [], []
    for start in range(0, draws, sh.batch):
        s = min(sh.batch, draws - start)
        x = synth_dose(rng, sh, s)
        e = synth_noise(rng, sh.t, sh.m, s, cell, sh.ppy)
        doses = [x[mx:]] + [x[mx - k : mx - k + sh.t] for k in sh.shifts]
        b, t = calendars_bt(doses, [mask] * len(doses), e, betas, sh.effects, sh.lags)
        bs.append(b)
        ts.append(t)
        if start < 100:  # formula inputs from the first 100 draws (card methods on each dose)
            for j in range(min(s, 100 - start)):
                st.append(dose_stats(x[mx:, :, j], mask, sh.ppy, sh.effects))
    b_all = np.concatenate(bs, axis=1)  # (n_ir, S, K + 1)
    t_all = np.concatenate(ts, axis=1)
    t0 = t_all[0, :, 0]
    q95, q95abs = float(np.quantile(t0, 0.95)), float(np.quantile(np.abs(t0), 0.95))
    avg = {
        f: float(np.mean([getattr(d, f) for d in st]))
        for f in ("rows", "years", "m", "rho_raw", "c_raw", "rho_in", "pr_in")
    }
    ds = DoseStats(
        int(avg["rows"]),
        avg["years"],
        int(avg["m"]),
        avg["rho_raw"],
        avg["c_raw"],
        avg["rho_in"],
        avg["pr_in"],
    )
    years = sh.t / sh.ppy
    res = CellResult(sh.name, cell.name, draws, list(irs), avg, ds.n_eff_f1(), ds.n_eff_f2(),
                     [formula_power(ir, ds.n_eff_f1()) for ir in irs], [formula_power(ir, ds.n_eff_f2()) for ir in irs],
                     [], [], [], [], [], [], q95, q95abs, float(np.std(t0)))  # fmt: skip
    for i, ir in enumerate(irs):
        b, t, sh_t = b_all[i, :, 0], t_all[i, :, 0], t_all[i, :, 1:]
        res.power_a.append(float(rule_a(t).mean()))
        res.power_b.append(float(rule_b(b, t, sh_t, sh.rank_need, q95, q95abs).mean()))
        res.power_t2.append(float(((t >= 2) & (b > 0)).mean()))
        res.mean_t.append(float(t.mean()))
        res.sd_t.append(float(t.std()))
        res.oracle_t.append(float(b.mean() / b.std()) if b.std() > 0 else math.nan)
        shift = float((t - t0).mean())
        res.yardstick_ir.append(shift / math.sqrt(years))
        res.implied_n_eff.append((shift * K / ir) ** 2 if ir > 0 else math.nan)
    return res


def _job(args: tuple[int, int]) -> dict[str, Any]:
    return asdict(run_cell(*args))


def run_all(workers: int = WORKERS) -> list[dict[str, Any]]:  # pragma: no cover - minutes of CPU
    from multiprocessing import get_context

    jobs = [(si, ci) for si, sh in enumerate(SHAPES) for ci in range(len(cells_of(sh)))]
    with get_context("spawn").Pool(workers) as pool:
        out = pool.map(_job, jobs, chunksize=1)
    return out


# ------------------------------------------------------------------ the helper for cards


def design_power(
    dose: np.ndarray,
    ppy: int,
    lags: int,
    effects: str,
    shifts: Sequence[int] = (),
    rank_need: int = 1,
    irs: Sequence[float] = IRS,
    draws: int = 1000,
    seed: int = SEED,
    eg: float = 0.40,
    df: float | None = None,
    batch: int = 50,
    w_slow: float = 0.0,
    phi_slow: float = 0.5,
    null_draws: int = 0,
    keep_t: bool = False,
) -> dict[str, Any]:
    """Simulated power of a dose-only design: the card's own dose grid (T x M, NaN where missing)
    is held fixed, the outcome is synthetic noise (a common factor of share eg plus independent
    market noise; Student-t(df) if given; a share w_slow of the variance in a slow AR(1) part with
    annual autocorrelation phi_slow), and the IR is planted as the card defines it. Returns the
    rejection rates of (A) t >= Z and (B) the gates' kill-only rule (t >= 2, rank among the
    earlier-dose `shifts` <= rank_need, #284 condition against this function's own IR-0 draws),
    the size at IR 0, and the formula's power by methods F1 and F2 on the same dose. Per IR also
    `yardstick_ir`, the same plant on tally-4's pooled scale (mean t shift / sqrt(years)): a card
    that means a pooled (per-year portfolio) IR theta plants theta x ir / yardstick_ir per market.
    With null_draws > 0 (at least 100,000 for a guard, DECISIONS 2026-12-09) the design's own IR-0 critical value at the mechanism
    bar is simulated (`null_crit`) and `power_a_null` = share of draws beyond it (the small-sample
    correction for a DK t on few periods; a floor: real nulls are wider). keep_t=True (r1-hac-reading-1)
    adds `t_draws`, the (len(irs), draws) array of the true-calendar t per plant, so a caller can
    take power against a bar fixed after the null; it changes no other number. Never reads an outcome, never computes a gate's t."""
    if irs[0] != 0.0:
        raise ValueError("irs must start with 0 (the null draws set the #284 thresholds)")
    x = np.asarray(dose, dtype=float)
    mask = np.isfinite(x)
    tt, mm = x.shape
    rng = np.random.default_rng([seed, tt, mm])
    cell = Cell("helper", eg, 0.0, df, w_slow, phi_slow)
    sig = noise_sd(synth_noise(rng, tt, mm, 100, cell, ppy), mask, effects)
    betas = [ir / math.sqrt(ppy) * sig for ir in irs]
    doses, masks = [np.where(mask, x, 0.0)[:, :, None]], [mask]
    for k in shifts:
        xk = np.full_like(x, np.nan)
        xk[k:] = x[:-k]
        mk = mask & np.isfinite(xk)
        doses.append(np.where(mk, xk, 0.0)[:, :, None])
        masks.append(mk)
    bs, ts = [], []
    for start in range(0, draws, batch):
        s = min(batch, draws - start)
        b, t = calendars_bt(
            doses, masks, synth_noise(rng, tt, mm, s, cell, ppy), betas, effects, lags
        )
        bs.append(b)
        ts.append(t)
    b_all, t_all = np.concatenate(bs, axis=1), np.concatenate(ts, axis=1)
    t0 = t_all[0, :, 0]
    q95, q95abs = float(np.quantile(t0, 0.95)), float(np.quantile(np.abs(t0), 0.95))
    ds = dose_stats(x, mask, ppy, effects)
    crit: float | None = None
    if null_draws > 0:  # the design's own null critical value at the mechanism bar (true calendar)
        tn = []
        for start in range(0, null_draws, batch):
            s = min(batch, null_draws - start)
            e = synth_noise(rng, tt, mm, s, cell, ppy)
            tn.append(calendars_bt(doses[:1], masks[:1], e, [0.0], effects, lags)[1][0, :, 0])
        crit = float(np.quantile(np.concatenate(tn), 1 - 0.10 / MECHANISMS))
    out: dict[str, Any] = {"dose": asdict(ds), "null_crit": crit, "n_eff_f1": ds.n_eff_f1(), "n_eff_f2": ds.n_eff_f2(), "z": Z,
                           "null_q95": q95, "null_q95abs": q95abs, "rows": []}  # fmt: skip
    for i, ir in enumerate(irs):
        b, t = b_all[i, :, 0], t_all[i, :, 0]
        sh_t = t_all[i, :, 1:] if shifts else np.full((len(t), 0), np.nan)
        pb = (
            rule_b(b, t, sh_t, rank_need, q95, q95abs)
            if shifts
            else (t >= 2) & (b > 0) & (t > q95) & (np.abs(t) > q95abs)
        )
        shift = float((t - t0).mean())
        row = {"ir": ir, "power_a": float(rule_a(t).mean()), "power_b": float(pb.mean()),
               "formula_f1": formula_power(ir, ds.n_eff_f1()), "formula_f2": formula_power(ir, ds.n_eff_f2()),
               "mean_t": float(t.mean()), "yardstick_ir": shift / math.sqrt(ds.years)}  # fmt: skip
        if crit is not None:
            row["power_a_null"] = float((t >= crit).mean())
        out["rows"].append(row)
    if keep_t:
        out["t_draws"] = t_all[:, :, 0].copy()
    return out


# ------------------------------------------------------------------ report


def label(gap: float) -> str:
    return "overstates" if gap < -0.05 else "understates" if gap > 0.05 else "agrees"


def p(v: float) -> str:
    return f"{100 * v:.1f}"


def report_md(rows: Sequence[Mapping[str, Any]]) -> str:
    out = [
        "# power-calib-1: simulated power of synthetic gate-shaped panels against the analytic formula",
        "",
        "Generated by `research/lib/powercalib1.py report` from `results/power-calib-1.json`. Card",
        "`research/cards/power-calib-1.md`. Synthetic panels only; nothing re-scored. Power in %.",
        f"z = {Z:.3f} (0.10 / {MECHANISMS}); formula P = Phi(IR x sqrt(N_eff) / 1.08 - z).",
        "(A) = share of draws with DK t >= z (the formula's event); (B) = the gates' kill-only rule",
        "(t >= 2, rank, #284 against the cell's IR-0 draws); F1 / F2 = the formula on the card methods.",
        "",
        "## Dose inputs and N_eff per cell (first 100 draws)",
        "",
        "| shape | cell | rows | years | M | rho raw | c raw | rho entering | PR entering | N_eff F1 | N_eff F2 | null t SD | null 95% abs t |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in rows:
        s = r["stats"]
        out.append(f"| {r['shape']} | {r['cell']} | {s['rows']:.0f} | {s['years']:.1f} | {s['m']:.0f} | {s['rho_raw']:.2f} | {s['c_raw']:.2f} | "
                   f"{s['rho_in']:.2f} | {s['pr_in']:.1f} | {r['n_eff_f1']:.0f} | {r['n_eff_f2']:.0f} | {r['null_sd']:.2f} | {r['null_q95abs']:.2f} |")  # fmt: skip
    out += ["", "## Power at each IR", "",
            "| shape | cell | IR | formula F1 | formula F2 | sim (A) t >= z | gap (A) - F1 | reading | sim (B) gate rule | sim t >= 2 | mean t | formula mean t (F1) | SD t | implied N_eff | yardstick IR (tally-4) |",
            "|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for r in rows:
        for i, ir in enumerate(r["irs"]):
            gap = r["power_a"][i] - r["formula_f1"][i]
            fm = ir * math.sqrt(r["n_eff_f1"]) / K
            imp = r["implied_n_eff"][i]
            out.append(f"| {r['shape']} | {r['cell']} | {ir:.2f} | {p(r['formula_f1'][i])} | {p(r['formula_f2'][i])} | {p(r['power_a'][i])} | "
                       f"{100 * gap:+.1f} | {label(gap) if ir > 0 else 'size'} | {p(r['power_b'][i])} | {p(r['power_t2'][i])} | {r['mean_t'][i]:.2f} | {fm:.2f} | "
                       f"{r['sd_t'][i]:.2f} | {'-' if not math.isfinite(imp) else f'{imp:.0f}'} | {r['yardstick_ir'][i]:.2f} |")  # fmt: skip
    return "\n".join(out) + "\n"


# post hoc checks (after the full run; the record labels them)
HEAVY = Cell("heavy", 0.40, 0.10, None, 0.60, 0.9)


def posthoc() -> list[dict[str, Any]]:  # pragma: no cover - minutes of CPU
    """(1) S106 base at unit IR 0.127 (tally-4 yardstick about 0.30: gate-power-3's R106 point);
    (2) heavy slow noise (60% of the variance, annual autocorrelation 0.9) on S125 / S127 / S128."""
    out = [asdict(run_cell(0, 0, irs=(0.0, 0.127)))]
    for si in (1, 3, 4):
        out.append(asdict(run_cell(si, 99, irs=IRS, cell=HEAVY)))
    return out


# post hoc (lead's question 2026-12-09 evening): DK t tails on few clusters
SHORT = (
    Shape("S127", "W127", 1, 24, 49, 2, "two-way", 0.39, 0.10, 0.15, (1,), 1, 250),
    Shape("Sc22", "carbon-xc-1 step 1b", 1, 22, 88, 2, "two-way", 0.25, 0.10, 0.15, (1,), 1, 250),
    Shape("S128", "W128", 1, 109, 7, 2, "two-way", 0.56, 0.10, 0.15, (1,), 1, 250),
)


def null_tails(sh: Shape, cell: Cell, draws: int, seed: int) -> dict[str, Any]:
    """Share of IR-0 draws with DK t beyond one-sided normal and Student-t(T - 1) critical values."""
    from scipy import stats

    rng = np.random.default_rng([SEED, seed])
    mask = np.ones((sh.t, sh.m), dtype=bool)
    ts = []
    for start in range(0, draws, sh.batch):
        s = min(sh.batch, draws - start)
        x = synth_dose(rng, sh, s)[max(sh.shifts) :]
        e = synth_noise(rng, sh.t, sh.m, s, cell, sh.ppy)
        ts.append(calendars_bt([x], [mask], e, [0.0], sh.effects, sh.lags)[1][0, :, 0])
    t = np.concatenate(ts)
    out: dict[str, Any] = {"shape": sh.name, "like": sh.like, "cell": cell.name, "draws": draws,
                           "T": sh.t, "M": sh.m, "sd": float(t.std()), "rows": []}  # fmt: skip
    for a in (0.05, 0.01, 0.001):
        zn = ND.inv_cdf(1 - a)
        zt = float(stats.t.ppf(1 - a, sh.t - 1))
        out["rows"].append({"alpha": a, "z_normal": zn, "size_normal": float((t >= zn).mean()),
                            "t_df": zt, "size_t": float((t >= zt).mean())})  # fmt: skip
    zb, tb = Z, float(stats.t.ppf(1 - 0.10 / MECHANISMS, sh.t - 1))
    out["bar"] = {
        "z": zb,
        "size_normal": float((t >= zb).mean()),
        "t_df": tb,
        "size_t": float((t >= tb).mean()),
    }
    return out


def tails_report(rows: Sequence[Mapping[str, Any]]) -> str:
    out = ["# power-calib-1 (POST HOC): DK t tails under no effect, normal vs Student-t(T - 1) critical values", "",
           "| shape | like | cell | T | M | draws | null SD | 5%: normal / t | 1%: normal / t | 0.1%: normal / t | bar 0.067%: normal / t (crit) |",
           "|---|---|---|---:|---:|---:|---:|---|---|---|---|"]  # fmt: skip
    for r in rows:
        c = [f"{100 * x['size_normal']:.2f} / {100 * x['size_t']:.2f}" for x in r["rows"]]
        b = r["bar"]
        out.append(f"| {r['shape']} | {r['like']} | {r['cell']} | {r['T']} | {r['M']} | {r['draws']:,} | {r['sd']:.2f} | "
                   + " | ".join(c) + f" | {100 * b['size_normal']:.3f} / {100 * b['size_t']:.3f} ({b['z']:.2f} / {b['t_df']:.2f}) |")  # fmt: skip
    return "\n".join(out) + "\n"


def pooled_check() -> list[dict[str, Any]]:  # pragma: no cover - a minute of CPU
    """Post hoc: power at a pooled (per-year portfolio) IR of 0.15 / 0.30 / 0.50 on one synthetic
    dose of each short / long shape, with the design's own null critical value (20,000 draws)."""
    out = []
    for i, sh in enumerate(SHORT):
        rng = np.random.default_rng([SEED, 700 + i])
        dose = synth_dose(rng, sh, 1)[max(sh.shifts) :, :, 0]
        for c in (CELLS[0], SLOW[1]):
            kw: dict[str, Any] = {"ppy": 1, "lags": 2, "effects": "two-way", "draws": 2000, "eg": c.eg,
                                  "w_slow": c.w_slow, "phi_slow": c.phi_slow, "batch": 250}  # fmt: skip
            probe = design_power(dose, irs=(0.0, 0.30), **kw)
            ratio = probe["rows"][1]["yardstick_ir"] / 0.30
            res = design_power(
                dose, irs=(0.0, 0.15 / ratio, 0.30 / ratio, 0.50 / ratio), null_draws=20000, **kw
            )
            out.append({"shape": sh.name, "like": sh.like, "cell": c.name, "ratio": ratio, **res})
    return out


def pooled_report(rows: Sequence[Mapping[str, Any]]) -> str:
    out = ["# power-calib-1 (POST HOC): power at a pooled (per-year portfolio) IR, own null critical value", "",
           "| shape | like | cell | pooled / per-market IR | null crit (bar) | pooled IR | per-market IR | mean t | t >= 3.209 | t >= own crit | gate rule (B) | formula F1 at the per-market IR |",
           "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for r in rows:
        for x in r["rows"][1:]:
            out.append(f"| {r['shape']} | {r['like']} | {r['cell']} | {r['ratio']:.2f} | {r['null_crit']:.2f} | {x['ir'] * r['ratio']:.2f} | {x['ir']:.3f} | "
                       f"{x['mean_t']:.2f} | {100 * x['power_a']:.1f} | {100 * x['power_a_null']:.1f} | {100 * x['power_b']:.1f} | {100 * x['formula_f1']:.1f} |")  # fmt: skip
    return "\n".join(out) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    cmd = argv[1] if len(argv) > 1 else "report"
    path = RESULTS / "power-calib-1.json"
    if cmd == "run":
        rows = run_all()
        path.write_text(json.dumps(rows, indent=1) + "\n")
    elif cmd == "posthoc":
        rows = posthoc()
        (RESULTS / "power-calib-1-posthoc.json").write_text(json.dumps(rows, indent=1) + "\n")
        (RESULTS / "power-calib-1-posthoc.md").write_text(
            report_md(rows).replace(
                "# power-calib-1: simulated", "# power-calib-1 (POST HOC checks): simulated"
            )
        )
    elif cmd == "tails":
        rows = [null_tails(sh, c, 20000, 900 + i) for i, (sh, c) in enumerate(
            (sh, c) for sh in SHORT for c in (CELLS[0], SLOW[1]))]  # fmt: skip
        (RESULTS / "power-calib-1-tails.json").write_text(json.dumps(rows, indent=1) + "\n")
        (RESULTS / "power-calib-1-tails.md").write_text(tails_report(rows))
    elif cmd == "pooled":
        rows = pooled_check()
        (RESULTS / "power-calib-1-pooled.json").write_text(json.dumps(rows, indent=1) + "\n")
        (RESULTS / "power-calib-1-pooled.md").write_text(pooled_report(rows))
    elif cmd == "report":
        rows = json.loads(path.read_text())
        (RESULTS / "power-calib-1.md").write_text(report_md(rows))
    else:
        raise SystemExit(f"unknown command {cmd!r}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
