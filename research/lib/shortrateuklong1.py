# ruff: noqa: E501  (long table rows)
"""short-rate-uk-long-1 step 1: the UK relative short rate's dose properties and dose-only power.

Card: research/cards/short-rate-uk-long-1.md (pushed before any number). STEP 1 ONLY: no share
return, no excess return and no statistic involving the outcome is read or computed here. The
share index is not opened. Power comes from `powercalib1`'s engine on the true dose grid with
synthetic outcomes only.

Data (read locally, never committed): the Bank of England's "A millennium of macroeconomic data"
v3.1 workbook, sheet M9 (`<cache>/insure-1709-1/boe/millennium.xlsx`, `insure1709.xlsx_sheet`);
for the earlier gate W126 the BIS policy-rate bulk file and the JKP location list, as
`policyratexc1_step1` reads them (dose side only).

    uv run python -I research/lib/p8audit.py research/lib/shortrateuklong1.py
        -> research/results/short-rate-uk-long-1-step1.md and .json (2 processes at most)
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import powercalib1 as pc  # noqa: E402

RESULTS = HERE.parents[0] / "results"
ND = NormalDist()
MECHANISMS = 150  # ledgerconsistency1.py on main 9c9207be
Z = ND.inv_cdf(1 - 0.10 / MECHANISMS)
M9 = "M9. Mthly short-term rates"
XLSX_REL = "insure-1709-1/boe/millennium.xlsx"
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
# M9 columns (0-based) of the sources (sheet header, read as text before the card)
BANK_RATE = 2
SPLICED = 14
SOURCES = {
    4: "East India bonds, end quarter 1718-1797",
    5: "East India bonds, April obs. interpolated 1797-1825",
    6: "prime bills 3m, month avg of weekly 1824-1939",
    7: "prime bills 3m, month avg 1855-1914",
    8: "prime bank bills 6m 1858-1914",
    9: "prime bank bills 3m, end month 1870-1982",
    10: "eligible bills, end month 1975-2005",
    11: "M9 col 11 (month average)",
    12: "3m sterling euro-commercial paper, end month",
    13: "3m sterling euro-commercial paper, month average",
}
QUARTER_END = 4  # source column whose observations are the quarter-end months only
APRIL_ONLY = 5  # source column whose observations are the April months only
USURY_END = 1833 * 12 + 7  # 1833-08: dose months before it face the usury rule
USURY_CAP = 4.95
LO = 1781 * 12  # dose months 1781-01 ..
HI = 2005 * 12 + 9  # .. 2005-10 (outcome m+2 <= 2005-12)
UNSEEN = ((1781 * 12, 1875 * 12 + 11), (1914 * 12, 1951 * 12 + 11))
BR_LO, BR_HI = 1845 * 12, 2016 * 12 + 9
IRS_POOLED = (0.15, 0.30, 0.50)
LAGS = 12
SEED = 1313
DRAWS = 2000
NULL_GUARD = 100_000
NULL_SHOWN = 20_000

Series = dict[int, float]  # ym = year * 12 + month - 1 -> value


def ym_str(m: int) -> str:
    return f"{m // 12}-{m % 12 + 1:02d}"


# ------------------------------------------------------------------ loading and the as-known rate


def m9_columns(rows: Sequence[Mapping[int, str]], cols: Sequence[int]) -> dict[int, Series]:
    """M9's columns as monthly series (year in column 0, month name in column 1)."""
    out: dict[int, Series] = {c: {} for c in cols}
    for r in rows:
        y, mo = r.get(0, ""), r.get(1, "")
        try:
            yr = int(float(y))
        except ValueError:
            continue
        if mo not in MONTHS:
            continue
        m = yr * 12 + MONTHS.index(mo)
        for c in cols:
            x = r.get(c)
            if x is None:
                continue
            try:
                v = float(x)
            except ValueError:
                continue
            if math.isfinite(v):
                out[c][m] = v
    return out


def source_of(spliced: Series, srcs: Mapping[int, Series], tol: float = 1e-6) -> dict[int, int]:
    """Month -> the source column whose value equals the spliced value (-1 if none). Ties go to
    the column that matched the previous month, else the lowest column number."""
    out: dict[int, int] = {}
    prev = -1
    for m in sorted(spliced):
        hits = [c for c in sorted(srcs) if m in srcs[c] and abs(srcs[c][m] - spliced[m]) <= tol]
        s = prev if prev in hits else (hits[0] if hits else -1)
        out[m] = s
        prev = s
    return fill_between(out)


