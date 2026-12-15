# ruff: noqa: E501  (long table rows)
"""longdata-shorthold-1: dose-only R1 power for short-hold doses on the long untouched legs.

Card: research/cards/longdata-shorthold-1.md (pushed before any number). PLANNING ONLY: no
outcome (share, consol or commodity return, short rate) is read or computed; the Bank of England
workbook is not opened. Doses: #607's event months (`cabinetuklong1`), #604's cached rainfall file
(`droughtuklong1`), and a synthetic common AR(1) stand-in for an annual ENSO dose on the
four-century commodity panel's coverage mask (#584; only which cells hold a price is used).
Power: `shortrateuklong1.guard_power` (unchanged engine) with synthetic outcomes only.

    uv run python -I research/lib/p8audit.py research/lib/longdatashorthold1.py
        -> research/results/longdata-shorthold-1.md and .json (3 processes at most)
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import cabinetuklong1 as cab  # noqa: E402
import droughtuklong1 as dr  # noqa: E402
import shortrateuklong1 as sr  # noqa: E402

RESULTS = HERE.parents[0] / "results"
WORKERS = 3
NULL_GUARD = 100_000
NULL_SHOWN = 20_000
SEEDS = (sr.SEED, 9071)  # engine default; the seed of the review of #607
STALE_END = cab.STALE_END  # outcome months before 1825-04: the stale cell's rows
PANEL_DATE = "2026-12-09"  # longpanel-data-2's cache folder
GRAIN = ("RICE", "WHEAT")  # four-century series dropped for C1's non-grain leg (#596 rank 5)
ENSO_LEG = (1675, 1949)  # outcome years
EARLIER_BEST = {"W41": 0.105, "W32": 0.006, "W19": None}  # power-floor-1 (W19: not listed there)

# ------------------------------------------------------------------ A: cabinet, short holds


def cabinet_position(dm: Mapping[int, int], t: int, hold: int) -> float:
    """1 per event month among t-2 .. t-1-hold (skip one month, hold `hold` months); NaN where a
    needed dose month is outside #607's defined dose span."""
    ks = [t - k for k in range(cab.SKIP, cab.SKIP + hold)]
    if not all(cab.dose_defined(k) for k in ks):
        return float("nan")
    return float(sum(1 for k in ks if dm.get(k, 0) > 0))


def cabinet_grid(dm: Mapping[int, int], spans: Sequence[tuple[int, int]], hold: int) -> np.ndarray:
    lo, hi = cab.GRID
    out = np.full((hi - lo + 1, 1), np.nan)
    for a, b in spans:
        for t in range(a, b + 1):
            out[t - lo, 0] = cabinet_position(dm, t, hold)
    return out


# ------------------------------------------------------------------ B: rainfall, short holds

B_LO, B_HI = dr.LO, dr.HI  # outcome months 1767-05 .. 1961-12 (#604's leg)


def rain_month(rain: Mapping[int, float]) -> dict[int, float]:
    """D1: standardised one-month rainfall (calendar-month climatology over #604's dose span)."""
    return dr.standardise(dr.rolling_sum(rain, 1), dr.CLIM_LO, dr.CLIM_HI)


def rain_summer(rain: Mapping[int, float]) -> dict[int, float]:
    """D3 at August: standardised June-August total (same climatology rule, August months)."""
    d3 = dr.standardise(dr.rolling_sum(rain, 3), dr.CLIM_LO, dr.CLIM_HI)
    return {m: v for m, v in d3.items() if m % 12 == 7}


def rain_grid(fn: Callable[[int], float], lo: int = B_LO, hi: int = B_HI) -> np.ndarray:
    """(T, 1) grid over outcome months lo..hi (grid origin cab.GRID[0] is not used here: own
    origin lo), demeaned over its finite rows."""
    g = np.array([[fn(t)] for t in range(lo, hi + 1)])
    ok = np.isfinite(g)
    g[ok] -= g[ok].mean()
    return g


def b_position(kind: str, d1: Mapping[int, float], ds: Mapping[int, float], t: int) -> float:
    nan = float("nan")
    if kind == "B1":  # one-month hold, one-month skip
        return d1.get(t - 2, nan)
    if kind == "B3":  # two-month hold
        a, b = d1.get(t - 2, nan), d1.get(t - 3, nan)
        return (a + b) / 2.0
    if kind == "B2":  # June-August total, held in October only
        if t % 12 != 9:
            return 0.0 if (t - t % 12 + 7) in ds else nan
        return ds.get(t - 2, nan)
    raise ValueError(kind)


