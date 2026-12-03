"""Lane era-fix-1 (card research/cards/era-fix-1.md, pushed before any number).

Two era remedies for pre-1939 JST world gates, applied identically to every fit (true fit,
40 outcome-forward calendars, 40 IAAFT surrogate fits), simulated on annual-size-1's own AR(1)
cells with annual-size-1's own seeds (so the unremedied variant reproduces its AR rows):

- DUM: a dummy D(t) = 1[dose year t >= 1914] next to the controls and the constant;
- DEM: dose and outcome demeaned within the two era groups on each fit's own rows.

Everything design- and draw-related is imported from `annualsize1` (not copied).

    uv run python -I research/lib/erafix1.py check   # rebuild the designs, counts only
    uv run python -I research/lib/erafix1.py sim     # all cells -> results/era-fix-1.md

Writes statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import annualsize1 as a  # noqa: E402
import gatenull4  # noqa: E402

RESULTS = HERE.parent / "results"
MODES = ("none", "dum", "dem")
RULES = ("T", "F", "I", "B", "SQ")
COST_LINE = 5.0  # material power cost (points), #207's line
LINE = a.LINE  # 7.3% mis-size line


def era(r: a.Rows) -> np.ndarray:
    """True for rows whose dose year is in the interwar era (t >= 1914)."""
    out: np.ndarray = r.t >= a.STEP_YEAR
    return out


def demean_within(v: np.ndarray, g: np.ndarray) -> np.ndarray:
    """v (n,) or (n, S) demeaned within the groups g and ~g (rows)."""
    out = np.array(v, dtype=float, copy=True)
    for m in (g, ~g):
        if m.any():
            out[m] -= out[m].mean(axis=0)
    return out


def t_mode(r: a.Rows, x: np.ndarray, g0: int, mode: str, y: np.ndarray | None = None) -> np.ndarray:
    """NW t of every column of x (rows = dose years from g0) on r's rows under a remedy."""
    if mode == "none":
        return a.t_stats(r, x, g0, y)
    g = era(r)
    if mode == "dum":
        rz = a.Rows(r.k, r.t, r.period, r.y, np.column_stack([r.z, g.astype(float)]))
        return a.t_stats(rz, x, g0, y)
    if mode != "dem":
        raise ValueError(mode)
    if len(r.t) < r.z.shape[1] + 4:
        return np.full(x.shape[1], np.nan)
    xr = demean_within(x[r.t - g0], g)
    yr = demean_within(r.y if y is None else y, g)
    _, t = gatenull4.nw_t_cols(yr, r.z, xr, r.period, a.LAGS)
    return t


def draw_stats_modes(d: a.Design, x: np.ndarray, g0: int, rng: np.random.Generator,
                     beta: float = 0.0) -> dict[str, dict[str, np.ndarray]]:  # fmt: skip
    """As `annualsize1.draw_stats` (same random calls in the same order: one IAAFT batch of the
    raw gate-span doses), with true / forward / IAAFT t under every mode in MODES."""
    s = x.shape[1]
    span = np.arange(d.gate[0], d.gate[1] + 1)
    xs = x[span - g0]
    mu, sd = xs.mean(axis=0), xs.std(axis=0, ddof=1)
    zst = (x - mu) / sd

    def yy(r: a.Rows) -> np.ndarray | None:
        if beta == 0.0:
            return None
        out: np.ndarray = r.y[:, None] + beta * zst[r.t + r.k - g0]
        return out

    sur = a.iaaft_batch(rng, xs)  # the only random call, as in annualsize1.draw_stats
    y0 = yy(d.true)
    ysur = None if y0 is None else np.repeat(y0, a.N_SURR, axis=1)
    out: dict[str, dict[str, np.ndarray]] = {}
    for m in MODES:
        out[m] = {
            "t0": t_mode(d.true, x, g0, m, y0),
            "tf": np.column_stack([t_mode(r, x, g0, m, yy(r)) for r in d.fwd]),
            "ti": t_mode(d.true, sur, d.gate[0], m, ysur).reshape(s, a.N_SURR),
            "acf": a.acf1_rows(xs),  # raw dose acf1 for the status-quo rule in every mode
        }
    return out