def fill_between(src: dict[int, int]) -> dict[int, int]:
    """An unmatched run of months bounded on both sides by months of one source belongs to that
    source (filled months between its observations, e.g. within an end-quarter series); they are
    never observations under the as-known rule (step-1 reading, recorded)."""
    ms = sorted(src)
    out = dict(src)
    i = 0
    while i < len(ms):
        if out[ms[i]] != -1:
            i += 1
            continue
        j = i
        while j < len(ms) and out[ms[j]] == -1:
            j += 1
        if i > 0 and j < len(ms) and src[ms[i - 1]] == src[ms[j]] != -1:
            for k in range(i, j):
                out[ms[k]] = src[ms[i - 1]]
        i = j
    return out


def segments(src: Mapping[int, int]) -> list[tuple[int, int, int]]:
    """Maximal runs of consecutive months with one source: (source, first, last)."""
    out: list[tuple[int, int, int]] = []
    for m in sorted(src):
        if out and out[-1][0] == src[m] and out[-1][2] == m - 1:
            out[-1] = (src[m], out[-1][1], m)
        else:
            out.append((src[m], m, m))
    return out


def as_known(spliced: Series, src: Mapping[int, int]) -> tuple[Series, dict[int, int]]:
    """R(m) by the card's rule: quarter-end and April sources carry their latest observation;
    every other source is known at the end of its month. Also the segment id of every month."""
    r: Series = {}
    seg: dict[int, int] = {}
    last_obs: float | None = None
    for k, (s, a, b) in enumerate(segments(src)):
        last_obs = None
        for m in range(a, b + 1):
            seg[m] = k
            obs = (
                (m % 12) in (2, 5, 8, 11)
                if s == QUARTER_END
                else (m % 12) == 3
                if s == APRIL_ONLY
                else True
            )
            if obs:
                last_obs = spliced[m]
            if last_obs is not None:
                r[m] = last_obs
    return r, seg


@dataclass
class Dose:
    d: Series  # D(m) on the gate's dose months (before the usury rule's drops)
    rows: list[int]  # gate rows (dose months kept)
    splice_drop: list[int]  # dose months dropped because the window straddles a splice
    usury_drop: list[int]  # dose months dropped by the usury rule
    lvl: Series  # ln(1 + R(m) / 100)


def relative(
    r: Series, seg: Mapping[int, int], lo: int, hi: int, usury: bool = True, window: int = 12
) -> Dose:
    """D(m) = R(m) - mean R(m-11..m), only when the window lies in one segment; usury rule."""
    d: Series = {}
    rows, sp, us = [], [], []
    for m in range(lo, hi + 1):
        w = list(range(m - window + 1, m + 1))
        if not all(x in r for x in w):
            continue
        if len({seg[x] for x in w}) > 1:
            sp.append(m)
            continue
        v = r[m] - sum(r[x] for x in w) / window
        if usury and m < USURY_END and max(r[x] for x in w) >= USURY_CAP:
            us.append(m)
            continue
        d[m] = v
        rows.append(m)
    lvl = {m: math.log1p(r[m] / 100) for m in rows}
    return Dose(d, rows, sp, us, lvl)


def acf(x: np.ndarray, lag: int) -> float:
    if len(x) <= lag + 2:
        return float("nan")
    a, b = x[:-lag] - x.mean(), x[lag:] - x.mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum())))


def grid(d: Mapping[int, float], lo: int, hi: int, keep: Sequence[int] | None = None) -> np.ndarray:
    """(T, 1) dose grid on months lo..hi, NaN where the month is not a gate row."""
    ks = set(d if keep is None else keep)
    return np.array([[d[m] if (m in ks and m in d) else np.nan] for m in range(lo, hi + 1)])


def residualise(x: np.ndarray, z: np.ndarray) -> np.ndarray:
    """x (T, M) minus its least-squares fit on [1, z] over the finite rows (single series)."""
    ok = np.isfinite(x[:, 0]) & np.isfinite(z[:, 0])
    out = np.full_like(x, np.nan)
    a = np.column_stack([np.ones(ok.sum()), z[ok, 0]])
    coef, *_ = np.linalg.lstsq(a, x[ok, 0], rcond=None)
    out[ok, 0] = x[ok, 0] - a @ coef
    return out


# ------------------------------------------------------------------ the direct-Sharpe reading


