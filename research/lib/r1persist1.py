# ruff: noqa: E501  (long table rows)
"""Lane r1-persistence-map-1: R1's readings of "pooled per-year IR 0.30" over dose persistence and
years, a power and size map; plus a seed-stable ratio probe for `shortrateuklong1.guard_power`.
Card: research/cards/r1-persistence-map-1.md (pushed before any number).

Synthetic only: an AR(1) dose drawn fresh per draw, synthetic outcome noise, one market, monthly,
the house DK / Newey-West t with 12 Bartlett lags (`powercalib1.dk_bt`). No outcome, no cache in
the map. Part (a) rebuilds three designs' dose grids by their own code (dose only) and re-runs
their guards with the probe options; run it under the P8 audit hook.

    uv run python -I research/lib/r1persist1.py map [workers]     # -> results/r1-persistence-map-1-map.json
    uv run python -I research/lib/p8audit.py research/lib/r1persist1.py probe [workers]   # -> ...-probe.json
    uv run python -I research/lib/r1persist1.py report            # -> results/r1-persistence-map-1.md

Offline tests: tests/test_r1persist1.py.
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from statistics import NormalDist
from typing import Any

import numpy as np
from scipy.signal import lfilter
from scipy.stats import t as student_t

sys.path.insert(0, str(Path(__file__).resolve().parent))
import powercalib1 as pc  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SCRATCH = Path(os.environ.get("R1P_SCRATCH", "/tmp"))  # partial checkpoints (never committed)
ND = NormalDist()
PPY = 12
LAGS = 12
POOLED = 0.30
BAR_Q = 1 - 0.10 / pc.MECHANISMS  # R1's bar quantile (0.10 / 150)
Z05 = ND.inv_cdf(0.95)
RHOS = (0.0, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 0.97)
YEARS = (100, 155, 200, 300, 400)
NULL_DRAWS = 100_000
DRAWS = 20_000
BATCH = 500
SEED = 20261215
READINGS = ("i", "ii", "iii", "iv")
READING_NAMES = {
    "i": "mean-t (R1 reading (i))",
    "ii": "direct Sharpe x sqrt(12) (R1 reading (ii))",
    "iii": "annual-sum Sharpe",
    "iv": "HAC Sharpe, 12 Bartlett lags",
}


@dataclass(frozen=True)
class NoiseCell:
    name: str
    df: float | None = None  # Student-t innovations of the iid part
    w_slow: float = 0.0  # share of the variance in an AR(1) part
    phi_month: float = 0.0  # its monthly coefficient


CELLS = (
    NoiseCell("Gaussian"),
    NoiseCell("t(4)", df=4.0),
    NoiseCell("slow20", w_slow=0.2, phi_month=0.5 ** (1 / 12)),  # powercalib1.SLOW[0]
    NoiseCell("stale", w_slow=0.6, phi_month=0.5),  # shortrateuklong1.POSTHOC_CELL
)


# ------------------------------------------------------------------ draws


def ar1(rng: np.random.Generator, t: int, s: int, rho: float) -> np.ndarray:
    """(T, S) unit-variance stationary AR(1) paths."""
    u = rng.standard_normal((t, s))
    if rho == 0.0:
        return u
    u[1:] *= math.sqrt(1 - rho * rho)
    return np.asarray(lfilter([1.0], [1.0, -rho], u, axis=0))


def noise(rng: np.random.Generator, t: int, s: int, cell: NoiseCell) -> np.ndarray:
    if cell.df is None:
        e = rng.standard_normal((t, s))
    else:
        e = rng.standard_t(cell.df, (t, s)) / math.sqrt(cell.df / (cell.df - 2))
    if cell.w_slow <= 0:
        return e
    return math.sqrt(1 - cell.w_slow) * e + math.sqrt(cell.w_slow) * ar1(rng, t, s, cell.phi_month)


# ------------------------------------------------------------------ per-draw statistics


def bartlett_lrv(a: np.ndarray, b: np.ndarray, lags: int = LAGS) -> np.ndarray:
    """Bartlett long-run (cross) covariance per column of two (T, S) series, each already
    demeaned, normalised by T (Newey-West): G(0) + sum_l w_l (G_ab(l) + G_ba(l))."""
    t = a.shape[0]
    v = (a * b).sum(axis=0)
    for lag in range(1, lags + 1):
        w = 1 - lag / (lags + 1)
        if a is b:
            v = v + 2 * w * (a[lag:] * a[:-lag]).sum(axis=0)
        else:
            v = v + w * ((a[lag:] * b[:-lag]).sum(axis=0) + (b[lag:] * a[:-lag]).sum(axis=0))
    return v / t


def draw_stats(
    x: np.ndarray, e: np.ndarray, lags: int = LAGS, ppy: int = PPY, full: bool = True
) -> dict[str, np.ndarray]:
    """Per draw (columns of the (T, S) dose x and noise e), everything every reading and test
    needs. With d~ the demeaned dose at unit SD and y = beta d~ + e: the DK t is t0 + beta B
    (powercalib1.calendars_bt / dk_bt, market effects, one market); the implied portfolio is
    p = d~ y = beta r + q with r = d~^2, q = d~ e. full=False: only what the null tests need."""
    tt = x.shape[0]
    d = x - x.mean(axis=0)
    d0 = d / np.sqrt((d * d).mean(axis=0))
    ec = e - e.mean(axis=0)
    m = (d0 * ec).sum(axis=0)
    u = ec - d0 * (m / tt)
    g = d0 * u
    v = (g * g).sum(axis=0)
    for lag in range(1, lags + 1):
        v = v + 2 * (1 - lag / (lags + 1)) * (g[lag:] * g[:-lag]).sum(axis=0)
    sv = np.sqrt(v)
    q = d0 * e
    qc = q - q.mean(axis=0)
    yrs = tt // ppy
    qa = q[: yrs * ppy].reshape(yrs, ppy, -1).sum(axis=1)
    if not full:
        return {"t0": m / sv, "mq": q.mean(axis=0), "vq": q.var(axis=0, ddof=1),
                "amq": qa.mean(axis=0), "avq": qa.var(axis=0, ddof=1), "lq": bartlett_lrv(qc, qc, lags)}  # fmt: skip
    r = d0 * d0
    rc = r - r.mean(axis=0)
    ra = r[: yrs * ppy].reshape(yrs, ppy, -1).sum(axis=1)
    return {
        "t0": m / sv, "B": tt / sv,
        "mq": q.mean(axis=0), "mr": r.mean(axis=0),
        "vr": r.var(axis=0, ddof=1), "vq": q.var(axis=0, ddof=1),
        "crq": (rc * qc).sum(axis=0) / (tt - 1),
        "amr": ra.mean(axis=0), "amq": qa.mean(axis=0),
        "avr": ra.var(axis=0, ddof=1), "avq": qa.var(axis=0, ddof=1),
        "acrq": ((ra - ra.mean(axis=0)) * (qa - qa.mean(axis=0))).sum(axis=0) / (yrs - 1),
        "lr": bartlett_lrv(rc, rc, lags), "lq": bartlett_lrv(qc, qc, lags), "lrq": bartlett_lrv(rc, qc, lags),
    }  # fmt: skip


def sharpe(st: Mapping[str, np.ndarray], reading: str, beta: float, ppy: int = PPY) -> np.ndarray:
    """Per-draw annualised Sharpe of p = beta r + q under reading ii / iii / iv."""
    if reading == "ii":
        mu = beta * st["mr"] + st["mq"]
        var = beta**2 * st["vr"] + 2 * beta * st["crq"] + st["vq"]
        return mu / np.sqrt(var) * math.sqrt(ppy)
    if reading == "iii":
        mu = beta * st["amr"] + st["amq"]
        var = beta**2 * st["avr"] + 2 * beta * st["acrq"] + st["avq"]
        return mu / np.sqrt(var)
    if reading == "iv":
        mu = beta * st["mr"] + st["mq"]
        lrv = beta**2 * st["lr"] + 2 * beta * st["lrq"] + st["lq"]
        return mu / np.sqrt(lrv) * math.sqrt(ppy)
    raise ValueError(reading)


def null_tests(st: Mapping[str, np.ndarray], years: int, ppy: int = PPY) -> dict[str, np.ndarray]:
    """The four one-sided test statistics at beta = 0 (false-positive checks)."""
    t = years * ppy
    return {
        "T1": st["t0"],
        "T2": st["mq"] / np.sqrt(st["vq"]) * math.sqrt(t),
        "T3": st["amq"] / np.sqrt(st["avq"]) * math.sqrt(years),
        "T4": st["mq"] / np.sqrt(st["lq"] / t),
    }


def concat(parts: Sequence[Mapping[str, np.ndarray]]) -> dict[str, np.ndarray]:
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def simulate(
    cell: NoiseCell, rho: float, years: int, n: int, seed: Sequence[int], batch: int = BATCH,
    full: bool = True,
) -> dict[str, np.ndarray]:  # fmt: skip
    rng = np.random.default_rng(list(seed))
    tt = years * PPY
    out = []
    for start in range(0, n, batch):
        s = min(batch, n - start)
        out.append(draw_stats(ar1(rng, tt, s, rho), noise(rng, tt, s, cell), full=full))
    return concat(out)


# ------------------------------------------------------------------ one map point


def point(
    ci: int, ri: int, years: int, null_draws: int = NULL_DRAWS, draws: int = DRAWS
) -> dict[str, Any]:
    cell, rho = CELLS[ci], RHOS[ri]
    nul = simulate(cell, rho, years, null_draws, (SEED, ci, ri, years, 0), full=False)
    pw = simulate(cell, rho, years, draws, (SEED, ci, ri, years, 1))
    t0n = nul["t0"]
    c_bar = float(np.quantile(t0n, BAR_Q))
    c_05 = float(np.quantile(t0n, 0.95))
    tests = null_tests(nul, years)
    t3crit = float(student_t.ppf(0.95, years - 1))
    size = {"T1": float((tests["T1"] >= Z05).mean()), "T2": float((tests["T2"] >= Z05).mean()),
            "T3": float((tests["T3"] >= t3crit).mean()), "T4": float((tests["T4"] >= Z05).mean())}  # fmt: skip
    b30 = POOLED / math.sqrt(PPY)
    ratio = {"i": float(b30 * pw["B"].mean() / math.sqrt(years) / POOLED)}
    for k in ("ii", "iii", "iv"):
        ratio[k] = float(sharpe(pw, k, b30).mean() / POOLED)
    power_bar, power_05, ir_mkt = {}, {}, {}
    for k in READINGS:
        ir = POOLED / ratio[k]
        beta = ir / math.sqrt(PPY)
        t = pw["t0"] + beta * pw["B"]
        ir_mkt[k] = ir
        power_bar[k] = float((t >= c_bar).mean())
        power_05[k] = float((t >= c_05).mean())
    return {"cell": cell.name, "rho": rho, "years": years, "null_draws": null_draws, "draws": draws,
            "c_bar": c_bar, "c_05": c_05, "size": size, "ratio": ratio, "ir_market": ir_mkt,
            "power_bar": power_bar, "power_05": power_05,
            "null_t0_mean": float(t0n.mean()), "null_t0_sd": float(t0n.std())}  # fmt: skip


def _job(args: tuple[int, int, int]) -> dict[str, Any]:  # pragma: no cover - CPU
    return point(*args)


def run_map(
    workers: int = 4, years: Sequence[int] = YEARS
) -> list[dict[str, Any]]:  # pragma: no cover - tens of CPU minutes
    from multiprocessing import get_context

    jobs = [(ci, ri, y) for y in years for ci in range(len(CELLS)) for ri in range(len(RHOS))]
    tag = "-".join(str(y) for y in years)
    out: list[dict[str, Any]] = []
    with get_context("spawn").Pool(workers) as pool:
        for r in pool.imap_unordered(_job, jobs, chunksize=1):
            out.append(r)
            print(
                f"{r['cell']} rho {r['rho']} years {r['years']} done ({len(out)}/{len(jobs)})",
                flush=True,
            )
            partial = SCRATCH / f"r1-persistence-map-1-map-{tag}.partial.json"
            partial.write_text(json.dumps(out) + "\n")
    out.sort(key=lambda r: ([c.name for c in CELLS].index(r["cell"]), r["years"], r["rho"]))
    return out


def crossing(
    rows: Sequence[Mapping[str, Any]],
    cell: str,
    years: int,
    reading: str,
    level: float = 0.70,
    key: str = "power_bar",
) -> list[float]:
    """rho values where the power under `reading` falls through `level` (linear interpolation)."""
    pts = sorted(
        (r["rho"], r[key][reading]) for r in rows if r["cell"] == cell and r["years"] == years
    )
    out = []
    for (a, pa), (b, pb) in zip(pts, pts[1:], strict=False):
        if (pa - level) * (pb - level) < 0:
            out.append(a + (pa - level) / (pa - pb) * (b - a))
        elif pb == level:
            out.append(b)
    return out


# ------------------------------------------------------------------ (a) the probe study (needs the cache)

PROBE_SEEDS_OLD = 5  # recorded seed + 4 others
PROBE_SEEDS_NEW = 3
STABLE = 50_000


def guard_grid(
    design: str, ci: int
) -> tuple[np.ndarray, dict[str, Any], int, int]:  # pragma: no cover - cache
    """(dose grid, cell, lags, null draws) of a design's guard leg, built by the design's own code
    (dose only; the outcome is never read). #607's stale cell is switched on by the caller."""
    import shortrateuklong1 as sr

    if design == "586":
        cols = sr.load_m9()
        src = sr.source_of(cols[sr.SPLICED], {c: cols[c] for c in sr.SOURCES})
        r, seg = sr.as_known(cols[sr.SPLICED], src)
        return (
            sr.design_grid(sr.relative(r, seg, sr.LO, sr.HI), sr.LO, sr.HI),
            dict(sr.CELLS[ci]),
            sr.LAGS,
            sr.NULL_GUARD,
        )
    if design == "604":
        import droughtuklong1 as dr

        d = dr.standardise(dr.rolling_sum(dr.load(), dr.WINDOW), dr.CLIM_LO, dr.CLIM_HI)
        return dr.grid(d, dr.LO, dr.HI), dict(sr.CELLS[ci]), dr.LAGS, dr.NULL_GUARD
    if design == "607":
        import cabinetuklong1 as cb

        dm, _ = cb.event_months()
        return cb.grid(dm, cb.LEG), dict(cb.CELLS[ci]), cb.LAGS, cb.NULL_GUARD
    raise ValueError(design)


