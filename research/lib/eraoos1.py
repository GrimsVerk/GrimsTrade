"""Lane era-oos-1 (card research/cards/era-oos-1.md, pushed before any number).

Out-of-sample check of era-screen-1's frozen screens R1 (|era-dummy t at Y| >= 1.0) and R2
(R1 and calendar rank of the pure step <= 12) on design-years not used to pick them:

- A1 / A2: era-screen-1's five post-1950 designs, break years 1960-2005, +0.75 / +1.0 AR-SD step;
- B: annual-size-1's pre-1939 designs O68 / O69, break years 1895-1930, +1.5 AR-SD step.

NONE only, six phi cells per design-year, era-screen-1's label rule, 1,000 draws per cell.

    uv run python -I research/lib/eraoos1.py check   # designs and predictors
    uv run python -I research/lib/eraoos1.py sim     # all cells -> results/era-oos-1.md

Imports `erascreen1`, `erabreak1`, `sizepost1950`, `annualsize1`; statistics only (JST R6 is
CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import annualsize1 as a1  # noqa: E402
import erabreak1 as eb  # noqa: E402
import erascreen1 as es  # noqa: E402
import sizepost1950 as sp  # noqa: E402

RESULTS = HERE.parent / "results"
YEARS_A = es.YEARS  # 1960 .. 2005
YEARS_B = tuple(range(1895, 1931, 5))  # 1895 .. 1930
STEPS_A = {"A1": 0.75, "A2": 1.0}
STEP_B = 1.5
PHIS = sp.PHIS  # 0.30 .. 0.95
LINE = sp.LINE
N_SIMS = 1000
MIN_SIDE = 5
R1_T = 1.0
R2_RANK = 12
N_MC = 400
MC_SEED = 7311
SETS = ("A1", "A2", "B")


@dataclass(frozen=True)
class Cell:
    set: str
    design: str
    phi: float
    year: int
    step: float
    sims: int = N_SIMS


# --- set A: post-1950 designs, a step-size argument ---


def seed_a(d: sp.Design, c: Cell) -> list[int]:
    """era-break-1's step-cell seed with the step field (step 1.5 gives era-screen-1's seed)."""
    return [sp.SEED, d.num, round(c.phi * 100), round(c.step * 10), 0, c.year]


def run_cell_a(d: sp.Design, c: Cell, batch: int = 100) -> dict[str, float]:
    """`erascreen1.run_cell` with the step size as an argument."""
    x0 = d.gate[0] - sp.MAXK
    years = np.arange(x0, d.gate[1] + 1)
    rng = np.random.default_rng(seed_a(d, c))
    acc: dict[str, list[np.ndarray]] = {}
    done = 0
    while done < c.sims:
        s = min(batch, c.sims - done)
        x = eb.ar1_step_year(rng, years, s, c.phi, c.step, c.year)
        st = es.draw_none(d, x, x0, rng)
        for sg in (-1, 1):
            for k, v in a1.rule_rates(st, sg).items():
                acc.setdefault(f"{k}_{sg:+d}", []).append(v)
        done += s
    out: dict[str, float] = {"n": float(c.sims)}
    for k, v in acc.items():
        out[k] = float(100 * np.concatenate(v).mean())
    return out


# --- set B: pre-1939 annual designs ---


def seed_b(d: a1.Design, c: Cell) -> list[int]:
    return [a1.SEED, int(d.name[1:]), 0, round(c.phi * 100), round(c.step * 10), 0, c.year, 1]


def run_cell_b(d: a1.Design, c: Cell, batch: int = 100) -> dict[str, float]:
    """annual-size-1's draw (`annualsize1.draw_stats`, NONE) with a step at c.year."""
    g0 = d.gate[0]
    years = np.arange(g0, a1.LAST_DOSE + 1)
    rng = np.random.default_rng(seed_b(d, c))
    acc: dict[str, list[np.ndarray]] = {}
    done = 0
    while done < c.sims:
        s = min(batch, c.sims - done)
        x = eb.ar1_step_year(rng, years, s, c.phi, c.step, c.year)
        st = a1.draw_stats(d, x, g0, rng)
        for sg in (-1, 1):
            for k, v in a1.rule_rates(st, sg).items():
                acc.setdefault(f"{k}_{sg:+d}", []).append(v)
        done += s
    out: dict[str, float] = {"n": float(c.sims)}
    for k, v in acc.items():
        out[k] = float(100 * np.concatenate(v).mean())
    return out


