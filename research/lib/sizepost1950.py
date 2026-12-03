"""Lane size-post1950-1 (card research/cards/size-post1950-1.md, pushed before any number).

Size and power of the post-1950 JST world gate rules (NW t; ordinary earlier-dose calendars
k = 3..42; IAAFT surrogates; both; the status-quo acf rule) for synthetic persistent annual doses
on the real outcome designs of W62 (wide-36), W65 (wide-38) and W71 (wide-43), plus two auxiliary
designs with W71's shape and other outcomes (equity minus bond, bond minus bill), and the rate of
the half-sample pattern "one half t >= 2, the other negative" (wide-43's follow-up). Doses are
synthetic AR(1) paths, with or without a step from 1984; no real dose is used, not even resampled.

    uv run python -I research/lib/sizepost1950.py check   # rebuild the designs, counts only
    uv run python -I research/lib/sizepost1950.py sim     # all cells -> results/size-post1950-1.md

Reuses `annualsize1` (rank, rule_rates, acf1_rows, iaaft_batch, se, Rows) and the gates' own
builders. Writes statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import annualsize1 as a1  # noqa: E402
import gatenull4  # noqa: E402

RESULTS = HERE.parent / "results"
SHIFTS = tuple(range(3, 43))
MAXK = SHIFTS[-1]
HORIZON = 2
STEP_YEAR = 1984
ACF_LINE = 0.8
PHIS = (0.30, 0.50, 0.70, 0.80, 0.90, 0.95)
STEPS = (0.0, 1.5)
SIZES = (1.0, 2.0)
N_NULL = 2000
N_POWER = 1000
SEED = 5150
LINE = 7.3
Rows = a1.Rows


@dataclass
class Design:
    name: str
    num: int  # seed field
    sign: int  # predicted sign (+1 for every design here; X designs report both signs)
    gate: tuple[int, int]
    est: float  # power benchmark, log points a year per dose SD (0 = no power cells)
    lags: int
    iaaft: tuple[int, int]  # dose years the IAAFT surrogates are drawn over
    true: Rows
    cal: list[Rows]
    halves: list[Rows]
    half_years: tuple[tuple[int, int], tuple[int, int]]
    gate_note: str = ""
    extra: dict[str, float] = field(default_factory=dict)


def gate_rows(years: Sequence[int], out: Mapping[int, float], ctrl: Sequence[Mapping[int, float]],
              k: int = 0, h: int = HORIZON) -> Rows:  # fmt: skip
    """The rows `wide36.fit(years, dose, out, ctrl, h, shift=k)` uses when the dose exists on
    every year: out(t+h), controls of t, dose of t - k. Rows.t holds the dose years (t - k),
    Rows.period the row years t (NW distance), Rows.k = k so t + k is the row year."""
    ts, ps, ys, zs = [], [], [], []
    for t in years:
        y = out.get(t + h)
        cs = [c.get(t) for c in ctrl]
        if y is None or any(c is None for c in cs):
            continue
        ts.append(t - k)
        ps.append(t)
        ys.append(y)
        zs.append([*(float(c) for c in cs if c is not None), 1.0])
    return Rows(k, np.array(ts, dtype=int), np.array(ps, dtype=int), np.array(ys, dtype=float),
                np.array(zs, dtype=float).reshape(len(ts), len(ctrl) + 1))  # fmt: skip


def subset(r: Rows, lo: int, hi: int) -> Rows:
    m = (r.period >= lo) & (r.period <= hi)
    return Rows(r.k, r.t[m], r.period[m], r.y[m], r.z[m])


def build_design(name: str, num: int, gate: tuple[int, int], est: float, lags: int,
                 iaaft: tuple[int, int], halves: tuple[tuple[int, int], tuple[int, int]],
                 out: Mapping[int, float],
                 ctrl: Sequence[Mapping[int, float]]) -> Design:  # fmt: skip
    years = list(range(gate[0], gate[1] + 1))
    tr = gate_rows(years, out, ctrl)
    return Design(name, num, 1, gate, est, lags, iaaft, tr,
                  [gate_rows(years, out, ctrl, k) for k in SHIFTS],
                  [subset(tr, *h) for h in halves], halves)  # fmt: skip


def t_stats(r: Rows, x: np.ndarray, x0: int, lags: int, y: np.ndarray | None = None) -> np.ndarray:
    """NW t (lags) of every column of the dose matrix x (rows = dose years from x0) on r's
    rows; y (rows, columns) replaces r.y when given. NaN if too few rows."""
    if len(r.t) < r.z.shape[1] + 4:
        return np.full(x.shape[1], np.nan)
    _, t = gatenull4.nw_t_cols(r.y if y is None else y, r.z, x[r.t - x0], r.period, lags)
    return t


def ar1_step(rng: np.random.Generator, years: np.ndarray, s: int, phi: float,
             step: float) -> np.ndarray:  # fmt: skip
    """(len(years), s) unit-SD stationary AR(1) paths plus `step` on years >= STEP_YEAR."""
    x = gatenull4.ar1_paths(rng, len(years), s, phi)
    out: np.ndarray = x + step * (years >= STEP_YEAR)[:, None]
    return out


def half_pattern(th: np.ndarray, sign: int) -> tuple[np.ndarray, np.ndarray]:
    """th (2, S): the two half-sample t. H+ = one half t >= 2 on the predicted side and the
    other half's t < 0 (on that side); H2 = one half abs t >= 2 and the halves of opposite
    sign. NaN gives False."""
    a, b = sign * th[0], sign * th[1]
    with np.errstate(invalid="ignore"):
        hp = ((a >= 2) & (b < 0)) | ((b >= 2) & (a < 0))
        h2 = (np.maximum(np.abs(a), np.abs(b)) >= 2) & (a * b < 0)
    return hp, h2


def draw_stats(d: Design, x: np.ndarray, x0: int, rng: np.random.Generator,
               beta: float = 0.0) -> dict[str, np.ndarray]:  # fmt: skip
    """Per draw (columns of x, rows = dose years x0..gate end): true t, earlier-dose t (S, 40),
    IAAFT t (S, 40), half-sample t (2, S), gate-span acf1 and realised step."""
    s = x.shape[1]
    span = np.arange(d.gate[0], d.gate[1] + 1)
    xs = x[span - x0]
    zst = (x - xs.mean(axis=0)) / xs.std(axis=0, ddof=1)

    def yy(r: Rows) -> np.ndarray | None:
        if beta == 0.0:
            return None
        out: np.ndarray = r.y[:, None] + beta * zst[r.t + r.k - x0]
        return out

    t0 = t_stats(d.true, x, x0, d.lags, yy(d.true))
    tf = np.column_stack([t_stats(r, x, x0, d.lags, yy(r)) for r in d.cal])
    isp = np.arange(d.iaaft[0], d.iaaft[1] + 1)
    sur = a1.iaaft_batch(rng, x[isp - x0])  # surrogate j of draw i at column i * 40 + j
    y0 = yy(d.true)
    ysur = None if y0 is None else np.repeat(y0, a1.N_SURR, axis=1)
    ti = t_stats(d.true, sur, d.iaaft[0], d.lags, ysur).reshape(s, a1.N_SURR)
    th = np.vstack([t_stats(r, x, x0, d.lags, yy(r)) for r in d.halves])
    gr = d.true.t
    xg = x[gr - x0]
    post = gr >= STEP_YEAR
    dstep = (xg[post].mean(axis=0) - xg[~post].mean(axis=0)) / xg.std(axis=0, ddof=1)
    return {"t0": t0, "tf": tf, "ti": ti, "th": th, "acf": a1.acf1_rows(xs), "step_sd": dstep}


@dataclass
class Cell:
    design: str
    phi: float
    step: float = 0.0
    size: float = 0.0  # planted effect in multiples of the design's benchmark (0 = null)
    sims: int = N_NULL


def run_cell(d: Design, cell: Cell, batch: int = 100) -> dict[str, float]:
    x0 = d.gate[0] - MAXK
    years = np.arange(x0, d.gate[1] + 1)
    rng = np.random.default_rng([SEED, d.num, round(cell.phi * 100), round(cell.step * 10),
                                 round(cell.size * 10)])  # fmt: skip
    beta = cell.size * d.est * d.sign
    acc: dict[str, list[np.ndarray]] = {}

    def add(k: str, v: np.ndarray) -> None:
        acc.setdefault(k, []).append(v)

    done = 0
    while done < cell.sims:
        s = min(batch, cell.sims - done)
        x = ar1_step(rng, years, s, cell.phi, cell.step)
        st = draw_stats(d, x, x0, rng, beta)
        for sg in (-1, 1):
            for k, v in a1.rule_rates(st, sg).items():
                add(f"{k}_{sg:+d}", v)
            hp, h2 = half_pattern(st["th"], sg)
            mid = (sg * st["t0"] >= 1) & (sg * st["t0"] < 2)
            add(f"Hp_{sg:+d}", hp)
            add(f"_mid_{sg:+d}", mid)
            if sg == 1:
                add("H2", h2)
        add("T2", np.abs(st["t0"]) >= 2)
        add("hiacf", st["acf"] >= ACF_LINE)
        add("acf", st["acf"])
        add("step_sd", st["step_sd"])
        add("sd_f", np.nanstd(st["tf"], axis=1, ddof=1))
        add("sd_i", np.nanstd(st["ti"], axis=1, ddof=1))
        add("med_f", np.nanmedian(st["tf"], axis=1))
        add("med_i", np.nanmedian(st["ti"], axis=1))
        add("_t0", st["t0"])
        done += s
    cat = {k: np.concatenate(v) for k, v in acc.items()}
    out: dict[str, float] = {"n": float(cell.sims)}
    for sg in (-1, 1):
        mid = cat.pop(f"_mid_{sg:+d}")
        out[f"n_mid_{sg:+d}"] = float(mid.sum())
        hp = cat[f"Hp_{sg:+d}"]
        out[f"Hp_mid_{sg:+d}"] = float(100 * hp[mid].mean()) if mid.any() else math.nan
    t0 = cat.pop("_t0")
    out["sd_t0"] = float(np.nanstd(t0, ddof=1))
    for k, a in cat.items():
        out[k] = float(100 * a.mean()) if a.dtype == bool else float(np.mean(a))
    return out


# --- real data (needs the cache) ---


def outcome_lines(d: Design) -> str:
    """Outcome-only statistics on the gate rows (no dose): lag-1 acf of the outcome series and
    its era shift at STEP_YEAR (rows with dose year >= 1984 minus before, in outcome SDs)."""
    y = d.true.y
    a = float(np.corrcoef(y[1:], y[:-1])[0, 1])
    post = d.true.t >= STEP_YEAR
    sh = (y[post].mean() - y[~post].mean()) / y.std(ddof=1)
    d.extra.update({"y_acf1": a, "y_shift": float(sh)})
    nk = [len(r.t) for r in d.cal]
    hn = [len(r.t) for r in d.halves]
    return (f"- {d.name}: {len(d.true.t)} gate rows (dose years {d.true.t[0]}-{d.true.t[-1]}); "
            f"earlier-dose calendar rows {min(nk)}-{max(nk)}; halves {d.half_years[0][0]}-"
            f"{d.half_years[0][1]} / {d.half_years[1][0]}-{d.half_years[1][1]} ({hn[0]} / "
            f"{hn[1]} rows); NW {d.lags}; IAAFT span {d.iaaft[0]}-{d.iaaft[1]}; outcome lag-1 acf "
            f"on gate rows {a:+.2f}; outcome era shift at {STEP_YEAR} {sh:+.2f} SD "
            f"(an upward dose step favours b {'>' if sh > 0 else '<'} 0); power benchmark "
            f"{'none' if d.est == 0 else f'{d.est:+.4f} log points a year per dose SD'}."
            f"{d.gate_note}")  # fmt: skip


def era_dummy_t(d: Design, year: int = STEP_YEAR) -> float:
    """Post hoc (after the run, outcome-only, no dose): NW t of the dummy 1[dose year >= year]
    in the gate's own regression (outcome on dummy plus the gate's controls), the sign a
    1984 dose step is pulled towards once the controls are partialled out."""
    x0 = d.gate[0]
    x = (np.arange(x0, d.gate[1] + 1) >= year).astype(float)[:, None]
    return float(t_stats(d.true, x, x0, d.lags)[0])


EXPECTED_ROWS = {"O62": 69, "O65": 66, "O71": 66, "X71eb": 66, "X71bb": 66}


def designs() -> list[Design]:  # pragma: no cover - needs the cache
    import jstgates1 as jg
    import wide36 as w36
    import wide38 as w38
    import wide41 as w41

    def drops(jst: Mapping[str, Mapping[str, Mapping[int, float]]],
              num: str) -> dict[str, frozenset[int]]:  # fmt: skip
        return {iso: frozenset(y for y in jst[num][iso]
                               if jg.dropped(iso, y, jg.hyper_years(jst["cpi"].get(iso, {}))))
                for iso in jst[num]}  # fmt: skip

    # O62 exactly as wide-36 built it (its own loader).
    j36 = w36.load()
    world62 = w36.world_mean(j36["eq_tr"], j36["bill_rate"], drops(j36, "eq_tr"))
    gs36 = {c: w36.growth(j36["rgdpmad"][c]) for c in w36.COUNTRIES}
    gbar36 = {y: float(np.mean([gs36[c][y] for c in w36.COUNTRIES])) for y in gs36["USA"]}
    dp36 = w36.mean_by_year({k: v for k, v in j36["eq_dp"].items()})
    o62 = build_design("O62", 62, (1950, 2018), 0.117 * 0.19, 2, (1908, 2018),
                       ((1950, 1983), (1984, 2018)), world62,
                       w36.gate_controls(world62, gbar36, dp36))  # fmt: skip
    o62.gate_note = " Benchmark borrowed from W65 (W62's own slope is wrong-signed)."

    # O65 as wide-38 (its loader); O71 and the X designs on the same NaN-free load.
    jst = w38.load()
    eqbond = w36.world_mean(jst["eq_tr"], jst["bond_tr"], drops(jst, "eq_tr"))
    eqbill = w36.world_mean(jst["eq_tr"], jst["bill_rate"], drops(jst, "eq_tr"))
    bondbill = w36.world_mean(jst["bond_tr"], jst["bill_rate"], drops(jst, "bond_tr"))
    gs = {c: w36.growth(jst["rgdpmad"][c]) for c in w38.COUNTRIES}
    gbar = {y: float(np.mean([gs[c][y] for c in w38.COUNTRIES]))
            for y in gs["USA"] if all(y in gs[c] for c in w38.COUNTRIES)}  # fmt: skip
    dp = w36.mean_by_year(jst["eq_dp"])
    credit = {c: w38.bridge(w38.log_ratio(jst["tloans"][c], jst["gdp"][c])) for c in w38.COUNTRIES}
    _, _, cbar = w38.build_dose(credit)
    o65 = build_design("O65", 65, (1952, 2017), 0.117 * 0.19, 2, (1910, 2017),
                       ((1952, 1984), (1985, 2017)), eqbond,
                       w38.controls(eqbond, gbar, cbar, dp))  # fmt: skip
    halves71 = ((1951, 1983), (1984, 2016))
    o71 = build_design("O71", 71, (1951, 2016), 0.106 * 0.266, 3, (1951, 2016), halves71,
                       w41.window_mean(eqbill), w41.controls(eqbill, gbar))  # fmt: skip
    xeb = build_design("X71eb", 72, (1951, 2016), 0.0, 3, (1951, 2016), halves71,
                       w41.window_mean(eqbond), w41.controls(eqbond, gbar))  # fmt: skip
    xbb = build_design("X71bb", 73, (1951, 2016), 0.0, 3, (1951, 2016), halves71,
                       w41.window_mean(bondbill), w41.controls(bondbill, gbar))  # fmt: skip
    ds = [o62, o65, o71, xeb, xbb]
    for d in ds:
        n = len(d.true.t)
        if n != EXPECTED_ROWS[d.name] or any(len(r.t) != n for r in d.cal):
            raise SystemExit(f"{d.name}: {n} rows (expected {EXPECTED_ROWS[d.name]}): stop")
    return ds


def cells(ds: Sequence[Design]) -> list[Cell]:
    out = [Cell(d.name, phi, step) for d in ds for phi in PHIS for step in STEPS]
    out += [Cell(d.name, phi, step, size, N_POWER) for d in ds if d.est > 0
            for phi in PHIS for step in STEPS for size in SIZES]  # fmt: skip
    return out


def label(c: Cell) -> str:
    return f"{c.design} | AR {c.phi:.2f} | {c.step:+.1f}"


def report(rows: list[tuple[Cell, dict[str, float]]], check: list[str]) -> str:
    def r(o: Mapping[str, float], k: str) -> str:
        return f"{o[k]:.1f} ({a1.se(o[k], o['n']):.1f})"

    nul = [(c, o) for c, o in rows if c.size == 0]
    pw = [(c, o) for c, o in rows if c.size > 0]
    head = ("| Outcome | Dose | Step | acf1 | Step/SD | acf>=0.8 | abs t>=2 | T | E | I | B "
            "| SQ | E rank only | I rank only | earlier SD / med | IAAFT SD / med "
            "| true t SD |")  # fmt: skip
    sep = "|---|---|---:|" + "---:|" * 14
    lines = [
        "# size-post1950-1: size and power of the post-1950 JST world gate rules",
        "",
        "Card `research/cards/size-post1950-1.md`; code `research/lib/sizepost1950.py`. JST R6 "
        "(CC BY-NC-SA 4.0): statistics only. Synthetic AR(1) doses against the real outcome "
        "designs; no real dose is used.",
        "",
        "## Designs (rebuilt; rows must be 69 / 66 / 66 / 66 / 66)",
        "",
        *check,
        "",
        "Rules (rates in %, MC SE in brackets): T = one-sided NW t >= 2 on the sign named; "
        "E = T and rank <= 2 of 41 among earlier-dose calendars (dose of t - k, k = 3..42); "
        "I = T and IAAFT rank <= 2 of 41; B = T and both; SQ = E if gate-span acf1 < 0.8 else B. "
        f"Nominal rank level 4.9%, mis-size line {LINE}%. Step: +1.5 AR SDs on dose years >= "
        f"{STEP_YEAR}.",
        "",
    ]
    for sg, name in ((-1, "b < 0"), (1, "b > 0")):
        lines += [f"## Size, sign {name} ({N_NULL:,} nulls per cell)", "", head, sep]
        for c, o in nul:
            lines.append(
                f"| {label(c)} | {o['acf']:.2f} | {o['step_sd']:+.2f} | {o['hiacf']:.0f}% | "
                f"{o['T2']:.1f} | " + " | ".join(r(o, f"{k}_{sg:+d}") for k in
                                                ("T", "F", "I", "B", "SQ", "Fr", "Ir"))
                + f" | {o['sd_f']:.2f} / {o['med_f']:+.2f} | {o['sd_i']:.2f} / {o['med_i']:+.2f}"
                f" | {o['sd_t0']:.2f} |"
            )  # fmt: skip
        lines.append("")
    lines += [
        "## Half-sample pattern under the nulls (descriptive; wide-43's follow-up)",
        "",
        "H+ = one half t >= 2 on the sign named and the other half t < 0; H2 = one half abs t "
        ">= 2 and the halves of opposite sign (sign-free). 'mid' = among draws whose full-sample "
        "t is in [1, 2) on that sign (n in brackets).",
        "",
        "| Outcome | Dose | Step | H2 | H+ b < 0 | H+ b > 0 | H+ b < 0, mid (n) | "
        "H+ b > 0, mid (n) |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for c, o in nul:
        lines.append(
            f"| {label(c)} | {r(o, 'H2')} | {r(o, 'Hp_-1')} | {r(o, 'Hp_+1')} | "
            f"{o['Hp_mid_-1']:.1f} ({o['n_mid_-1']:.0f}) | {o['Hp_mid_+1']:.1f} "
            f"({o['n_mid_+1']:.0f}) |"
        )
    lines += [
        "",
        f"## Power, the predicted sign b > 0 ({N_POWER:,} planted-signal controls per cell)",
        "",
        "| Outcome | Dose | Step | Planted | T | E | I | B | SQ | E rank only | I rank only | "
        "true t SD | H+ | H2 |",
        "|---|---|---:|---:|" + "---:|" * 10,
    ]
    for c, o in pw:
        lines.append(
            f"| {label(c)} | {c.size:.0f}x | "
            + " | ".join(r(o, f"{k}_+1") for k in ("T", "F", "I", "B", "SQ", "Fr", "Ir"))
            + f" | {o['sd_t0']:.2f} | {o['Hp_+1']:.1f} | {o['H2']:.1f} |"
        )
    return "\n".join(lines) + "\n"


def _clean(row: Mapping[str, object]) -> dict[str, object]:
    return {k: None if isinstance(v, float) and math.isnan(v) else v for k, v in row.items()}


_DS: dict[str, Design] = {}


def _work(c: Cell) -> tuple[Cell, dict[str, float], float]:  # pragma: no cover - needs the cache
    t0 = time.time()
    return c, run_cell(_DS[c.design], c), time.time() - t0


def main(arg: str, workers: int = 4) -> None:  # pragma: no cover - needs the cache
    import multiprocessing as mp

    ds = designs()
    check = [outcome_lines(d) for d in ds]
    print("\n".join(check))
    if arg == "check":
        return
    if arg == "posthoc":
        lines = [
            "# size-post1950-1, post hoc (after the run): era-dummy t of each outcome design",
            "",
            "NW t of 1[dose year >= 1984] in each gate's own regression (outcome on the dummy and "
            "the gate's controls, the gate's lags); outcome-only, no dose. Added after the run to "
            "explain which sign the 1984 dose step favours; it changes no number of the run.",
            "",
            "| Outcome | raw era shift (SD) | era-dummy t |",
            "|---|---:|---:|",
            *(f"| {d.name} | {d.extra['y_shift']:+.2f} | {era_dummy_t(d):+.2f} |" for d in ds),
        ]
        text = "\n".join(lines) + "\n"
        (RESULTS / "size-post1950-1-posthoc.md").write_text(text)
        print(text)
        return
    _DS.update({d.name: d for d in ds})
    todo = cells(ds)
    RESULTS.mkdir(exist_ok=True)
    got: dict[int, tuple[Cell, dict[str, float]]] = {}
    with mp.get_context("fork").Pool(workers) as pool:
        for c, o, dt in pool.imap_unordered(_work, todo):
            got[todo.index(c)] = (c, o)
            print(f"{label(c)} size {c.size}: SQ {o['SQ_-1']:.1f}/{o['SQ_+1']:.1f} "
                  f"({dt:.0f}s, {len(got)}/{len(todo)})", flush=True)  # fmt: skip
    rows = [got[i] for i in range(len(todo))]
    (RESULTS / "size-post1950-1.json").write_text(json.dumps(
        {"designs": {d.name: {"rows": len(d.true.t), **d.extra} for d in ds},
         "cells": [_clean({**c.__dict__, **o}) for c, o in rows]}, indent=1))  # fmt: skip
    text = report(rows, check)
    (RESULTS / "size-post1950-1.md").write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else "check")