def direct_sharpe(
    dose: np.ndarray, ppy: int, effects: str, per_market_ir: float, draws: int, seed: int,
    eg: float = 0.40, df: float | None = None, w_slow: float = 0.0, phi_slow: float = 0.5,
    batch: int = 100,
) -> float:  # fmt: skip
    """Mean over synthetic draws of the annualised Sharpe of the statistic's implied pooled
    portfolio p(t) = sum_i d~(i, t) y(i, t) (d~ the entering dose at unit SD, y the planted
    outcome on `design_power`'s plant at `per_market_ir`). Dose only; synthetic noise."""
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
        out.append(p.mean(axis=0) / p.std(axis=0, ddof=1) * math.sqrt(ppy))
    return float(np.concatenate(out).mean())


# The HAC Sharpe reading (CoS ruling 2026-12-15 (c), docs/DECISIONS.md; new cards only). Lag rule
# from research/r1-persistence-map-1.md section 7, option "(iv) replaces (ii)" (line 230): "Sharpe
# with a 12-lag long-run variance (Lo 2002)", defined in section 1 (line 72) as "monthly mean x 12 /
# sqrt(12 x 12-lag Bartlett long-run variance of p)" and computed as r1persist1.sharpe(..., "iv"):
# Newey-West Bartlett weights 1 - l / 13, l = 1..12, on the demeaned p, normalised by T. #614
# mapped monthly designs only, so the reading is defined for ppy = 12 only.
HAC_LAGS = 12
HAC_PPY = 12
SECOND_READINGS = ("direct", "hac")


def hac_sharpe(
    dose: np.ndarray, ppy: int, effects: str, per_market_ir: float, draws: int, seed: int,
    eg: float = 0.40, df: float | None = None, w_slow: float = 0.0, phi_slow: float = 0.5,
    batch: int = 100,
) -> float:  # fmt: skip
    """As `direct_sharpe` (the same draws for the same seed), but each draw's implied portfolio p is
    annualised by its HAC long-run variance: mean(p) / sqrt(LRV_12(p)) x sqrt(12), LRV_12 the
    Newey-West Bartlett long-run variance with HAC_LAGS lags (r1persist1.bartlett_lrv)."""
    import r1persist1 as rp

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
        pc_ = p - p.mean(axis=0)
        lrv = rp.bartlett_lrv(pc_, pc_, HAC_LAGS)
        out.append(p.mean(axis=0) / np.sqrt(lrv) * math.sqrt(ppy))
    return float(np.concatenate(out).mean())


def _cell_kw(ppy: int, lags: int, effects: str, cell: Mapping[str, Any]) -> dict[str, Any]:
    return {"ppy": ppy, "lags": lags, "effects": effects, "eg": cell.get("eg", 0.40),
            "df": cell.get("df"), "w_slow": cell.get("w_slow", 0.0),
            "phi_slow": cell.get("phi_slow", 0.5)}  # fmt: skip


def probe_ratios(
    dose: np.ndarray, ppy: int, lags: int, effects: str, cell: Mapping[str, Any],
    probe_draws: int = 500, probe_seed: int = SEED, second: str = "direct",
) -> tuple[float, float]:  # fmt: skip
    """guard_power's two plant ratios at per-market IR 0.30: (i) mean-t yardstick / 0.30 and
    the second reading / 0.30, from `probe_draws` draws seeded by probe_seed + 1 and + 2. second
    "direct" (default, every recorded run): reading (ii), the direct Sharpe; "hac": the HAC Sharpe
    reading of the 2026-12-15 ruling (c) on the same draws (`hac_sharpe`)."""
    if second not in SECOND_READINGS:
        raise ValueError(f"second reading {second!r} not in {SECOND_READINGS}")
    kw = _cell_kw(ppy, lags, effects, cell)
    probe = pc.design_power(dose, irs=(0.0, 0.30), draws=probe_draws, seed=probe_seed + 1, **kw)
    ratio_t = probe["rows"][1]["yardstick_ir"] / 0.30
    sharpe_fn = direct_sharpe if second == "direct" else hac_sharpe
    ratio_s = sharpe_fn(dose, ppy, effects, 0.30, probe_draws, probe_seed + 2, eg=kw["eg"], df=kw["df"],
                        w_slow=kw["w_slow"], phi_slow=kw["phi_slow"]) / 0.30  # fmt: skip
    return float(ratio_t), float(ratio_s)