def run_cell(d: a.Design, cell: a.Cell, batch: int = 100) -> dict[str, float]:
    """One AR cell under NONE / DUM / DEM on the same draws (annual-size-1's seed and order).
    Keys: '<mode>:<rule>_<sign>' rates (%), '<mode>:T2', family SD/median, and for power cells
    'cost:<mode>:<rule>' with paired SE 'cost_se:<mode>:<rule>' (NONE minus mode, points)."""
    if cell.dose != "ar":
        raise ValueError("era-fix-1 uses synthetic AR doses only")
    g0 = d.gate[0]
    years = np.arange(g0, a.LAST_DOSE + 1)
    rng = np.random.default_rng([a.SEED, int(d.name[1:]), 0, round(cell.phi * 100),
                                 round(cell.step * 10), round(cell.size * 10)])  # fmt: skip
    beta = cell.size * d.est
    acc: dict[str, list[np.ndarray]] = {}
    done = 0
    while done < cell.sims:
        s = min(batch, cell.sims - done)
        x = a.ar1_step(rng, years, s, cell.phi, cell.step)
        st = draw_stats_modes(d, x, g0, rng, beta)
        for m in MODES:
            for sg in (-1, 1):
                for k, v in a.rule_rates(st[m], sg).items():
                    acc.setdefault(f"{m}:{k}_{sg:+d}", []).append(v)
            acc.setdefault(f"{m}:T2", []).append(np.abs(st[m]["t0"]) >= 2)
            acc.setdefault(f"{m}:sd_f", []).append(np.nanstd(st[m]["tf"], axis=1, ddof=1))
            acc.setdefault(f"{m}:med_f", []).append(np.nanmedian(st[m]["tf"], axis=1))
            acc.setdefault(f"{m}:sd_i", []).append(np.nanstd(st[m]["ti"], axis=1, ddof=1))
            acc.setdefault(f"{m}:med_i", []).append(np.nanmedian(st[m]["ti"], axis=1))
        acc.setdefault("hiacf", []).append(st["none"]["acf"] >= a.ACF_LINE)
        done += s
    out: dict[str, float] = {"n": float(cell.sims)}
    cat = {k: np.concatenate(v) for k, v in acc.items()}
    for k, v in cat.items():
        out[k] = float(100 * v.mean()) if v.dtype == bool else float(np.mean(v))
    if cell.size > 0:
        sg = a.DESIGN_SIGN[d.name]
        for m in MODES[1:]:
            for r in RULES:
                diff = cat[f"none:{r}_{sg:+d}"].astype(float) - cat[f"{m}:{r}_{sg:+d}"]
                out[f"cost:{m}:{r}"] = float(100 * diff.mean())
                out[f"cost_se:{m}:{r}"] = float(100 * diff.std(ddof=1) / math.sqrt(len(diff)))
    return out


def ar_cells() -> list[a.Cell]:
    return [c for c in a.cells() if c.dose == "ar"]


def reproduce(rows: Sequence[tuple[a.Cell, Mapping[str, float]]],
              old: Sequence[Mapping[str, object]]) -> list[str]:  # fmt: skip
    """Mismatches between NONE and annual-size-1's AR rows (empty list = exact reproduction)."""

    def key(o: Mapping[str, object]) -> tuple[object, ...]:
        return (o["design"], round(float(o["phi"]), 2), float(o["step"]), float(o["size"]))  # type: ignore[arg-type]

    ref = {key(o): o for o in old if o["dose"] == "ar"}
    bad = []
    for c, o in rows:
        r = ref.get((c.design, round(c.phi, 2), c.step, c.size))
        if r is None:
            bad.append(f"{a.label(c)} size {c.size}: no annual-size-1 row")
            continue
        for k in [f"{rule}_{sg:+d}" for rule in RULES for sg in (-1, 1)] + ["T2"]:
            if k in r and r[k] != o[f"none:{k}"]:
                bad.append(f"{a.label(c)} size {c.size} {k}: {r[k]} vs {o[f'none:{k}']}")
    return bad


def _plain(c: a.Cell) -> str:
    """Cell name without table pipes (for text inside a markdown cell)."""
    return f"{c.design} AR {c.phi:.2f} step {c.step:+.1f}"


