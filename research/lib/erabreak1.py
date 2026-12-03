"""Lane era-break-1 (card research/cards/era-break-1.md, pushed before any number).

Other era breaks on the post-1950 JST world designs of size-post1950-1 (O62, O65, O71, X71eb,
X71bb): synthetic AR(1) doses with no step or a +1.5 AR-SD step on dose years >= 1973 or >= 1980,
fitted on the same draws under three variants:

- NONE: the gates' fits as they are (size-post1950-1);
- DUM1973 / DUM1980: a dummy 1[dose year >= Y] next to the controls in every fit (true fit,
  40 earlier-dose calendars by their own dose year, 40 IAAFT surrogate fits), left out of a fit
  with fewer than MIN_ERA rows on either side of Y.

No-step cells use size-post1950-1's seeds and call order, so NONE reproduces its rows.

    uv run python -I research/lib/erabreak1.py check   # designs, era-dummy t, dummy drops
    uv run python -I research/lib/erabreak1.py sim     # all cells -> results/era-break-1.md

Imports `sizepost1950` and `annualsize1`; writes statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import annualsize1 as a1  # noqa: E402
import gatenull4  # noqa: E402
import sizepost1950 as sp  # noqa: E402

RESULTS = HERE.parent / "results"
BREAKS = (1973, 1980)
MODES = ("none", "d1973", "d1980")
RULES = ("T", "F", "I", "B", "SQ")
STEP = 1.5
MIN_ERA = 5
N_NULL = 2000
N_POWER = 1000
LINE = sp.LINE  # 7.3%
NOMINAL = 4.9
COST_LINE = 5.0
SCREEN = 1.5  # size-post1950-1's post hoc |era-dummy t| threshold
Rows = a1.Rows


def mode_year(mode: str) -> int | None:
    return None if mode == "none" else int(mode[1:])


def with_dummy(r: Rows, year: int) -> Rows:
    """r with the column 1[dose year >= year] added to its regressors, or r itself when either
    side of `year` has fewer than MIN_ERA rows (the dummy is then left out of that fit)."""
    g = r.t >= year
    if g.sum() < MIN_ERA or (~g).sum() < MIN_ERA:
        return r
    return Rows(r.k, r.t, r.period, r.y, np.column_stack([r.z, g.astype(float)]))


def rows_for(r: Rows, mode: str) -> Rows:
    y = mode_year(mode)
    return r if y is None else with_dummy(r, y)


def ar1_step_year(
    rng: np.random.Generator, years: np.ndarray, s: int, phi: float, step: float, year: int
) -> np.ndarray:
    """(len(years), s) unit-SD AR(1) paths plus `step` on years >= year (no step if year 0)."""
    x = gatenull4.ar1_paths(rng, len(years), s, phi)
    if year == 0 or step == 0.0:
        return x
    out: np.ndarray = x + step * (years >= year)[:, None]
    return out


def draw_stats_modes(
    d: sp.Design, x: np.ndarray, x0: int, rng: np.random.Generator, beta: float = 0.0
) -> dict[str, dict[str, np.ndarray]]:
    """As `sizepost1950.draw_stats` (one IAAFT batch of the raw doses over the design's IAAFT
    span: the only random call), with true / earlier-dose / IAAFT t under every mode."""
    s = x.shape[1]
    span = np.arange(d.gate[0], d.gate[1] + 1)
    xs = x[span - x0]
    zst = (x - xs.mean(axis=0)) / xs.std(axis=0, ddof=1)

    def yy(r: Rows) -> np.ndarray | None:
        if beta == 0.0:
            return None
        out: np.ndarray = r.y[:, None] + beta * zst[r.t + r.k - x0]
        return out

    isp = np.arange(d.iaaft[0], d.iaaft[1] + 1)
    sur = a1.iaaft_batch(rng, x[isp - x0])
    y0 = yy(d.true)
    ysur = None if y0 is None else np.repeat(y0, a1.N_SURR, axis=1)
    acf = a1.acf1_rows(xs)
    out: dict[str, dict[str, np.ndarray]] = {}
    for m in MODES:
        tr = rows_for(d.true, m)
        out[m] = {
            "t0": sp.t_stats(tr, x, x0, d.lags, y0),
            "tf": np.column_stack(
                [sp.t_stats(rows_for(r, m), x, x0, d.lags, yy(r)) for r in d.cal]
            ),
            "ti": sp.t_stats(tr, sur, d.iaaft[0], d.lags, ysur).reshape(s, a1.N_SURR),
            "acf": acf,
        }
    return out


@dataclass
class Cell:
    design: str
    phi: float
    year: int = 0  # dose step year (0 = no step)
    size: float = 0.0
    sims: int = N_NULL


def seed(d: sp.Design, c: Cell) -> list[int]:
    """size-post1950-1's seed for no-step cells; a year-tagged seed for step cells."""
    base = [sp.SEED, d.num, round(c.phi * 100)]
    if c.year == 0:
        return [*base, 0, round(c.size * 10)]
    return [*base, round(STEP * 10), round(c.size * 10), c.year]