def guard_power(
    dose: np.ndarray, ppy: int, effects: str, lags: int, null_draws: int, cell: Mapping[str, Any],
    draws: int = DRAWS, seed: int = SEED, probe_draws: int = 500, probe_seed: int | None = None,
    second_reading: str = "direct", bar: float | None = None,
) -> dict[str, Any]:  # fmt: skip
    """Power at pooled (per-year) IRs 0.15 / 0.30 / 0.50 by both readings, against the design's
    own simulated null critical value at 0.10 / MECHANISMS. Reading (i): the per-market IR whose
    mean-t yardstick (mean t shift / sqrt(years)) is the pooled IR; reading (ii): the per-market
    IR whose implied portfolio's direct annualised Sharpe is the pooled IR. The two ratios come
    from a probe of `probe_draws` draws seeded by `probe_seed` (None: `seed`); the defaults are
    the recorded runs' (500, seed). Options added by r1-persistence-map-1 (#614), which tests
    a 50,000-draw probe against the 500-draw one (review-607: slow-noise mean-t seed-sensitive).

    second_reading (r1-hac-reading-1, 2026-12-15): "direct" (the default) is the old guard, exactly
    as every recorded run computed it; `bar` must then be None. "hac" (rulings (b) and (c) of
    2026-12-15, new cards only) swaps reading (ii) for the HAC Sharpe reading and needs `bar`, the
    size-corrected bar (`r1guard2.size_corrected_bar`); power is then taken against that bar, never
    against this cell's own value alone, and the result has other keys (`r1guard2.guard_cell`).
    New cards call `r1guard2.guard_power_v2`, which builds the bar from every cell first."""
    if second_reading not in SECOND_READINGS:
        raise ValueError(f"second_reading {second_reading!r} not in {SECOND_READINGS}")
    if second_reading == "hac":
        if bar is None:
            raise ValueError(
                "the HAC reading is taken against the size-corrected bar only: pass bar, or call "
                "r1guard2.guard_power_v2"
            )
        import r1guard2

        draws_ = r1guard2.cell_draws(dose, ppy, effects, lags, null_draws, cell, draws=draws,
                                     seed=seed, probe_draws=probe_draws, probe_seed=probe_seed)  # fmt: skip
        return r1guard2.power_at_bar(draws_, bar)
    if bar is not None:
        raise ValueError(
            "bar is used by the HAC reading only; the direct reading keeps R1's own values"
        )
    kw = _cell_kw(ppy, lags, effects, cell)
    ratio_t, ratio_s = probe_ratios(dose, ppy, lags, effects, cell, probe_draws,
                                    seed if probe_seed is None else probe_seed)  # fmt: skip
    irs = (0.0, *(v / ratio_t for v in IRS_POOLED), *(v / ratio_s for v in IRS_POOLED))
    res = pc.design_power(dose, irs=irs, draws=draws, seed=seed, null_draws=null_draws, **kw)
    n = len(IRS_POOLED)
    rows = res["rows"]
    out: dict[str, Any] = {"cell": cell["name"], "ratio_t": ratio_t, "ratio_s": ratio_s,
                           "null_crit": res["null_crit"], "years": res["dose"]["years"],
                           "rows_n": int(np.isfinite(dose).sum()), "readings": []}  # fmt: skip
    for j, ir in enumerate(IRS_POOLED):
        a, b = rows[1 + j], rows[1 + n + j]
        out["readings"].append({"pooled_ir": ir,
                                "t_per_market_ir": a["ir"], "t_mean_t": a["mean_t"], "t_power_z": a["power_a"], "t_power_crit": a["power_a_null"],
                                "s_per_market_ir": b["ir"], "s_mean_t": b["mean_t"], "s_power_z": b["power_a"], "s_power_crit": b["power_a_null"]})  # fmt: skip
    return out


CELLS: tuple[dict[str, Any], ...] = (
    {"name": "Gaussian", "df": None, "w_slow": 0.0},
    {"name": "t(4)", "df": 4.0, "w_slow": 0.0},
    {"name": "slow20", "df": None, "w_slow": 0.2, "phi_slow": 0.5},
)


def analytic(ir: float, years: float, c: float) -> float:
    return ND.cdf(ir * math.sqrt(years) - c)


def lowest(res: Sequence[Mapping[str, Any]], ir: float = 0.30) -> float:
    """The guard figure: the lowest power at pooled IR `ir` against the own critical value, over
    cells and both readings."""
    vals = []
    for r in res:
        for x in r["readings"]:
            if abs(x["pooled_ir"] - ir) < 1e-12:
                vals += [x["t_power_crit"], x["s_power_crit"]]
    return min(vals)