def assess(
    rows: Sequence[tuple[a.Cell, Mapping[str, float]]], rule: str, mode: str
) -> dict[str, object]:
    """The card's reading rule for one rule (B or SQ) and one remedy (dum or dem)."""
    nul = [(c, o) for c, o in rows if c.size == 0]
    pw = [(c, o) for c, o in rows if c.size > 0]
    target = [o[f"{mode}:{rule}_+1"] for c, o in nul if c.design == "O69" and c.step > 0]
    lifted, border = [], []
    for c, o in nul:
        for sg in (-1, 1):
            if c.design == "O69" and c.step > 0 and sg > 0:
                continue
            before, after = o[f"none:{rule}_{sg:+d}"], o[f"{mode}:{rule}_{sg:+d}"]
            if before <= LINE < after:
                tag = f"{_plain(c)} b{'>' if sg > 0 else '<'}0: {before:.1f} -> {after:.1f}"
                (border if after - a.se(after, o["n"]) <= LINE else lifted).append(tag)
    pset = [(c, o) for c, o in pw if c.step == 0 or c.design == "O68"]
    costs = [(o[f"cost:{mode}:{rule}"], f"{_plain(c)} {c.size:.0f}x") for c, o in pset]
    worst = max(costs)
    fixes = max(target) <= LINE and not lifted
    cheap = worst[0] <= COST_LINE
    if fixes and cheap:
        reading = "proposed for every pre-1939 JST world gate"
    elif fixes:
        reading = "proposed only for gates with the 1914 FLAG (easy side)"
    else:
        reading = "not proposed (flagged gates stay kill-only)"
    return {
        "rule": rule, "mode": mode, "target_max": max(target), "target_min": min(target),
        "lifted": lifted, "borderline": border, "worst_cost": worst[0], "worst_cell": worst[1],
        "n_material": sum(1 for v, _ in costs if v > COST_LINE), "n_set": len(costs),
        "fixes": fixes, "cheap": cheap, "reading": reading,
    }  # fmt: skip


def pick(assessed: Sequence[Mapping[str, object]]) -> str:
    """Card rule 3: best level first; same level -> smaller worst cost; within 2 points -> DUM."""
    lvl = {"proposed for every pre-1939 JST world gate": 2,
           "proposed only for gates with the 1914 FLAG (easy side)": 1}  # fmt: skip
    best = max(lvl.get(str(x["reading"]), 0) for x in assessed)
    if best == 0:
        return "neither remedy"
    top = [x for x in assessed if lvl.get(str(x["reading"]), 0) == best]
    if len(top) == 1:
        return str(top[0]["mode"]).upper()
    wc = {str(x["mode"]): float(x["worst_cost"]) for x in top}  # type: ignore[arg-type]
    if abs(wc["dum"] - wc["dem"]) <= 2:
        return "DUM"
    return min(wc, key=lambda m: wc[m]).upper()


def _tri(o: Mapping[str, float], k: str) -> str:
    return " / ".join(f"{o[f'{m}:{k}']:.1f}" for m in MODES)