def era_t_b(r: a1.Rows, g0: int, g1: int, year: int) -> float:
    """NW t (annual-size-1's lags) of 1[dose year >= year] on r's rows; 0 if either side of
    `year` has fewer than 2 rows (as erascreen1.calendar_t)."""
    g = r.t >= year
    if g.sum() < 2 or (~g).sum() < 2:
        return 0.0
    x = (np.arange(g0, g1 + 1) >= year).astype(float)[:, None]
    return float(a1.t_stats(r, x, g0)[0])


def predictors_b(d: a1.Design, year: int) -> dict[str, float]:
    g0, g1 = d.gate
    t0 = era_t_b(d.true, g0, g1, year)
    tcal = np.array([era_t_b(r, g0, g1, year) for r in d.fwd])
    post = d.true.t >= year
    return {
        "era_t": t0,
        "P1": abs(t0),
        "rank_cal": float(1 + np.sum((1 if t0 > 0 else -1) * tcal >= abs(t0))),
        "rows_before": float((~post).sum()),
        "rows_after": float(post.sum()),
    }


# --- scoring ---


def flags(dy: Sequence[Mapping[str, object]]) -> dict[str, list[bool]]:
    p1 = [float(r["P1"]) for r in dy]  # type: ignore[arg-type]
    rk = [float(r["rank_cal"]) for r in dy]  # type: ignore[arg-type]
    return {
        "R1": [p >= R1_T for p in p1],
        "R2": [p >= R1_T and k <= R2_RANK for p, k in zip(p1, rk, strict=True)],
    }


def score_rule(
    flag: Sequence[bool],
    dy: Sequence[Mapping[str, object]],
) -> dict[str, object]:
    lab = [bool(r["dangerous"]) for r in dy]
    miss = [r for f, r in zip(flag, dy, strict=True) if r["dangerous"] and not f]
    n_d = sum(lab)
    caught = sum(f and g for f, g in zip(flag, lab, strict=True))
    false = sum(f and not g for f, g in zip(flag, lab, strict=True))
    return {
        "n": len(dy),
        "dangerous": n_d,
        "flagged": sum(flag),
        "caught": caught,
        "missed": len(miss),
        "missed_borderline": sum(bool(r["borderline"]) for r in miss),
        "counted": len(miss) - 0.5 * sum(bool(r["borderline"]) for r in miss),
        "max_miss_severity": max((float(r["severity"]) for r in miss), default=0.0),  # type: ignore[arg-type]
        "false": false,
        "hit_rate": caught / n_d if n_d else float("nan"),
        "false_share": false / sum(flag) if sum(flag) else float("nan"),
        "misses": [f"{r['design']} {r['year']}" for r in miss],
    }


def read_rule(per_set: Mapping[str, Mapping[str, object]]) -> str:
    """Card reading rule on one rule's per-set scores."""
    counted = sum(float(s["counted"]) for s in per_set.values())  # type: ignore[arg-type]
    worst = max(float(s["max_miss_severity"]) for s in per_set.values())  # type: ignore[arg-type]
    any2 = any(float(s["counted"]) >= 2 for s in per_set.values())  # type: ignore[arg-type]
    if counted >= 3 or any2 or worst >= 12:
        return "fails"
    if counted <= 1 and worst < 10:
        return "holds"
    return "unclear"


def mc_labels(
    cs_by_dy: Sequence[Sequence[Mapping[str, float]]],
    favs: Sequence[int],
    rng: np.random.Generator,
) -> list[bool]:
    """One label-noise draw: every cell's B and SQ rates (both signs) redrawn as normal with
    their binomial MC SE; era-screen-1's label rule on the redrawn rates."""
    out = []
    for cs, fav in zip(cs_by_dy, favs, strict=True):
        new = []
        for o in cs:
            n = o["n"]
            new.append(
                {
                    "n": n,
                    **{
                        k: o[k] + rng.normal() * a1.se(o[k], n)
                        for k in ("B_+1", "B_-1", "SQ_+1", "SQ_-1")
                    },
                }
            )
        out.append(bool(es.label_design_year(new, fav)["dangerous"]))
    return out