# ------------------------------------------------------------------ run (needs the cache)


def load_m9() -> dict[int, Series]:  # pragma: no cover - needs the cache
    import insure1709 as i17

    rows = i17.xlsx_sheet(i17.cache_root() / XLSX_REL, M9)
    return m9_columns(rows, [BANK_RATE, SPLICED, *SOURCES])


def props(dz: Dose, lo: int, hi: int) -> dict[str, Any]:
    x = np.array([dz.d[m] for m in dz.rows])
    eras = {}
    for a, b, lab in ((lo, 1824 * 12 + 11, "1781-1824"), (1825 * 12, 1913 * 12 + 11, "1825-1913"),
                      (1914 * 12, 1951 * 12 + 11, "1914-1951"), (1952 * 12, hi, "1952-end")):  # fmt: skip
        v = np.array([dz.d[m] for m in dz.rows if a <= m <= b])
        if len(v):
            eras[lab] = {"n": len(v), "sd": float(v.std()), "acf1": acf(v, 1), "acf12": acf(v, 12),
                         "zero_share": float((np.abs(v) < 1e-9).mean())}  # fmt: skip
    end_gap = (x[-12:].mean() - x[:12].mean()) / x.std() if len(x) > 24 else float("nan")
    return {"rows": len(dz.rows), "first": ym_str(dz.rows[0]), "last": ym_str(dz.rows[-1]),
            "splice_drop": len(dz.splice_drop), "usury_drop": len(dz.usury_drop),
            "usury_first_last": [ym_str(dz.usury_drop[0]), ym_str(dz.usury_drop[-1])] if dz.usury_drop else None,
            "sd": float(x.std()), "acf1": acf(x, 1), "acf12": acf(x, 12), "end_gap_sd": float(end_gap),
            "family": "IAAFT" if abs(end_gap) > 1 else "phase", "surrogates_gating": acf(x, 1) >= 0.8,
            "corr_lvl": float(np.corrcoef(x, [dz.lvl[m] for m in dz.rows])[0, 1]), "eras": eras}  # fmt: skip


def design_grid(dz: Dose, lo: int, hi: int, keep: Sequence[int] | None = None) -> np.ndarray:
    g = grid(dz.d, lo, hi, keep)
    z = grid(dz.lvl, lo, hi, keep)
    return residualise(g, z)


def w126_grid() -> np.ndarray:  # pragma: no cover - needs the cache
    import policyratexc1_step1 as s1

    rates = s1.rates_by_market(s1.load_bis(), s1.jkp_locations())
    h = {k: s1.hike(r) for k, r in rates.items()}
    lo, hi = s1.mi("1996-01"), s1.mi("2025-09")
    keys = sorted(h)
    return np.array([[h[k].get(m, np.nan) for k in keys] for m in range(lo, hi + 1)])


def us_flag(lo: str, hi: str) -> np.ndarray:  # pragma: no cover - needs the cache
    import policyratexc1_step1 as s1

    h = s1.hike(s1.load_bis()["US"])
    return np.array([[h.get(m, np.nan)] for m in range(s1.mi(lo), s1.mi(hi) + 1)])


EARLIER = (
    ("fed-hiking hike-and / hike-alone, train 1994-2025", "1994-02", "2025-10"),
    ("hike-and@GSPC 1962-1993", "1962-01", "1993-01"),
    ("deep-1 hike-and@idx 1962-2025", "1962-01", "2025-10"),
    ("hike-and@N225 1966-2025", "1966-01", "2025-10"),
    ("hike-and@FTSE 1985-2025", "1985-01", "2025-10"),
    ("hike-and@GDAXI 1988-2025", "1988-12", "2025-10"),
)