def report(rows: Sequence[tuple[a.Cell, Mapping[str, float]]], check: Sequence[str],
           repro: Sequence[str]) -> str:  # fmt: skip
    nul = [(c, o) for c, o in rows if c.size == 0]
    pw = [(c, o) for c, o in rows if c.size > 0]
    lines = [
        "# era-fix-1: 1914 era remedies for the pre-1939 JST world gate rules",
        "",
        "Card `research/cards/era-fix-1.md`; code `research/lib/erafix1.py` (imports "
        "`annualsize1`). JST R6 (CC BY-NC-SA 4.0): statistics only. Synthetic AR(1) doses only "
        "against the real outcomes (no real dose, no cell R). Every cell shows NONE / DUM / DEM "
        "on the same draws: NONE = no remedy (annual-size-1), DUM = 1914 dummy in every fit, "
        "DEM = dose and outcome demeaned within era in every fit.",
        "",
        "## Designs and reproduction check",
        "",
        *check,
        "",
        "- NONE vs annual-size-1's AR rows (`results/annual-size-1.json`): "
        + (
            "**exact reproduction** (every T, F, I, B, SQ rate, both signs, and abs t >= 2)."
            if not repro
            else f"**{len(repro)} mismatches** (first: {repro[0]})."
        ),  # fmt: skip
        "",
        f"Rates in %. MC SE of a null rate with {a.N_NULL:,} draws: 0.5 at 5%, 0.6 at 7.3%, 0.7 "
        f"at 10%; of power with {a.N_POWER:,} draws up to 1.6. Size line {LINE}%; material power "
        f"cost > {COST_LINE:.0f} points (paired SE in brackets).",
        "",
    ]
    for sg, name in ((1, "b > 0 (O69's gate sign; the step's favoured sign on O69)"),
                     (-1, "b < 0 (O68's gate sign; the step's favoured sign on O68)")):  # fmt: skip
        lines += [
            f"## Size, predicted {name}: NONE / DUM / DEM ({a.N_NULL:,} nulls per cell)",
            "",
            "| Outcome | Dose | Step | acf>=0.8 | abs t>=2 | T | F | I | B | SQ |",
            "|---|---|---:|---:|---|---|---|---|---|---|",
        ]
        for c, o in nul:
            lines.append(
                f"| {a.label(c)} | {o['hiacf']:.0f}% | {_tri(o, 'T2')} | "
                + " | ".join(_tri(o, f"{r}_{sg:+d}") for r in RULES)
                + " |"
            )
        lines.append("")
    lines += [
        "## Null families (mean SD / mean median of the 40 placebo t per draw), NONE / DUM / DEM",
        "",
        "| Outcome | Dose | Step | forward SD | forward median | IAAFT SD | IAAFT median |",
        "|---|---|---:|---|---|---|---|",
    ]
    for c, o in nul:
        lines.append(
            f"| {a.label(c)} | "
            + " | ".join(
                " / ".join(
                    f"{o[f'{m}:{k}']:+.2f}" if "med" in k else f"{o[f'{m}:{k}']:.2f}" for m in MODES
                )
                for k in ("sd_f", "med_f", "sd_i", "med_i")
            )  # fmt: skip
            + " |"
        )
    lines += [
        "",
        f"## Power, the gate's predicted sign ({a.N_POWER:,} planted-signal controls per cell)",
        "",
        "Cost = NONE minus remedy, same draws (positive = the remedy loses power). O69 step "
        "cells: reported only (NONE inflated by the step-outcome alignment).",
        "",
        "| Outcome | Dose | Step | Planted | B N / D / M | B cost DUM | B cost DEM | SQ N / D / M "
        "| SQ cost DUM | SQ cost DEM | T N / D / M | F N / D / M | I N / D / M |",
        "|---|---|---:|---:|---|---:|---:|---|---:|---:|---|---|---|",
    ]
    for c, o in pw:
        sg = a.DESIGN_SIGN[c.design]

        def cost(m: str, r: str, o: Mapping[str, float] = o) -> str:
            return f"{o[f'cost:{m}:{r}']:+.1f} ({o[f'cost_se:{m}:{r}']:.1f})"

        lines.append(
            f"| {a.label(c)} | {c.size:.0f}x | {_tri(o, f'B_{sg:+d}')} | {cost('dum', 'B')} | "
            f"{cost('dem', 'B')} | {_tri(o, f'SQ_{sg:+d}')} | {cost('dum', 'SQ')} | "
            f"{cost('dem', 'SQ')} | "
            + " | ".join(_tri(o, f"{r}_{sg:+d}") for r in ("T", "F", "I"))
            + " |"
        )
    lines += ["", "## The card's reading rule (computed)", ""]
    lines += [
        "| Rule | Remedy | O69 step b > 0 max (min) | lifted elsewhere | borderline | worst cost "
        "(cell) | material cells | fixes size | no material cost | reading |",
        "|---|---|---:|---|---|---|---:|---|---|---|",
    ]
    picks = []
    for rule in ("B", "SQ"):
        ax = [assess(rows, rule, m) for m in ("dum", "dem")]
        for x in ax:
            lines.append(
                f"| {rule} | {str(x['mode']).upper()} | {x['target_max']:.1f} "
                f"({x['target_min']:.1f}) | {'; '.join(x['lifted']) or 'none'} | "  # type: ignore[arg-type]
                f"{'; '.join(x['borderline']) or 'none'} | {x['worst_cost']:+.1f} "  # type: ignore[arg-type]
                f"({x['worst_cell']}) | {x['n_material']} of {x['n_set']} | "
                f"{'yes' if x['fixes'] else 'no'} | {'yes' if x['cheap'] else 'no'} | "
                f"{x['reading']} |"
            )
        picks.append(f"- Rule {rule}: preferred remedy by the card's rule: **{pick(ax)}**.")
    lines += ["", *picks]
    return "\n".join(lines) + "\n"


def _clean(row: Mapping[str, object]) -> dict[str, object]:
    return {k: None if isinstance(v, float) and math.isnan(v) else v for k, v in row.items()}


def main(arg: str) -> None:  # pragma: no cover - needs the cache
    ds, _, check = a.designs()
    print("\n".join(check))
    if arg == "check":
        return
    by = {d.name: d for d in ds}
    old = json.loads((RESULTS / "annual-size-1.json").read_text())
    rows: list[tuple[a.Cell, dict[str, float]]] = []
    for c in ar_cells():
        t0 = time.time()
        o = run_cell(by[c.design], c)
        rows.append((c, o))
        bad = reproduce([(c, o)], old)
        sg = a.DESIGN_SIGN[c.design] if c.size > 0 else 1
        print(f"{a.label(c)} size {c.size}: B+ {_tri(o, f'B_{sg:+d}')} repro "
              f"{'ok' if not bad else bad[0]} ({time.time() - t0:.0f}s)", flush=True)  # fmt: skip
        (RESULTS / "era-fix-1.json").write_text(
            json.dumps([_clean({**c.__dict__, **o}) for c, o in rows], indent=1)
        )
    repro = reproduce(rows, old)
    text = report(rows, check, repro)
    (RESULTS / "era-fix-1.md").write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else "check")