def probe_settings() -> list[tuple[int, int]]:
    import shortrateuklong1 as sr

    return [(500, sr.SEED + 1000 * k) for k in range(PROBE_SEEDS_OLD)] + [
        (STABLE, sr.SEED + 1000 * k) for k in range(PROBE_SEEDS_NEW)
    ]


def _probe_job(args: tuple[str, int]) -> dict[str, Any]:  # pragma: no cover - cache, CPU
    """One guard cell of one design: the two ratios under every probe setting
    (`shortrateuklong1.probe_ratios`, as guard_power), then ONE main run with every setting's
    plants at pooled IR 0.30, the recorded main seed, draws and null draws. design_power's noise
    stream does not depend on the number of IRs, so each plant's power equals what guard_power
    gives with that probe; the recorded probe seed at 500 draws must reproduce the record."""
    design, ci = args
    import cabinetuklong1 as cb
    import shortrateuklong1 as sr

    g, cell, lags, nd = guard_grid(design, ci)
    cb.set_stale(cb.stale_rows() if cell.get("stale") else None)
    try:
        sets = probe_settings()
        ratios = [sr.probe_ratios(g, 12, lags, "market", cell, pdr, ps) for pdr, ps in sets]
        irs = (0.0, *(POOLED / rt for rt, _ in ratios), *(POOLED / rs for _, rs in ratios))
        res = pc.design_power(
            g,
            irs=irs,
            draws=sr.DRAWS,
            seed=sr.SEED,
            null_draws=nd,
            **sr._cell_kw(12, lags, "market", cell),
        )
    finally:
        cb.set_stale(None)
    n = len(sets)
    rows = res["rows"]
    out = []
    for j, ((pdr, ps), (rt, rs)) in enumerate(zip(sets, ratios, strict=True)):
        out.append({"probe_draws": pdr, "probe_seed": ps, "ratio_t": rt, "ratio_s": rs,
                    "power_t": rows[1 + j]["power_a_null"], "power_s": rows[1 + n + j]["power_a_null"]})  # fmt: skip
    return {"design": design, "ci": ci, "cell": cell["name"], "null_crit": res["null_crit"],
            "years": res["dose"]["years"], "settings": out}  # fmt: skip