def b_stale_rows(lo: int = B_LO, hi: int = B_HI) -> np.ndarray:
    return np.arange(lo, hi + 1) < STALE_END


# ------------------------------------------------------------------ C: annual ENSO stand-in


def enso_mask(drop_grain: bool) -> np.ndarray:  # pragma: no cover - needs the cache
    """Coverage mask (years, series): a price at t and t-1, outcome years ENSO_LEG, series with at
    least one row. Only presence (price > 0) is read, as #584."""
    import longpaneldata2 as lp

    years, cols = lp.fourcentury_grid(PANEL_DATE)
    names = [n for n in cols if not (drop_grain and n in GRAIN)]
    g = np.array([[x is not None and x > 0 for x in cols[n]] for n in names]).T
    ok = g.copy()
    ok[1:] &= g[:-1]
    ok[0] = False
    idx = [i for i, y in enumerate(years) if ENSO_LEG[0] <= y <= ENSO_LEG[1]]
    sub = ok[idx]
    sub = sub[:, sub.any(axis=0)]
    return sub[sub.any(axis=1)]


def enso_dose(mask: np.ndarray, rho: float, seed: int = 4242) -> np.ndarray:
    """A common AR(1) dose (one value per year, the same for every series) at annual acf1 rho on
    the mask; NaN off it. A stand-in: the reconstruction is not on disk."""
    rng = np.random.default_rng([seed, *mask.shape, int(round(rho * 100))])
    tt = mask.shape[0]
    e = rng.standard_normal(tt + 50)
    x = np.empty_like(e)
    x[0] = e[0]
    for t in range(1, len(e)):
        x[t] = rho * x[t - 1] + np.sqrt(1 - rho * rho) * e[t]
    col = x[50:, None] * np.ones((1, mask.shape[1]))
    return np.where(mask, col, np.nan)


# ------------------------------------------------------------------ dose properties


def acf_rows(g: np.ndarray) -> dict[str, float]:
    """acf of the position on its finite rows (single series; consecutive in calendar)."""
    x = g[:, 0]
    ok = np.isfinite(x)
    v = x[ok]
    return {"rows": int(ok.sum()), "years": float(ok.sum() / 12), "acf1": sr.acf(v, 1),
            "acf2": sr.acf(v, 2), "acf3": sr.acf(v, 3), "acf12": sr.acf(v, 12),
            "share_nonzero": float((np.abs(v) > 1e-12).mean())}  # fmt: skip


# ------------------------------------------------------------------ jobs

Job = tuple[str, str, int, int, int]  # (design, extra, cell index, null draws, seed)

MONTHLY_CELLS = cab.CELLS  # Gaussian, t(4), slow20, stale
ANNUAL_CELLS = sr.CELLS  # Gaussian, t(4), slow20


def design_grid(design: str, extra: str) -> tuple[np.ndarray, int, int, np.ndarray | None]:
    """(grid, ppy, lags, stale-row mask or None)."""
    if design.startswith("A"):
        dm, _ = cab.event_months()
        hold = {"A1": 1, "A1s": 1, "A2": 2, "A3": 3, "A6": 6}[design]
        spans = cab.FROM_1825 if design == "A1s" else cab.LEG
        return cabinet_grid(dm, spans, hold), 12, cab.LAGS, cab.stale_rows()
    if design.startswith("B"):
        rain = dr.load()
        d1, ds = rain_month(rain), rain_summer(rain)
        g = rain_grid(lambda t: b_position(design, d1, ds, t))
        return g, 12, dr.LAGS, b_stale_rows()
    if design.startswith("C"):  # pragma: no cover - needs the cache
        rho = float(extra)
        m = enso_mask(drop_grain=(design == "C1"))
        return enso_dose(m, rho), 1, 2, None
    raise ValueError(design)