def run() -> dict[str, Any]:  # pragma: no cover - minutes of CPU, needs the cache
    cols = load_m9()
    spl = cols[SPLICED]
    srcs = {c: cols[c] for c in SOURCES}
    src = source_of(spl, srcs)
    segs = segments(src)
    r, seg = as_known(spl, src)
    out: dict[str, Any] = {"z": Z, "mechanisms": MECHANISMS}
    out["spliced_span"] = [ym_str(min(spl)), ym_str(max(spl)), len(spl)]
    out["segments"] = [{"source": SOURCES.get(s, "unmatched"), "col": s, "first": ym_str(a), "last": ym_str(b),
                        "months": b - a + 1} for s, a, b in segs]  # fmt: skip
    obs = {s: 0 for s in (QUARTER_END, APRIL_ONLY)}
    for m, s in src.items():
        if s == QUARTER_END and m % 12 in (2, 5, 8, 11) or s == APRIL_ONLY and m % 12 == 3:
            obs[s] += 1
    out["as_known_obs"] = {"quarter_end_obs": obs[QUARTER_END], "quarter_end_months": sum(1 for s in src.values() if s == QUARTER_END),
                           "april_obs": obs[APRIL_ONLY], "april_months": sum(1 for s in src.values() if s == APRIL_ONLY),
                           "changed_by_rule_in_window": sum(1 for m in r if LO - 11 <= m <= HI and abs(r[m] - spl[m]) > 1e-9)}  # fmt: skip
    main = relative(r, seg, LO, HI)
    out["main"] = props(main, LO, HI)
    br_r = cols[BANK_RATE]
    br = relative(br_r, {m: 0 for m in br_r}, BR_LO, BR_HI, usury=False)
    out["bank_rate"] = props(br, BR_LO, BR_HI)
    out["bank_rate"]["span"] = [ym_str(min(br_r)), ym_str(max(br_r))]

    unseen = [m for m in main.rows if any(a <= m <= b for a, b in UNSEEN)]
    designs = {
        "main 1781-2005 (gate)": (design_grid(main, LO, HI), NULL_GUARD),
        "unseen part (1781-1875, 1914-1951)": (design_grid(main, LO, HI, unseen), NULL_SHOWN),
        "from 1825-01": (
            design_grid(main, LO, HI, [m for m in main.rows if m >= 1825 * 12]),
            NULL_SHOWN,
        ),
        "from 1833-08": (
            design_grid(main, LO, HI, [m for m in main.rows if m >= USURY_END]),
            NULL_SHOWN,
        ),
        "Bank Rate variant 1845-2016": (design_grid(br, BR_LO, BR_HI), NULL_SHOWN),
    }
    out["power"] = {}
    for name, (g, nd) in designs.items():
        cells = CELLS if nd == NULL_GUARD else CELLS[:1]
        out["power"][name] = [guard_power(g, 12, "market", LAGS, nd, c) for c in cells]
        print(name, "done", flush=True)
    # fed-hiking's earlier tests, same yardstick and method
    out["earlier"] = {}
    for label, lo, hi in EARLIER:
        out["earlier"][label] = [
            guard_power(us_flag(lo, hi), 12, "market", LAGS, NULL_GUARD, CELLS[0])
        ]
        print(label, "done", flush=True)
    out["earlier"]["W126 policy-rate-xc (57 markets, 1996-2025, two-way)"] = [
        guard_power(w126_grid(), 12, "two-way", LAGS, NULL_SHOWN, CELLS[0])]  # fmt: skip
    print("W126 done", flush=True)
    return out


# ------------------------------------------------------------------ report