def dose_acf(g: np.ndarray, lag: int) -> float:
    """Lag autocorrelation of a (T, 1) dose grid over pairs of defined months (demeaned on its
    defined months), as powercalib1.pooled_acf1 at lag 1."""
    x = g[:, 0]
    mk = np.isfinite(x)
    v = np.where(mk, x - x[mk].mean(), 0.0)
    both = mk[lag:] & mk[:-lag]
    return float((v[lag:] * v[:-lag] * both).sum() / (v * v).sum())


def equivalent_rho(cell: NoiseCell, f: float) -> float:
    """The AR(1) dose acf1 whose full long-run factor F in `cell` equals f (bisection)."""
    lo, hi = 0.0, 0.999
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if lrv_factor(cell, mid) < f else (lo, mid)
    return (lo + hi) / 2


def design_factors() -> list[dict[str, Any]]:  # pragma: no cover - cache
    """POST HOC (after the map showed AR(1) doses far below the three designs' recorded mean-t
    figures at the same acf1): each guard dose's own long-run factor F in slow20 and stale
    (1 + 2 sum_l acf_dose(l) acf_noise(l), all lags to 600 and the 12 Bartlett lags) and the AR(1)
    acf1 with the same full F. Dose only."""
    out = []
    for d in PROBE_CELLS:
        g, _, _, _ = guard_grid(d, 0)
        acfs = [dose_acf(g, k) for k in range(1, 601)]
        row: dict[str, Any] = {"design": d, "acf": {k: acfs[k - 1] for k in (1, 3, 6, 12, 24, 60)}}
        for c in CELLS[2:]:
            full = 1 + 2 * sum(a * c.w_slow * c.phi_month**k for k, a in enumerate(acfs, 1))
            b12 = 1 + 2 * sum(
                (1 - k / 13) * acfs[k - 1] * c.w_slow * c.phi_month**k for k in range(1, 13)
            )
            row[c.name] = {
                "sqrtF_full": math.sqrt(full),
                "sqrtF_12": math.sqrt(b12),
                "equiv_rho": equivalent_rho(c, full),
            }
        out.append(row)
    return out