def _job(args: Job) -> tuple[Job, dict[str, Any]]:  # pragma: no cover - needs the cache
    design, extra, ci, nd, seed = args
    g, ppy, lags, stale = design_grid(design, extra)
    cells = MONTHLY_CELLS if ppy == 12 else ANNUAL_CELLS
    cell = cells[ci]
    cab.set_stale(stale if cell.get("stale") else None)
    try:
        r = sr.guard_power(g, ppy, "market", lags, nd, cell, seed=seed)
    finally:
        cab.set_stale(None)
    return args, r


GUARD_ROWS = ("A1", "B1", "B2")
SHOWN_ROWS = ("A1s", "A2", "A3", "B3")
ENSO_RHOS = ("0.0", "0.2", "0.4")


def jobs() -> list[Job]:
    out: list[Job] = []
    for seed in SEEDS:
        for d in GUARD_ROWS:
            out += [(d, "", ci, NULL_GUARD, seed) for ci in range(len(MONTHLY_CELLS))]
        out += [("C1", "0.2", ci, NULL_GUARD, seed) for ci in range(len(ANNUAL_CELLS))]
    for d in SHOWN_ROWS:
        out += [(d, "", ci, NULL_SHOWN, SEEDS[0]) for ci in range(len(MONTHLY_CELLS))]
    for rho in ("0.0", "0.4"):
        out += [("C1", rho, ci, NULL_SHOWN, SEEDS[0]) for ci in range(len(ANNUAL_CELLS))]
    out += [("C0", "0.2", ci, NULL_SHOWN, SEEDS[0]) for ci in range(len(ANNUAL_CELLS))]
    return out


def props_all() -> dict[str, Any]:  # pragma: no cover - needs the cache
    out: dict[str, Any] = {}
    for d in (*GUARD_ROWS, *SHOWN_ROWS, "A6"):
        g, *_ = design_grid(d, "")
        out[d] = acf_rows(g)
    for d in ("C1", "C0"):
        m = enso_mask(drop_grain=(d == "C1"))
        out[d] = {"years": int(m.shape[0]), "series": int(m.shape[1]), "rows": int(m.sum())}
        for rho in ENSO_RHOS:
            x = enso_dose(m, float(rho))
            col = np.nanmean(x, axis=1)
            out[d][f"acf1_at_{rho}"] = sr.acf(col, 1)
    return out


def run(workers: int = WORKERS) -> dict[str, Any]:  # pragma: no cover - minutes of CPU
    from multiprocessing import get_context

    out: dict[str, Any] = {"z": sr.Z, "mechanisms": sr.MECHANISMS, "props": props_all()}
    with get_context("spawn").Pool(workers) as pool:
        res = pool.map(_job, jobs(), chunksize=1)
    out["power"] = [{"design": a[0], "extra": a[1], "cell_index": a[2], "null_draws": a[3],
                     "seed": a[4], **r} for a, r in res]  # fmt: skip
    return out


# ------------------------------------------------------------------ summary


def lowest_by(power: Sequence[Mapping[str, Any]], design: str, extra: str = "",
              seed: int | None = None, ir: float = 0.30) -> dict[str, Any]:  # fmt: skip
    """Lowest power at pooled IR `ir` over cells and both readings for one design (and seed)."""
    best: dict[str, Any] = {"power": 2.0}
    for r in power:
        if r["design"] != design or r["extra"] != extra or (seed is not None and r["seed"] != seed):
            continue
        for x in r["readings"]:
            if abs(x["pooled_ir"] - ir) > 1e-12:
                continue
            for key, lab in (("t_power_crit", "mean-t"), ("s_power_crit", "direct-Sharpe")):
                if x[key] < best["power"]:
                    best = {"power": x[key], "cell": r["cell"], "reading": lab, "seed": r["seed"]}
    return best


LABELS = {
    "A1": "W41 `cabinet-collapse`, event month, one-month hold (m+2)",
    "A1s": "same, from 1825-04 (stale years out; shown)",
    "A2": "same, two-month hold (map)",
    "A3": "same, three-month hold (map)",
    "B1": "W32 `drought-inflation` (wet sign), one-month rainfall, one-month hold",
    "B2": "same, June-August rainfall, held in October only",
    "B3": "same, one-month rainfall, two-month hold (map)",
    "C1": "W19 `enso-commodity`, annual, non-grain, synthetic common AR(1) stand-in",
    "C0": "same, all series incl. grain (shown)",
}