def assess_set(
    rows: Sequence[tuple[Cell, Mapping[str, float]]],
    pred: Mapping[tuple[str, int], Mapping[str, float]],
    names: Sequence[str],
    years: Sequence[int],
    cluster: bool,
) -> dict[str, object]:
    dy: list[dict[str, object]] = []
    cs_by: list[list[Mapping[str, float]]] = []
    favs: list[int] = []
    for dn in names:
        for y in years:
            if (dn, y) not in pred:
                continue
            cs = [o for c, o in rows if c.design == dn and c.year == y]
            if len(cs) != len(PHIS):
                continue
            p = pred[(dn, y)]
            fav = 1 if p["era_t"] > 0 else -1
            dy.append({"design": dn, "year": y, **p, **es.label_design_year(cs, fav)})
            cs_by.append(cs)
            favs.append(fav)
    lab = [bool(r["dangerous"]) for r in dy]
    p1 = [float(r["P1"]) for r in dy]  # type: ignore[arg-type]
    fl = flags(dy)
    a = es.auc(p1, lab)
    groups = [str(r["design"]) if cluster else f"{r['design']}{r['year']}" for r in dy]
    if 0 < sum(lab) < len(lab):
        se, _, skipped = es.cluster_boot(groups, {"P1": p1}, lab)
        boot_se = se["P1"]
    else:
        boot_se, skipped = float("nan"), 0
    rng = np.random.default_rng(MC_SEED)
    mc_auc, mc_m1, mc_m2, mc_nd = [], [], [], []
    for _ in range(N_MC):
        lb = mc_labels(cs_by, favs, rng)
        mc_auc.append(es.auc(p1, lb))
        mc_m1.append(sum(g and not f for f, g in zip(fl["R1"], lb, strict=True)))
        mc_m2.append(sum(g and not f for f, g in zip(fl["R2"], lb, strict=True)))
        mc_nd.append(sum(lb))
    ma = np.asarray(mc_auc)
    ma = ma[~np.isnan(ma)]
    return {
        "design_years": dy,
        "n_dangerous": sum(lab),
        "n_dang_other_only": sum(bool(r["dang_other"]) and not r["dang_fav"] for r in dy),
        "n_borderline": sum(bool(r["borderline"]) for r in dy),
        "auc": a,
        "auc_boot_se": boot_se,
        "boot_skipped": skipped,
        "auc_mc_se": float(ma.std(ddof=1)) if len(ma) > 1 else float("nan"),
        "mc_dangerous_mean": float(np.mean(mc_nd)),
        "mc_r1_miss_mean": float(np.mean(mc_m1)),
        "mc_r1_miss_sd": float(np.std(mc_m1, ddof=1)),
        "mc_r2_miss_mean": float(np.mean(mc_m2)),
        "mc_r2_miss_sd": float(np.std(mc_m2, ddof=1)),
        "R1": score_rule(fl["R1"], dy),
        "R2": score_rule(fl["R2"], dy),
        "thresholds": es.threshold_rows(p1, lab),
    }


def verdicts(res: Mapping[str, Mapping[str, object]]) -> dict[str, str]:
    out = {}
    for rule in ("R1", "R2"):
        out[rule] = read_rule({s: res[s][rule] for s in res})  # type: ignore[misc]
    fa = {
        rule: sum(int(res[s][rule]["false"]) for s in res)  # type: ignore[index]
        for rule in ("R1", "R2")
    }
    if out["R1"] == "holds" and out["R2"] == "holds":
        out["R2_proposed"] = "yes" if fa["R2"] <= 2 / 3 * fa["R1"] else "no (not cheap enough)"
    elif out["R1"] == "holds":
        out["R2_proposed"] = "dropped"
    else:
        out["R2_proposed"] = "no"
    b = res.get("B")
    if b is not None and int(b["n_dangerous"]) >= 3 and float(b["auc"]) < 0.75:  # type: ignore[call-overload]
        out["B_transfer"] = "screen does not transfer to pre-1939 designs"
    else:
        out["B_transfer"] = "-"
    return out


# --- run ---

_DA: dict[str, sp.Design] = {}
_DB: dict[str, a1.Design] = {}


def _work(c: Cell) -> tuple[Cell, dict[str, float], float]:  # pragma: no cover
    t0 = time.time()
    o = run_cell_b(_DB[c.design], c) if c.set == "B" else run_cell_a(_DA[c.design], c)
    return c, o, time.time() - t0