PROBE_CELLS = {"586": 3, "604": 3, "607": 4}


def run_probe(workers: int = 4) -> list[dict[str, Any]]:  # pragma: no cover - cache, CPU
    from multiprocessing import get_context

    jobs = [(d, ci) for d, nc in PROBE_CELLS.items() for ci in range(nc)]
    out: list[dict[str, Any]] = []
    with get_context("spawn").Pool(workers) as pool:
        for r in pool.imap_unordered(_probe_job, jobs, chunksize=1):
            out.append(r)
            print(f"{r['design']} {r['cell']} done ({len(out)}/{len(jobs)})", flush=True)
            (SCRATCH / "r1-persistence-map-1-probe.partial.json").write_text(json.dumps(out) + "\n")
    out.sort(key=lambda r: (r["design"], r["ci"]))
    return out


# ------------------------------------------------------------------ the algebra (no draws)


def q_acf(cell: NoiseCell, rho: float, lag: int) -> float:
    """Lag autocorrelation of q = d~ e for an AR(1) dose (rho) independent of the cell's noise:
    the product of the two autocorrelations (d~ and e each unit variance)."""
    return rho**lag * cell.w_slow * cell.phi_month**lag


def lrv_factor(cell: NoiseCell, rho: float, lags: int | None = None, horizon: int = 4800) -> float:
    """Long-run variance of q over its variance: 1 + 2 sum_l w_l acf(l); Bartlett weights with
    `lags` lags, or every lag up to `horizon` with weight 1 (the population value) if lags is None."""
    if lags is None:
        return 1 + 2 * sum(q_acf(cell, rho, k) for k in range(1, horizon))
    return 1 + 2 * sum((1 - k / (lags + 1)) * q_acf(cell, rho, k) for k in range(1, lags + 1))