def run_cell(d: sp.Design, c: Cell, batch: int = 100) -> dict[str, float]:
    """Keys '<mode>:<rule>_<sign>' (%), '<mode>:T2', family SD / median; for power cells
    'cost:<mode>:<rule>' and 'cost_se:<mode>:<rule>' (NONE minus mode, b > 0, paired)."""
    x0 = d.gate[0] - sp.MAXK
    years = np.arange(x0, d.gate[1] + 1)
    rng = np.random.default_rng(seed(d, c))
    beta = c.size * d.est * d.sign
    acc: dict[str, list[np.ndarray]] = {}

    def add(k: str, v: np.ndarray) -> None:
        acc.setdefault(k, []).append(v)

    done = 0
    while done < c.sims:
        s = min(batch, c.sims - done)
        x = ar1_step_year(rng, years, s, c.phi, STEP, c.year)
        st = draw_stats_modes(d, x, x0, rng, beta)
        for m in MODES:
            for sg in (-1, 1):
                for k, v in a1.rule_rates(st[m], sg).items():
                    add(f"{m}:{k}_{sg:+d}", v)
            add(f"{m}:T2", np.abs(st[m]["t0"]) >= 2)
            add(f"{m}:sd_f", np.nanstd(st[m]["tf"], axis=1, ddof=1))
            add(f"{m}:med_f", np.nanmedian(st[m]["tf"], axis=1))
            add(f"{m}:sd_i", np.nanstd(st[m]["ti"], axis=1, ddof=1))
            add(f"{m}:med_i", np.nanmedian(st[m]["ti"], axis=1))
        add("acf", st["none"]["acf"])
        add("hiacf", st["none"]["acf"] >= sp.ACF_LINE)
        done += s
    cat = {k: np.concatenate(v) for k, v in acc.items()}
    out: dict[str, float] = {"n": float(c.sims)}
    for k, v in cat.items():
        out[k] = float(100 * v.mean()) if v.dtype == bool else float(np.mean(v))
    if c.size > 0:
        for m in MODES[1:]:
            for r in RULES:
                diff = cat[f"none:{r}_+1"].astype(float) - cat[f"{m}:{r}_+1"]
                out[f"cost:{m}:{r}"] = float(100 * diff.mean())
                out[f"cost_se:{m}:{r}"] = float(100 * diff.std(ddof=1) / math.sqrt(len(diff)))
    return out


def cells(ds: Sequence[sp.Design]) -> list[Cell]:
    out = [Cell(d.name, phi, y) for d in ds for phi in sp.PHIS for y in (0, *BREAKS)]
    out += [
        Cell(d.name, phi, y, size, N_POWER)
        for d in ds
        if d.est > 0
        for phi in sp.PHIS
        for y in (0, *BREAKS)
        for size in sp.SIZES
    ]
    return out


