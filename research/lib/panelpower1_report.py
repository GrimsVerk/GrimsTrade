"""Report of lane panel-power-1 (research/cards/panel-power-1.md): tables from the cached
per-draw summaries of research/lib/panelpower1.py. Run through `panelpower1.py report`."""

from __future__ import annotations

import json
import math
from datetime import UTC, datetime
from typing import Any

import numpy as np
import panelpower1 as pp

RULES = ("a", "b", "c", "d", "e", "f")
NAMES = {
    "a": "(a) t alone",
    "b": "(b) t + shifted",
    "c": "(c) t + both ranks",
    "d": "(d) **full rule**",
    "e": "(e) t + S kill",
    "f": "(f) proposal 2 (shifted + S rank)",
}
COSTS = (("shifted (a) - (b)", "a", "b"), ("IAAFT (b) - (c)", "b", "c"),
         ("S kill (c) - (d)", "c", "d"), ("whole rule (a) - (d)", "a", "d"))  # fmt: skip


def pct(r: float) -> str:
    return f"{100 * r:g}%"


def mde(x: float) -> str:
    return "> 4%" if math.isinf(x) else f"{100 * x:.2f}%"


def label(power: float) -> str:
    return "weak" if power < 50 else ("adequate" if power <= 80 else "strong")


def cost_label(c: float) -> str:
    return "cheap" if c <= 5 else ("moderate" if c <= 10 else "expensive")


def cell_tables(name: str, cell: str, doc: dict[str, Any]) -> list[str]:  # pragma: no cover
    z = pp.load_cell(name, cell)
    if not z:
        return [f"{cell}: not run.", ""]
    n = z["t"].shape[1]
    rl = pp.rules(z)
    grid = pp.R_GRID
    beyond = (
        " (beyond the card: the card runs W53 in PS only)" if (name, cell) == ("W53", "PI") else ""
    )
    out = [
        f"**{cell}** ({n:,} draws; MC SE in brackets){beyond}",
        "",
        "| Rule | " + " | ".join(f"r {pct(r)}" for r in grid) + " | MDE 50% | MDE 80% |",
        "|---|" + "---:|" * (len(grid) + 2),
    ]
    d: dict[str, Any] = {"n": n}
    if beyond:
        d["note"] = beyond.strip(" ()")
    for k in RULES:
        rates = [pp.rate(rl[k][i]) for i in range(len(grid))]
        m50 = pp.interp_r([x[0] for x in rates], grid, 50)
        m80 = pp.interp_r([x[0] for x in rates], grid, 80)
        d[k] = {"rates": rates, "mde50": m50, "mde80": m80}
        out.append(
            f"| {NAMES[k]} | "
            + " | ".join(f"{x[0]:.1f} ({x[1]:.1f})" for x in rates)
            + f" | {mde(m50)} | {mde(m80)} |"
        )
    mt = [float(np.mean(z["t"][i])) for i in range(len(grid))]
    s95 = [float(np.nanmedian(z["s95"][i])) if (~np.isnan(z["s95"][i])).any() else math.nan
           for i in range(len(grid))]  # fmt: skip
    nested = int((~np.isnan(z["s95"][-1])).sum())
    out += [
        "| mean k = 0 t | " + " | ".join(f"{x:+.2f}" for x in mt) + " | | |",
        "| median nested S 95% abs t | " + " | ".join(f"{x:.2f}" for x in s95) + " | | |",
        "",
        "Costs (points, paired SE):",
        "",
        "| Cost | " + " | ".join(f"r {pct(r)}" for r in grid) + " |",
        "|---|" + "---:|" * len(grid),
    ]
    d["mean_t"], d["s95_median"], d["nested_computed"] = mt, s95, nested
    for lab, a, b in COSTS:
        cs = [pp.paired(rl[a][i], rl[b][i]) for i in range(len(grid))]
        d[f"cost {lab}"] = cs
        out.append(f"| {lab} | " + " | ".join(f"{c[0]:.1f} ({c[1]:.1f})" for c in cs) + " |")
    if cell == "PS":
        lf = np.abs(z["corr"]) < pp.LEAK
        d["leak_free_n"] = int(lf.sum())
        out += ["", f"Leak-free draws (abs corr with the real dose < {pp.LEAK}): {lf.sum():,}.", ""]
        out.append("| Rule (leak-free) | " + " | ".join(f"r {pct(r)}" for r in grid) + " |")
        out.append("|---|" + "---:|" * len(grid))
        for k in ("a", "d"):
            rr = [pp.rate(rl[k][i][lf])[0] for i in range(len(grid))]
            d[f"leakfree_{k}"] = rr
            out.append(f"| {NAMES[k]} | " + " | ".join(f"{x:.1f}" for x in rr) + " |")
    out.append("")
    doc[f"{name} {cell}"] = d
    return out