def report_md(o: Mapping[str, Any]) -> str:
    L = ["# short-rate-uk-long-1 step 1: dose properties and dose-only power (no outcome read)", "",
         f"Bar 0.10 / {o['mechanisms']} mechanisms, z {o['z']:.3f}. Code `research/lib/shortrateuklong1.py`. "
         "Synthetic outcomes only; no share return opened.", "",
         f"## Short rate (M9 spliced prime short-term paper): {o['spliced_span'][0]} .. {o['spliced_span'][1]}, {o['spliced_span'][2]} months", "",
         "| Segment source (matched by equality) | M9 col | First | Last | Months |", "|---|---:|---|---|---:|"]  # fmt: skip
    for s in o["segments"]:
        L.append(f"| {s['source']} | {s['col']} | {s['first']} | {s['last']} | {s['months']} |")
    a = o["as_known_obs"]
    L += ["", f"As-known rule: quarter-end source {a['quarter_end_obs']} observations in {a['quarter_end_months']} months; "
          f"April source {a['april_obs']} observations in {a['april_months']} months; months where R differs from the "
          f"spliced value (window 1780-02 .. 2005-10): {a['changed_by_rule_in_window']}.", ""]  # fmt: skip
    for key, lab in (
        ("main", "Main dose D(m), dose months 1781-01 .. 2005-10"),
        ("bank_rate", "Bank Rate variant, dose months 1845-01 .. 2016-10"),
    ):
        p = o[key]
        L += [f"## {lab}", "",
              f"Gate rows {p['rows']} ({p['first']} .. {p['last']}); dropped by splice dummies {p['splice_drop']}; "
              f"by the usury rule {p['usury_drop']}" + (f" ({p['usury_first_last'][0]} .. {p['usury_first_last'][1]})" if p["usury_first_last"] else "") + "; "
              f"SD {p['sd']:.3f} points; acf1 {p['acf1']:.3f}; acf12 {p['acf12']:.3f}; end gap {p['end_gap_sd']:+.2f} SD "
              f"(surrogate family {p['family']}; gating: {p['surrogates_gating']}); corr with lvl {p['corr_lvl']:+.3f}.", "",
              "| Era | Rows | SD | acf1 | acf12 | share of D = 0 |", "|---|---:|---:|---:|---:|---:|"]  # fmt: skip
        for e, v in p["eras"].items():
            L.append(
                f"| {e} | {v['n']} | {v['sd']:.3f} | {v['acf1']:.3f} | {v['acf12']:.3f} | {v['zero_share']:.2f} |"
            )
        L.append("")
    L += ["## Power at a pooled (per-year) IR, against each design's own null critical value", "",
          "Reading (i): mean t / sqrt(years); reading (ii): direct annualised Sharpe of the implied portfolio. "
          "Power in %: at z / at the own critical value.", "",
          "| Design | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |",
          "|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|"]  # fmt: skip

    def rows_of(name: str, res: Sequence[Mapping[str, Any]], nd: int) -> None:
        for r in res:
            cells = []
            for x in r["readings"]:
                cells += [
                    f"{100 * x['t_power_z']:.1f} / {100 * x['t_power_crit']:.1f}",
                    f"{100 * x['s_power_z']:.1f} / {100 * x['s_power_crit']:.1f}",
                ]
            L.append(f"| {name} | {r['cell']} | {r['years']:.1f} | {r['rows_n']} | {r['null_crit']:.3f} ({nd:,}) | {r['ratio_t']:.3f} | {r['ratio_s']:.3f} | "
                     + " | ".join(cells) + f" | {100 * analytic(0.30, r['years'], r['null_crit']):.1f} |")  # fmt: skip

    for name, res in o["power"].items():
        rows_of(name, res, NULL_GUARD if "gate" in name else NULL_SHOWN)
    L += ["", "Earlier tests of `fed-hiking`'s mechanism, same yardstick and method (US: BIS US monthly rate, the hike flag, as W126's card proxied H.15; W126: the dose-side grid of its step 1):", "",
          "| Earlier test | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |",
          "|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|"]  # fmt: skip
    for name, res in o["earlier"].items():
        rows_of(name, res, NULL_SHOWN if "W126" in name else NULL_GUARD)
    if "posthoc" in o:
        L += ["", "POST HOC (after the carded run; never changes the guard figure below): a short-memory 'stale' noise cell on the gate design.", "",
              "| Design | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |",
              "|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|"]  # fmt: skip
        rows_of("main 1781-2005 (gate)", o["posthoc"], NULL_GUARD)
    if "amend_b" in o:
        ab = o["amend_b"]
        L += ["", "## Card amendment B (CoS ruling 2026-12-09, labelled 23:40 UTC): the untouched leg alone, and the years before 1962-05", "",
              "| Design | Cell | Years | Rows | Own crit (null draws) | pooled / per-market (i) | (ii) | IR 0.15 (i) | (ii) | **IR 0.30 (i)** | **(ii)** | IR 0.50 (i) | (ii) | analytic IR 0.30 at crit |",
              "|---|---|---:|---:|---|---:|---:|---|---|---|---|---|---|---:|"]  # fmt: skip
        rows_of("untouched leg (1781-1875, 1914-1951)", ab["untouched"], NULL_GUARD)
        rows_of("outcome month before 1962-05 (shown)", ab["pre_1962_05"], NULL_SHOWN)
        ok = ab["untouched_lowest"] >= 0.70
        L += ["", f"- Untouched-leg guard figure (lowest over the three cells and both readings): **{100 * ab['untouched_lowest']:.1f}%**; needs >= 70%: **{'MET' if ok else 'NOT MET: the lane stops at step 1'}**."]  # fmt: skip
    g = o["guard"]
    L += ["", "## Guard (the card's rule: lowest over the three carded cells and both readings)", "",
          f"- New design, lowest power at pooled IR 0.30 over cells and readings, own critical value: **{100 * g['new']:.1f}%**.",
          f"- Best earlier (the larger of each earlier test's lower reading): **{100 * g['best_earlier']:.1f}%** ({g['best_earlier_name']}); twice: {100 * 2 * g['best_earlier']:.1f}%.",
          f"- Guard (>= 70% and >= twice the best earlier): **{'PASSES' if g['passes'] else 'FAILS'}**.",
          f"- Unseen part beside it (Gaussian cell, lower reading): {100 * g['unseen']:.1f}%."]  # fmt: skip
    return "\n".join(L) + "\n"