def reproduce(
    rows: Sequence[tuple[Cell, Mapping[str, float]]], old: Sequence[Mapping[str, object]]
) -> list[str]:
    """Mismatches between NONE on the no-step cells and size-post1950-1's no-step rows."""
    ref = {
        (o["design"], round(float(o["phi"]), 2), float(o["size"])): o  # type: ignore[arg-type]
        for o in old
        if float(o["step"]) == 0.0
    }  # type: ignore[arg-type]
    bad = []
    for c, o in rows:
        if c.year != 0:
            continue
        r = ref.get((c.design, round(c.phi, 2), c.size))
        if r is None:
            bad.append(f"{label(c)} size {c.size}: no size-post1950-1 row")
            continue
        for k in [f"{rule}_{sg:+d}" for rule in RULES for sg in (-1, 1)] + ["T2"]:
            if r[k] != o[f"none:{k}"]:
                bad.append(f"{label(c)} size {c.size} {k}: {r[k]} vs {o[f'none:{k}']}")
    return bad


def label(c: Cell) -> str:
    return f"{c.design} | {c.phi:.2f} | {c.year or 'none'}"


def right_mode(year: int) -> str:
    return f"d{year}"


def assess(
    rows: Sequence[tuple[Cell, Mapping[str, float]]], fav: Mapping[tuple[str, int], int]
) -> dict[str, object]:
    """The card's reading rule. fav[(design, year)] = sign of the era-dummy t at year."""
    nul = [(c, o) for c, o in rows if c.size == 0]
    pw = [(c, o) for c, o in rows if c.size > 0]
    designs = sorted({c.design for c, _ in nul}, key=lambda n: [c.design for c, _ in nul].index(n))
    out: dict[str, object] = {}
    for y in BREAKS:
        m = right_mode(y)
        per: dict[str, dict[str, object]] = {}
        for dn in designs:
            cs = [o for c, o in nul if c.design == dn and c.year == y]
            sg = fav[(dn, y)]
            info: dict[str, object] = {"fav": sg}
            for side, s in (("fav", sg), ("other", -sg)):
                for r in ("B", "SQ"):
                    v = [o[f"none:{r}_{s:+d}"] for o in cs]
                    info[f"over_{side}_{r}"] = sum(x > LINE for x in v)
                    info[f"elev_{side}_{r}"] = sum(x > NOMINAL for x in v)
                    info[f"max_{side}_{r}"] = max(v)
                    info[f"dum_max_{side}_{r}"] = max(o[f"{m}:{r}_{s:+d}"] for o in cs)
            info["dangerous"] = info["over_fav_B"] >= 2 or info["over_fav_SQ"] >= 2  # type: ignore[operator]
            info["dangerous_other"] = info["over_other_B"] >= 2 or info["over_other_SQ"] >= 2  # type: ignore[operator]
            per[dn] = info
        dang = [dn for dn, i in per.items() if i["dangerous"] or i["dangerous_other"]]
        fixes = all(
            o[f"{m}:{r}_{s:+d}"] <= LINE
            for c, o in nul
            if c.design in dang and c.year == y
            for r in ("B", "SQ")
            for s in (-1, 1)
        )
        lifted, border = [], []
        for c, o in nul:
            if c.year not in (0, y):
                continue
            for r in ("B", "SQ"):
                for s in (-1, 1):
                    before, after = o[f"none:{r}_{s:+d}"], o[f"{m}:{r}_{s:+d}"]
                    if before <= LINE < after:
                        tag = (
                            f"{c.design} phi {c.phi:.2f} step {c.year or 'none'} {r} "
                            f"b{'>' if s > 0 else '<'}0: {before:.1f} -> {after:.1f}"
                        )
                        (border if after - a1.se(after, o["n"]) <= LINE else lifted).append(tag)
        costs = {
            r: [
                (
                    o[f"cost:{m}:{r}"],
                    o[f"cost_se:{m}:{r}"],
                    f"{c.design} phi {c.phi:.2f} {c.size:.0f}x",
                )
                for c, o in pw
                if c.year == 0
            ]
            for r in ("B", "SQ")
        }
        n_mat = {r: sum(v > COST_LINE for v, _, _ in cs) for r, cs in costs.items()}
        worst = {r: max(cs) for r, cs in costs.items()}
        if not dang:
            verdict = "no danger"
        elif not fixes:
            verdict = "dangerous, DUM does not fix"
        elif max(n_mat.values()) == 0:
            verdict = "dangerous, DUM fixes, cheap"
        else:
            verdict = "dangerous, DUM fixes with a material cost"
        out[str(y)] = {
            "per": per,
            "dangerous": dang,
            "fixes": fixes,
            "lifted": lifted,
            "borderline": border,
            "n_material": n_mat,
            "worst": worst,
            "verdict": verdict,
        }
    return out