def report_algebra() -> list[str]:
    L = [
        "## The algebra: serial correlation of the implied portfolio p = d~ y (no draws)",
        "",
        "At beta near 0, p is q = d~ e, whose lag-l autocorrelation is acf_dose(l) x acf_noise(l) (independent unit-variance parts). "
        "Reading (ii) scales the monthly Sharpe by sqrt(12), which is right only if q is serially uncorrelated; the t of 200 years of q is about "
        "IR x sqrt(years) / sqrt(F), F = long-run variance / variance. Table: sqrt(F) in full (every lag) and with the gate's 12 Bartlett lags.",
        "",
        "| dose acf1 | " + " | ".join(f"{c.name} sqrt(F) full / 12 lags" for c in CELLS) + " |",
        "|---|" + "---|" * len(CELLS),
    ]
    for rho in RHOS:
        L.append(
            f"| {rho:g} | "
            + " | ".join(
                f"{math.sqrt(lrv_factor(c, rho)):.3f} / {math.sqrt(lrv_factor(c, rho, LAGS)):.3f}"
                for c in CELLS
            )
            + " |"
        )
    L.append("")
    return L


# ------------------------------------------------------------------ report


def _pct(v: float) -> str:
    return f"{100 * v:.1f}"


def _rows(m: Sequence[Mapping[str, Any]], cell: str, years: int) -> list[Mapping[str, Any]]:
    return sorted(
        (r for r in m if r["cell"] == cell and r["years"] == years), key=lambda r: r["rho"]
    )