def guard_of(o: Mapping[str, Any]) -> dict[str, Any]:
    new = lowest(o["power"]["main 1781-2005 (gate)"])
    best, name = -1.0, ""
    for k, res in o["earlier"].items():
        v = lowest(res)
        if v > best:
            best, name = v, k
    unseen = lowest(o["power"]["unseen part (1781-1875, 1914-1951)"])
    return {"new": new, "best_earlier": best, "best_earlier_name": name, "unseen": unseen,
            "passes": bool(new >= 0.70 and new >= 2 * best)}  # fmt: skip


POSTHOC_CELL = {"name": "stale (POST HOC)", "df": None, "w_slow": 0.6, "phi_slow": 0.5**12}


def posthoc() -> list[dict[str, Any]]:  # pragma: no cover - minutes of CPU, needs the cache
    """POST HOC (after the carded run showed the guard failing on the slow20 cell's direct-Sharpe
    reading): a short-memory noise cell closer to a stale index (60% of the variance in an AR(1)
    part with monthly autocorrelation 0.5: lag-1 0.30, lag-2 0.15, lag-12 about 0), on the gate
    design. Information for the lead; never changes the card's guard figure."""
    cols = load_m9()
    spl = cols[SPLICED]
    src = source_of(spl, {c: cols[c] for c in SOURCES})
    r, seg = as_known(spl, src)
    g = design_grid(relative(r, seg, LO, HI), LO, HI)
    return [guard_power(g, 12, "market", LAGS, NULL_GUARD, POSTHOC_CELL)]


SHARE_3P = 1962 * 12 + 4  # 1962-05: the share index rests on a third party's index from here


def amend_b() -> dict[str, Any]:  # pragma: no cover - minutes of CPU, needs the cache
    """Card amendment B (CoS ruling 2026-12-09, labelled 23:40 UTC): the guard on the untouched
    leg alone (dose months 1781-1875 and 1914-1951; seen: 1876-1913 Stuart 2022, 1952- the
    post-war papers), the card's three noise cells, 100,000 null draws; and, shown, the
    pre-registered sample whose outcome month (m + 2) is before 1962-05."""
    cols = load_m9()
    spl = cols[SPLICED]
    src = source_of(spl, {c: cols[c] for c in SOURCES})
    r, seg = as_known(spl, src)
    main = relative(r, seg, LO, HI)
    unseen = [m for m in main.rows if any(a <= m <= b for a, b in UNSEEN)]
    pre = [m for m in main.rows if m + 2 < SHARE_3P]
    g_un = design_grid(main, LO, HI, unseen)
    g_pre = design_grid(main, LO, HI, pre)
    out = {
        "untouched": [guard_power(g_un, 12, "market", LAGS, NULL_GUARD, c) for c in CELLS],
        "pre_1962_05": [guard_power(g_pre, 12, "market", LAGS, NULL_SHOWN, CELLS[0])],
    }
    out["untouched_lowest"] = lowest(out["untouched"])
    return out


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    js = RESULTS / "short-rate-uk-long-1-step1.json"
    if argv[1:2] == ["amendb"]:
        o = json.loads(js.read_text())
        o["amend_b"] = amend_b()
        js.write_text(json.dumps(o, indent=1) + "\n")
    elif argv[1:2] == ["posthoc"]:
        o = json.loads(js.read_text())
        o["posthoc"] = posthoc()
        js.write_text(json.dumps(o, indent=1) + "\n")
    elif argv[1:2] == ["report"]:
        o = json.loads(js.read_text())
    else:
        o = run()
        o["guard"] = guard_of(o)
        js.write_text(json.dumps(o, indent=1) + "\n")
    (RESULTS / "short-rate-uk-long-1-step1.md").write_text(report_md(o))
    print(report_md(o))


if __name__ == "__main__":
    main(sys.argv)