# --- real data (needs the cache) ---


def outcome_facts(
    ds: Sequence[sp.Design],
) -> tuple[list[str], dict[tuple[str, int], int], dict[str, object]]:
    """Era-dummy t and raw outcome shift at each break (and 1984 for reference), and how many
    earlier-dose calendars drop the dummy. Outcome-only (no dose)."""
    lines = [
        "| Outcome | Year | raw shift (SD) | era-dummy t | favoured side | calendars without "
        "the dummy (k) | true-fit rows before / after |",
        "|---|---:|---:|---:|---|---|---:|",
    ]
    fav: dict[tuple[str, int], int] = {}
    facts: dict[str, object] = {}
    for d in ds:
        y = d.true.y
        for yr in (*BREAKS, 1984):
            post = d.true.t >= yr
            sh = float((y[post].mean() - y[~post].mean()) / y.std(ddof=1))
            et = sp.era_dummy_t(d, yr)
            drop = [r.k for r in d.cal if with_dummy(r, yr) is r]
            s = 1 if et > 0 else -1
            if yr in BREAKS:
                fav[(d.name, yr)] = s
            facts[f"{d.name}:{yr}"] = {"shift": sh, "era_t": et, "drop_k": drop}
            ks = f"{len(drop)} ({min(drop)}-{max(drop)})" if drop else "0"
            lines.append(
                f"| {d.name} | {yr}{' (#312, reference)' if yr == 1984 else ''} | "
                f"{sh:+.2f} | {et:+.2f} | b {'>' if s > 0 else '<'} 0 | {ks} | "
                f"{int((~post).sum())} / {int(post.sum())} |"
            )
    return lines, fav, facts