def main(arg: str, workers: int = 2, sims: int = N_SIMS) -> None:  # pragma: no cover
    import multiprocessing as mp

    da = sp.designs()
    db, _, _ = a1.designs()
    assert [len(d.true.t) for d in db] == [37, 46], [len(d.true.t) for d in db]
    pa = {(d.name, y): es.predictors(d, y) for d in da for y in YEARS_A}
    pb: dict[tuple[str, int], dict[str, float]] = {}
    dropped = []
    for d in db:
        for y in YEARS_B:
            p = predictors_b(d, y)
            if p["rows_before"] < MIN_SIDE or p["rows_after"] < MIN_SIDE:
                dropped.append(f"{d.name} {y}")
                continue
            pb[(d.name, y)] = p
    for (dn, y), p in {**pa, **pb}.items():
        print(f"{dn} {y}: era t {p['era_t']:+.2f} rank {p['rank_cal']:.0f}")
    print("dropped:", dropped)
    if arg == "check":
        return
    _DA.update({d.name: d for d in da})
    _DB.update({d.name: d for d in db})
    todo = [Cell("B", dn, phi, y, STEP_B, sims) for (dn, y) in pb for phi in PHIS]
    for s in ("A2", "A1"):
        todo += [
            Cell(s, d.name, phi, y, STEPS_A[s], sims) for d in da for y in YEARS_A for phi in PHIS
        ]
    if arg == "time":
        for c in (todo[0], todo[-1]):
            c2 = Cell(c.set, c.design, 0.95, c.year, c.step, 100)
            t0 = time.time()
            _work(c2)
            print(f"{c.set} 100 draws: {time.time() - t0:.1f}s")
        return
    got: dict[Cell, dict[str, float]] = {}
    part = RESULTS / "era-oos-1.partial.json"
    with mp.get_context("fork").Pool(workers) as pool:
        for c, o, dt in pool.imap_unordered(_work, todo):
            got[c] = o
            print(f"{c.set} {c.design} {c.year} {c.phi:.2f}: ({dt:.0f}s, {len(got)}/{len(todo)})",
                  flush=True)  # fmt: skip
            if len(got) % 24 == 0:
                part.write_text(json.dumps([{**c.__dict__, **o} for c, o in got.items()]))
    rows = [(c, got[c]) for c in todo]
    finish(rows, pa, pb, dropped, [d.name for d in da], [d.name for d in db])
    part.unlink(missing_ok=True)


def finish(
    rows: Sequence[tuple[Cell, Mapping[str, float]]],
    pa: Mapping[tuple[str, int], Mapping[str, float]],
    pb: Mapping[tuple[str, int], Mapping[str, float]],
    dropped: Sequence[str],
    na: Sequence[str],
    nb: Sequence[str],
) -> None:  # pragma: no cover
    res: dict[str, dict[str, object]] = {}
    for s in SETS:
        sub = [(c, o) for c, o in rows if c.set == s]
        if not sub:
            continue
        if s == "B":
            res[s] = assess_set(sub, pb, nb, YEARS_B, cluster=False)
        else:
            res[s] = assess_set(sub, pa, na, YEARS_A, cluster=True)
    v = verdicts(res)
    (RESULTS / "era-oos-1.json").write_text(
        json.dumps(
            {
                "dropped": list(dropped),
                "verdicts": v,
                "sets": {s: {k: x for k, x in r.items()} for s, r in res.items()},
                "cells": [a1._clean({**c.__dict__, **o}) for c, o in rows],
            },
            indent=1,
            default=str,
        )
    )
    text = report(res, v, dropped, int(rows[0][1]["n"]))
    (RESULTS / "era-oos-1.md").write_text(text)
    print(text)