def report() -> str:  # pragma: no cover - needs the run's files
    doc: dict[str, Any] = {}
    lines = [
        f"# panel-power-1: results ({datetime.now(UTC):%Y-%m-%d %H:%M} UTC)",
        "",
        "Card `research/cards/panel-power-1.md`; code `research/lib/panelpower1.py`. Pass rates "
        "(%) on the predicted side b < 0 with a planted lag-0 slope of partial R^2 r against the "
        "real outcome (net of the k = 0 controls and dummies). r = 0 is the size. Nested S: "
        f"{pp.N_IN:,} draws per planted dose; IAAFT 40 per market, {pp.IAAFT_ROUNDS} rounds. "
        "W39's halves, no-suspect and bootstrap conditions left out (upper bound).",
        "",
        "Sharpe-like units: annual information ratio of a linear one-year timing position per "
        "market before costs, rho / sqrt(1 + rho^2) with rho = sqrt(r): "
        + ", ".join(f"r {pct(r)} -> {pp.info_ratio(r):.3f}" for r in pp.R_GRID[1:])
        + ".",
        "",
    ]
    for name in pp.GATES:
        pbf = pp.cache_dir() / f"{name}-PB.json"
        pb = json.loads(pbf.read_text()) if pbf.exists() else None
        lines += [f"## {name}", ""]
        if pb:
            eff = ", ".join(
                f"r {pct(r)}: {math.sqrt(r / (1 - r)) * pb['sd_y']:.2f}" for r in pp.R_GRID[1:]
            )
            unit = "one-year log excess return" if name == "W39" else "100 x one-year return"
            lines += [
                f"Outcome residual SD {pb['sd_y']:.2f} ({unit}); planted 1-SD dose "
                f"effect in those units: {eff}. Real fit: b {pb['b_hat']:+.3f}, t "
                f"{pb['real_t']:+.2f}, partial R^2 {100 * pb['real_partial_r2']:.2f}%.",
                "",
            ]
        for cell in ("PS", "PI"):
            lines += cell_tables(name, cell, doc)
        if pb:
            g = pb["grid"]

            def at(r: float, pb: dict[str, Any] = pb, g: list[float] = g) -> int:
                return int(np.argmin(np.abs(np.array(g) - r)))

            lines += [
                "**PB** (the real dose, real fit removed, one world): smallest r from which "
                "each rule passes on the 0.05% grid: "
                + ", ".join(f"{NAMES[k]} {mde(v)}" for k, v in pb["first"].items())
                + ".",
                "",
                "| r | t | shifted rank | IAAFT rank | S 95% | S rank |",
                "|---:|---:|---:|---:|---:|---:|",
            ]
            for r in (0.0025, 0.005, 0.01, 0.02, 0.03, 0.04, 0.06):
                i = at(r)
                lines.append(
                    f"| {pct(r)} | {pb['t'][i]:+.2f} | {pb['rS'][i]} | {pb['rI'][i]} | "
                    f"{pb['s95'][i]:.2f} | {pb['rP'][i]} |"
                )
            lines.append("")
            doc[f"{name} PB"] = pb["first"]
    # card rules
    i1 = pp.R_GRID.index(0.01)
    full = {g: doc[f"{g} PS"]["d"]["rates"][i1][0] for g in pp.MAIN if f"{g} PS" in doc}
    weak = [g for g, v in full.items() if v < 50]
    under = len(weak) >= 2
    lines += [
        "## Card rules (PS, r = 1%)",
        "",
        "1. Full rule power: "
        + ", ".join(f"{g} {v:.1f}% ({label(v)})" for g, v in full.items())
        + f" -> **{'underpowered' if under else 'not underpowered'} at realistic sizes** "
        f"({len(weak)} of {len(full)} main designs below 50%).",
    ]
    cl = []
    for g in pp.GATES:
        if f"{g} PS" not in doc:
            continue
        parts = []
        for lab, _, _ in COSTS[:3]:
            c = doc[f"{g} PS"][f"cost {lab}"][i1][0]
            parts.append(f"{lab.split(' ')[0]} {c:.1f} ({cost_label(c)})")
        cl.append(f"{g}: " + ", ".join(parts))
    lines.append("2. Stage costs at r = 1%: " + "; ".join(cl) + ".")
    sized = {g: doc[f"{g} PS"]["f"]["rates"][0][0] for g in pp.GATES if f"{g} PS" in doc}
    gain = {g: doc[f"{g} PS"]["f"]["rates"][i1][0] - full[g] for g in full}
    ok = all(v <= pp.SIZE_LINE for v in sized.values())
    prop = ok and sum(v >= 5 for v in gain.values()) >= 2
    lines.append(
        "3. Proposal 2 size at r = 0: "
        + ", ".join(f"{g} {v:.1f}%" for g, v in sized.items())
        + "; power minus full rule at r = 1%: "
        + ", ".join(f"{g} {v:+.1f}" for g, v in gain.items())
        + f" -> **{'proposed' if prop else 'not proposed'}**."
    )
    lines += [
        "",
        "## Post hoc (not on the card; same stored draws, no new fit)",
        "",
        "Oracle line: t alone judged against a fixed line set on the r = 0 draws of the same "
        "cell (one-sided 5% and 2.5% quantile of t), i.e. t alone at its true size if the "
        "design's null were known. Power at r = 0.5 / 1 / 2%; beside it the median nested S "
        "95% abs t at r = 0 and 1% (the per-draw S null widens as the planted link grows).",
        "",
        "| Gate | cell | line 5% | power 5% | line 2.5% | power 2.5% | S 95% r 0 / 1% |",
        "|---|---|---:|---|---:|---|---|",
    ]
    for g in pp.GATES:
        for c in ("PS", "PI"):
            z = pp.load_cell(g, c)
            if not z:
                continue
            t = z["t"]
            row = [g, c]
            for a in (0.05, 0.025):
                cr = float(np.quantile(t[0], a))
                pw = [100 * float(np.mean(t[i] <= cr)) for i in (2, 3, 4)]
                row += [f"{cr:+.2f}", " / ".join(f"{x:.1f}" for x in pw)]
                doc[f"{g} {c} oracle {a}"] = {"line": cr, "power": pw}
            ss = [float(np.nanmedian(z["s95"][i])) for i in (0, 3)]
            row.append(f"{ss[0]:.2f} / {ss[1]:.2f}")
            lines.append("| " + " | ".join(row) + " |")
    doc["card"] = {"full_r1": full, "underpowered": under, "p2_size": sized, "p2_gain": gain,
                   "p2_proposed": prop}  # fmt: skip
    (pp.RESULTS / "panel-power-1.json").write_text(json.dumps(doc, indent=1, default=float))
    return "\n".join(lines) + "\n"