def report_map(m: Sequence[Mapping[str, Any]]) -> list[str]:
    years = sorted({r["years"] for r in m})
    rhos = sorted({r["rho"] for r in m})
    cells = [c.name for c in CELLS if any(r["cell"] == c.name for r in m)]
    by = {(r["cell"], r["rho"], r["years"]): r for r in m}
    L = [
        "## Map: power at pooled IR 0.30, R1's basis (DK t >= the cell's own simulated bar critical value, 100,000 null draws)",
        "",
        "Each entry: reading (i) mean-t / reading (ii) direct Sharpe x sqrt(12), in %. 20,000 draws per point (power SE <= 0.35 pp).",
        "",
    ]
    for c in cells:
        L += [
            f"### {c}",
            "",
            "| dose acf1 | " + " | ".join(f"{y} y" for y in years) + " |",
            "|---|" + "---|" * len(years),
        ]
        for rho in rhos:
            cells_ = [
                f"{_pct(by[c, rho, y]['power_bar']['i'])} / {_pct(by[c, rho, y]['power_bar']['ii'])}"
                if (c, rho, y) in by
                else "-"
                for y in years
            ]
            L.append(f"| {rho:g} | " + " | ".join(cells_) + " |")
        L.append("")
    L += [
        "## Where reading (ii) falls through 0.70 (linear interpolation in dose acf1; '-' none in the grid)",
        "",
        "| cell | " + " | ".join(f"{y} y" for y in years) + " |",
        "|---|" + "---|" * len(years),
    ]
    for c in cells:
        xs = []
        for y in years:
            cr = crossing(m, c, y, "ii")
            first = _rows(m, c, y)
            below = first and first[0]["power_bar"]["ii"] < 0.70
            xs.append(", ".join(f"{v:.3f}" for v in cr) if cr else ("below at 0" if below else "-"))
        L.append(f"| {c} | " + " | ".join(xs) + " |")
    L.append("")
    L += [
        "## All four readings at 200 years (power at the bar value, %; then the plant ratio yardstick / 0.30 per reading)",
        "",
    ]
    for c in cells:
        rs = _rows(m, c, 200)
        if not rs:
            continue
        L += [
            f"### {c}, 200 years",
            "",
            "| dose acf1 | c_bar | (i) | (ii) | (iii) | (iv) | ratio (i) | ratio (ii) | ratio (iii) | ratio (iv) |",
            "|---|---|---|---|---|---|---|---|---|---|",
        ]
        for r in rs:
            L.append(
                f"| {r['rho']:g} | {r['c_bar']:.3f} | "
                + " | ".join(_pct(r["power_bar"][k]) for k in READINGS)
                + " | "
                + " | ".join(f"{r['ratio'][k]:.3f}" for k in READINGS)
                + " |"
            )
        L.append("")
    L += [
        "## Size held at 5%: power at pooled IR 0.30 against the cell's own simulated 5% value c_05 (%), 200 years",
        "",
        "| cell | dose acf1 | c_05 | (i) | (ii) | (iii) | (iv) |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in cells:
        for r in _rows(m, c, 200):
            L.append(
                f"| {c} | {r['rho']:g} | {r['c_05']:.3f} | "
                + " | ".join(_pct(r["power_05"][k]) for k in READINGS)
                + " |"
            )
    L.append("")
    L += [
        "## False-positive checks: size at nominal one-sided 5% on the 100,000 null draws (%)",
        "",
        "T1 the gate's DK t (12 lags) >= 1.645 (goes with reading (i)); T2 the iid Sharpe t mean / SD x sqrt(T) >= 1.645 (the test reading (ii)'s sqrt(12) presumes); "
        "T3 the annual-sum t >= Student-t(years - 1) 95% (reading (iii)); T4 the HAC-Sharpe t, 12 lags, >= 1.645 (reading (iv)). MC SE about 0.07 pp at 5%.",
        "",
    ]
    for y in years:
        L += [
            f"### {y} years",
            "",
            "| dose acf1 | " + " | ".join(f"{c} T1 / T2 / T3 / T4" for c in cells) + " |",
            "|---|" + "---|" * len(cells),
        ]
        for rho in rhos:
            e = []
            for c in cells:
                rr = by.get((c, rho, y))
                e.append(
                    " / ".join(_pct(rr["size"][k]) for k in ("T1", "T2", "T3", "T4")) if rr else "-"
                )
            L.append(f"| {rho:g} | " + " | ".join(e) + " |")
        L.append("")
    return L


def report_probe(pr: Sequence[Mapping[str, Any]]) -> list[str]:
    L = [
        "## (a) guard_power's ratio probe: 500 draws (5 probe seeds; the first is the recorded one) against 50,000 draws (3 probe seeds)",
        "",
        "Main run as recorded (seed 1313, 2,000 draws, 100,000 null draws), so the critical value and the power draws are the recorded run's; only the plant moves. Power at pooled IR 0.30 against the own critical value, %.",
        "",
        "| design | cell | years | crit | recorded probe: ratio_t / ratio_s | mean-t | direct Sharpe | 500 draws, 5 seeds: ratio_t range | mean-t range | direct Sharpe range | 50,000 draws, 3 seeds: ratio_t range | mean-t range | direct Sharpe range |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    guards: dict[str, dict[tuple[int, int], float]] = {}
    for r in pr:
        st = r["settings"]
        rec = st[0]
        old = [x for x in st if x["probe_draws"] == 500]
        new = [x for x in st if x["probe_draws"] != 500]

        def rng(xs: Sequence[Mapping[str, Any]], k: str, pct: bool) -> str:
            v = [x[k] for x in xs]
            f = _pct if pct else (lambda z: f"{z:.4f}")
            return f"{f(min(v))}-{f(max(v))}"

        L.append(
            f"| #{ {'586': 586, '604': 604, '607': 607}[r['design']] } | {r['cell']} | {r['years']:.1f} | {r['null_crit']:.3f} | {rec['ratio_t']:.4f} / {rec['ratio_s']:.4f} | {_pct(rec['power_t'])} | {_pct(rec['power_s'])} | "
            f"{rng(old, 'ratio_t', False)} | {rng(old, 'power_t', True)} | {rng(old, 'power_s', True)} | {rng(new, 'ratio_t', False)} | {rng(new, 'power_t', True)} | {rng(new, 'power_s', True)} |"
        )
        g = guards.setdefault(r["design"], {})
        for x in st:
            key = (x["probe_draws"], x["probe_seed"])
            g[key] = min(g.get(key, 1.0), x["power_t"], x["power_s"])
    L += [
        "",
        "Guard figure (lowest over the design's cells and both readings) per probe setting, %:",
        "",
        "| design | 500 draws, per probe seed | 50,000 draws, per probe seed |",
        "|---|---|---|",
    ]
    for d, g in guards.items():
        o = ", ".join(_pct(v) for (pdr, _), v in sorted(g.items()) if pdr == 500)
        n = ", ".join(_pct(v) for (pdr, _), v in sorted(g.items()) if pdr != 500)
        L.append(f"| #{d} | {o} | {n} |")
    L.append("")
    return L


def report() -> str:  # pragma: no cover - reads results
    L = [
        "# r1-persistence-map-1: results (generated by `research/lib/r1persist1.py report`)",
        "",
        "Synthetic only; card `research/cards/r1-persistence-map-1.md`. Record: `research/r1-persistence-map-1.md`.",
        "",
    ]
    L += report_algebra()
    pf = RESULTS / "r1-persistence-map-1-probe.json"
    if pf.exists():
        L += report_probe(json.loads(pf.read_text()))
    m = [
        r
        for f in sorted(RESULTS.glob("r1-persistence-map-1-map-*.json"))
        for r in json.loads(f.read_text())
    ]
    if m:
        L += report_map(m)
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    what = argv[0] if argv else "map"
    workers = int(argv[1]) if len(argv) > 1 else 4
    if what == "map":
        ys = [int(y) for y in argv[2].split(",")] if len(argv) > 2 else list(YEARS)
        res = run_map(workers, ys)
        tag = "-".join(str(y) for y in ys)
        (RESULTS / f"r1-persistence-map-1-map-{tag}.json").write_text(
            json.dumps(res, indent=1) + "\n"
        )
    elif what == "point":
        print(
            json.dumps(
                point(int(argv[1]), int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5])),
                indent=1,
            )
        )
    elif what == "probe":
        res = run_probe(workers)
        (RESULTS / "r1-persistence-map-1-probe.json").write_text(json.dumps(res, indent=1) + "\n")
    elif what == "factors":
        (RESULTS / "r1-persistence-map-1-factors.json").write_text(
            json.dumps(design_factors(), indent=1) + "\n"
        )
    elif what == "report":
        (RESULTS / "r1-persistence-map-1.md").write_text(report())
    else:
        raise SystemExit(f"unknown command {what!r}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