def report(
    res: Mapping[str, Mapping[str, object]], v: Mapping[str, str], dropped: Sequence[str], n: int
) -> str:  # pragma: no cover - formatting only
    lines = [
        "# era-oos-1: out-of-sample check of the |era-dummy t| >= 1.0 screen",
        "",
        "Card `research/cards/era-oos-1.md`; code `research/lib/eraoos1.py`. JST R6 (CC BY-NC-SA "
        f"4.0): statistics only. Synthetic AR(1) doses, NONE only, {n:,} nulls per cell (MC SE "
        f"{a1.se(LINE, n):.1f} at 7.3%). A1 / A2: five post-1950 designs, +0.75 / +1.0 AR-SD step, "
        "Y 1960-2005; B: O68 / O69 (pre-1939), +1.5 AR-SD step, Y 1895-1930. "
        f"Dropped design-years (< {MIN_SIDE} rows on a side): {', '.join(dropped) or 'none'}.",
        "",
        "## Scores",
        "",
        "| Set | design-years | dangerous (other side only) | borderline | AUC P1 | MC SE | "
        "boot SE | R1 flagged / caught / missed (b) / false | R2 flagged / caught / missed (b) / "
        "false |",
        "|---|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for s, r in res.items():
        r1, r2 = r["R1"], r["R2"]
        assert isinstance(r1, dict) and isinstance(r2, dict)
        lines.append(
            f"| {s} | {r1['n']} | {r['n_dangerous']} ({r['n_dang_other_only']}) | "
            f"{r['n_borderline']} | {r['auc']:.3f} | {r['auc_mc_se']:.3f} | "
            f"{r['auc_boot_se']:.3f} | {r1['flagged']} / {r1['caught']} / {r1['missed']} "
            f"({r1['missed_borderline']}) / {r1['false']} | {r2['flagged']} / {r2['caught']} / "
            f"{r2['missed']} ({r2['missed_borderline']}) / {r2['false']} |"
        )
    lines += [
        "",
        "MC (label noise, 400 re-draws): mean dangerous / R1 misses (SD) / R2 misses (SD):",
        "",
    ]
    for s, r in res.items():
        lines.append(
            f"- {s}: {r['mc_dangerous_mean']:.1f} / {r['mc_r1_miss_mean']:.2f} "
            f"({r['mc_r1_miss_sd']:.2f}) / {r['mc_r2_miss_mean']:.2f} ({r['mc_r2_miss_sd']:.2f})"
        )
    lines += ["", "Misses:", ""]
    for s, r in res.items():
        for rule in ("R1", "R2"):
            sc = r[rule]
            assert isinstance(sc, dict)
            lines.append(
                f"- {s} {rule}: {', '.join(sc['misses']) or 'none'} (max severity "
                f"{sc['max_miss_severity']:.1f})"
            )
    for s, r in res.items():
        dy = r["design_years"]
        assert isinstance(dy, list)
        lines += [
            "",
            f"## {s}: design-years sorted by |era-dummy t|",
            "",
            "| Design | Y | era t | cal rank | B / SQ over fav | severity | 2nd | over other | "
            "dangerous | R1 | R2 |",
            "|---|---:|---:|---:|---|---:|---:|---|---|---|---|",
        ]
        for x in sorted(dy, key=lambda x: -float(x["P1"])):
            r1 = float(x["P1"]) >= R1_T
            r2 = r1 and float(x["rank_cal"]) <= R2_RANK
            lines.append(
                f"| {x['design']} | {x['year']} | {x['era_t']:+.2f} | {x['rank_cal']:.0f} | "
                f"{x['over_fav_B']} / {x['over_fav_SQ']} | {x['severity']:.1f} | "
                f"{x['second']:.1f}{' (b)' if x['borderline'] else ''} | "
                f"{x['over_other_B']} / {x['over_other_SQ']} | "
                f"{'yes' if x['dangerous'] else 'no'} | {'flag' if r1 else '-'} | "
                f"{'flag' if r2 else '-'} |"
            )
        thr = r["thresholds"]
        assert isinstance(thr, list)
        lines += [
            "",
            "| abs era t >= | flagged | caught | missed | false |",
            "|---:|---:|---:|---:|---:|",
        ]
        for t in thr:
            lines.append(
                f"| {t['th']:.2f} | {t['flagged']} | {t['caught']} | {t['missed']} | {t['false']} |"
            )
    lines += [
        "",
        "## Reading rule (card)",
        "",
        f"- **R1 (abs era-dummy t >= 1.0): {v['R1']}**",
        f"- **R2 (R1 and calendar rank <= 12): {v['R2']}**; R2 proposed: {v['R2_proposed']}",
        f"- Set B transfer: {v['B_transfer']}",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":  # pragma: no cover
    main(
        sys.argv[1] if len(sys.argv) > 1 else "check",
        sims=int(sys.argv[2]) if len(sys.argv) > 2 else N_SIMS,
    )