def report_md(o: Mapping[str, Any]) -> str:
    p, pw = o["props"], o["power"]
    L = ["# longdata-shorthold-1: dose-only R1 power for short-hold doses (no outcome read)", "",
         f"Bar 0.10 / {o['mechanisms']} mechanisms, z {o['z']:.3f}. Code `research/lib/longdatashorthold1.py`; "
         "engine `shortrateuklong1.guard_power` (unchanged). Synthetic outcomes only. Power in %, at the design's own "
         "null critical value; reading (i) mean t, (ii) direct annualised Sharpe.", "",
         "## Dose properties (position on the leg's rows)", "",
         "| Design | Rows | Years | acf1 | acf2 | acf3 | acf12 | Share of rows non-zero |", "|---|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for d in (*GUARD_ROWS, *SHOWN_ROWS, "A6"):
        q = p[d]
        L.append(
            f"| {d} | {q['rows']} | {q['years']:.1f} | {q['acf1']:.3f} | {q['acf2']:.3f} | {q['acf3']:.3f} | {q['acf12']:.3f} | {100 * q['share_nonzero']:.1f}% |"
        )
    for d in ("C1", "C0"):
        q = p[d]
        L.append(f"| {d} (annual) | {q['rows']} cells, {q['series']} series | {q['years']} | "
                 + ", ".join(f"{q[f'acf1_at_{r}']:.3f} (target {r})" for r in ENSO_RHOS) + " | | | | |")  # fmt: skip
    L += ["", "## Power by cell", "",
          "| Design | Extra | Seed | Cell | Years | Own crit (null draws) | Ratio t / s | IR 0.15 (i) / (ii) | **IR 0.30 (i)** | **IR 0.30 (ii)** | IR 0.50 (i) / (ii) | analytic 0.30 |",
          "|---|---|---:|---|---:|---|---|---|---:|---:|---|---:|"]  # fmt: skip
    for r in pw:
        rd = {round(x["pooled_ir"], 2): x for x in r["readings"]}
        a, b, c = rd[0.15], rd[0.3], rd[0.5]
        L.append(f"| {r['design']} | {r['extra'] or '-'} | {r['seed']} | {r['cell']} | {r['years']:.1f} | {r['null_crit']:.3f} ({r['null_draws']:,}) | "
                 f"{r['ratio_t']:.3f} / {r['ratio_s']:.3f} | {100 * a['t_power_crit']:.1f} / {100 * a['s_power_crit']:.1f} | "
                 f"{100 * b['t_power_crit']:.1f} | {100 * b['s_power_crit']:.1f} | {100 * c['t_power_crit']:.1f} / {100 * c['s_power_crit']:.1f} | "
                 f"{100 * sr.analytic(0.30, r['years'], r['null_crit']):.1f} |")  # fmt: skip
    L += ["", "## Lowest at pooled IR 0.30 (over cells and both readings)", "",
          "| Design | Extra | Seed 1313 | Seed 9071 | Lower | Clears 0.70 |", "|---|---|---|---|---:|---|"]  # fmt: skip
    rows = (
        [(d, "") for d in (*GUARD_ROWS, *SHOWN_ROWS)]
        + [("C1", r) for r in ENSO_RHOS]
        + [("C0", "0.2")]
    )
    for d, ex in rows:
        s1, s2 = lowest_by(pw, d, ex, SEEDS[0]), lowest_by(pw, d, ex, SEEDS[1])
        lo = lowest_by(pw, d, ex)

        def f(x: Mapping[str, Any]) -> str:
            return (
                "-" if x["power"] > 1 else f"{100 * x['power']:.1f} ({x['cell']}, {x['reading']})"
            )

        L.append(
            f"| {d}: {LABELS[d]} | {ex or '-'} | {f(s1)} | {f(s2)} | {100 * lo['power']:.1f} | {'yes' if lo['power'] >= 0.70 else 'no'} |"
        )
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    if argv[:1] == ["props"]:
        print(json.dumps(props_all(), indent=1))
        return
    o = run()
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "longdata-shorthold-1.json").write_text(
        json.dumps(o, indent=1, default=float) + "\n"
    )
    (RESULTS / "longdata-shorthold-1.md").write_text(report_md(o))
    print(report_md(o))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