def report(
    rows: list[tuple[Cell, dict[str, float]]],
    facts_lines: list[str],
    fav: Mapping[tuple[str, int], int],
    res: Mapping[str, object],
    repro: list[str],
) -> str:
    def r(o: Mapping[str, float], k: str) -> str:
        return f"{o[k]:.1f} ({a1.se(o[k], o['n']):.1f})"

    nul = [(c, o) for c, o in rows if c.size == 0]
    pw = [(c, o) for c, o in rows if c.size > 0]
    lines = [
        "# era-break-1: 1973 / 1980 era steps on the post-1950 JST world designs, NONE vs DUM",
        "",
        "Card `research/cards/era-break-1.md`; code `research/lib/erabreak1.py`. JST R6 (CC "
        "BY-NC-SA 4.0): statistics only. Synthetic AR(1) doses against the real outcome designs "
        "of size-post1950-1; no real dose is used.",
        "",
        "## Outcome facts (outcome-only; the era-dummy t sets the favoured side)",
        "",
        *facts_lines,
        "",
        "## Code check: NONE vs size-post1950-1's no-step rows",
        "",
        (
            "**Passed**: NONE reproduces every no-step T, E, I, B, SQ rate (both signs) "
            "and |t| >= 2 of size-post1950-1 exactly."
            if not repro
            else "**FAILED** (numbers below must not be read):\n\n"
            + "\n".join(f"- {b}" for b in repro)
        ),
        "",
        "Rules (%, MC SE in brackets): T one-sided NW t >= 2; E = T and earlier-dose rank <= 2 "
        "of 41; I = T and IAAFT rank <= 2; B = T and both; SQ = E if raw dose acf1 < 0.8 else B. "
        f"Line {LINE}%. Step +{STEP} AR SDs on dose years >= the year shown. Variants: NONE, "
        "D73 (dummy 1[dose year >= 1973] in every fit), D80 (>= 1980).",
        "",
    ]
    for side in ("fav", "other"):
        lines += [
            f"## Size on the {'favoured' if side == 'fav' else 'other'} side "
            f"({N_NULL:,} nulls per cell; side = sign of the era-dummy t at the step year, "
            "at 1973 for no-step rows)",
            "",
            "| Outcome | phi | Step | sign | abs t>=2 N / D73 / D80 | T N / D73 / D80 | "
            "E N / D73 / D80 | I N / D73 / D80 | B N / D73 / D80 | SQ N / D73 / D80 |",
            "|---|---:|---|---|---:|---:|---:|---:|---:|---:|",
        ]
        for c, o in nul:
            s = fav[(c.design, c.year or 1973)] * (1 if side == "fav" else -1)
            ks = [f"{k}_{s:+d}" for k in RULES]
            vals = [" / ".join(f"{o[f'{m}:T2']:.1f}" for m in MODES)]
            vals += [" / ".join(f"{o[f'{m}:{k}']:.1f}" for m in MODES) for k in ks]
            lines.append(f"| {label(c)} | b {'>' if s > 0 else '<'} 0 | " + " | ".join(vals) + " |")
        lines.append("")
    lines += [
        f"## Power, b > 0 ({N_POWER:,} planted controls per cell; cost = NONE minus DUM, "
        "paired SE)",
        "",
        "| Outcome | phi | Step | Planted | B N / D73 / D80 | SQ N / D73 / D80 | "
        "cost B D73 | cost B D80 | cost SQ D73 | cost SQ D80 |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for c, o in pw:
        b = " / ".join(f"{o[f'{m}:B_+1']:.1f}" for m in MODES)
        q = " / ".join(f"{o[f'{m}:SQ_+1']:.1f}" for m in MODES)
        cs = " | ".join(
            f"{o[f'cost:{m}:{k}']:+.1f} ({o[f'cost_se:{m}:{k}']:.1f})"
            for k in ("B", "SQ")
            for m in MODES[1:]
        )
        lines.append(f"| {label(c)} | {c.size:.0f}x | {b} | {q} | {cs} |")
    lines += ["", "## Reading rule (card)", ""]
    for y in BREAKS:
        a = res[str(y)]
        assert isinstance(a, dict)
        lines += [
            f"### {y} (right dummy D{str(y)[2:]})",
            "",
            "| Outcome | favoured | B over 7.3 fav (of 6) | SQ over fav | max B / SQ fav "
            "NONE | max B / SQ fav DUM | B / SQ over other | max B / SQ other NONE | "
            "max B / SQ other DUM | dangerous |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---|",
        ]
        for dn, i in a["per"].items():
            lines.append(
                f"| {dn} | b {'>' if i['fav'] > 0 else '<'} 0 | {i['over_fav_B']} | "
                f"{i['over_fav_SQ']} | {i['max_fav_B']:.1f} / {i['max_fav_SQ']:.1f} | "
                f"{i['dum_max_fav_B']:.1f} / {i['dum_max_fav_SQ']:.1f} | {i['over_other_B']} / "
                f"{i['over_other_SQ']} | {i['max_other_B']:.1f} / {i['max_other_SQ']:.1f} | "
                f"{i['dum_max_other_B']:.1f} / {i['dum_max_other_SQ']:.1f} | "
                f"{'fav' if i['dangerous'] else ''}{' other' if i['dangerous_other'] else ''}"
                f"{'' if i['dangerous'] or i['dangerous_other'] else 'no'} |"
            )
        w = a["worst"]
        lines += [
            "",
            f"- Dangerous design-years: {', '.join(a['dangerous']) or 'none'}; DUM fixes: "
            f"{a['fixes'] if a['dangerous'] else 'n/a'}.",
            f"- Lifted by DUM (B / SQ, beyond 1 SE): {'; '.join(a['lifted']) or 'none'}; "
            f"borderline: {'; '.join(a['borderline']) or 'none'}.",
            f"- Material power costs (no-step cells, > {COST_LINE:.0f} points, of 36): B "
            f"{a['n_material']['B']}, SQ {a['n_material']['SQ']}; worst B {w['B'][0]:+.1f} "
            f"(SE {w['B'][1]:.1f}, {w['B'][2]}), worst SQ {w['SQ'][0]:+.1f} (SE {w['SQ'][1]:.1f}, "
            f"{w['SQ'][2]}).",
            f"- **Verdict {y}: {a['verdict']}.**",
            "",
        ]
    lines += [
        "### Era-dummy screen (|era-dummy t| >= 1.5 predicts dangerous)",
        "",
        "| Outcome | Year | era-dummy t | predicted | dangerous (either side) | hit |",
        "|---|---:|---:|---|---|---|",
    ]
    hits = 0
    for y in BREAKS:
        a = res[str(y)]
        assert isinstance(a, dict)
        for dn, i in a["per"].items():
            et = i["era_t"]
            pred = abs(et) >= SCREEN
            dang = bool(i["dangerous"] or i["dangerous_other"])
            hits += pred == dang
            lines.append(
                f"| {dn} | {y} | {et:+.2f} | {'yes' if pred else 'no'} | "
                f"{'yes' if dang else 'no'} | {'yes' if pred == dang else 'MISS'} |"
            )
    lines += ["", f"Screen score: {hits} of {2 * len(res[str(BREAKS[0])]['per'])} right."]  # type: ignore[index]
    return "\n".join(lines) + "\n"


_DS: dict[str, sp.Design] = {}


def _work(c: Cell) -> tuple[Cell, dict[str, float], float]:  # pragma: no cover - needs the cache
    t0 = time.time()
    return c, run_cell(_DS[c.design], c), time.time() - t0


def main(arg: str, workers: int = 2) -> None:  # pragma: no cover - needs the cache
    import multiprocessing as mp

    ds = sp.designs()
    flines, fav, facts = outcome_facts(ds)
    print("\n".join(flines))
    if arg == "check":
        return
    _DS.update({d.name: d for d in ds})
    todo = cells(ds)
    got: dict[int, tuple[Cell, dict[str, float]]] = {}
    with mp.get_context("fork").Pool(workers) as pool:
        for c, o, dt in pool.imap_unordered(_work, todo):
            got[todo.index(c)] = (c, o)
            print(
                f"{label(c)} size {c.size}: B+ {o['none:B_+1']:.1f}/{o['d1973:B_+1']:.1f}/"
                f"{o['d1980:B_+1']:.1f} ({dt:.0f}s, {len(got)}/{len(todo)})",
                flush=True,
            )
    rows = [got[i] for i in range(len(todo))]
    old = json.loads((RESULTS / "size-post1950-1.json").read_text())["cells"]
    repro = reproduce(rows, old)
    res = assess(rows, fav)
    for y in BREAKS:
        per = res[str(y)]["per"]  # type: ignore[index]
        for dn in per:
            per[dn]["era_t"] = facts[f"{dn}:{y}"]["era_t"]  # type: ignore[index]
    (RESULTS / "era-break-1.json").write_text(
        json.dumps(
            {
                "facts": facts,
                "reproduction_mismatches": repro,
                "reading": res,
                "cells": [a1._clean({**c.__dict__, **o}) for c, o in rows],
            },
            indent=1,
        )
    )
    text = report(rows, flines, fav, res, repro)
    (RESULTS / "era-break-1.md").write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else "check")
