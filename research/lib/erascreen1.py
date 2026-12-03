"""Lane era-screen-1 (card research/cards/era-screen-1.md, pushed before any number).

The era-dummy screen as a curve: a +1.5 AR-SD synthetic dose step at break years 1960, 1965,
..., 2005 on size-post1950-1's five post-1950 JST world designs (O62, O65, O71, X71eb, X71bb),
NONE only (the gates' fits as they are). Per design-year: is the step dangerous (B or SQ over
7.3% in at least two phi cells, either side), and how well do outcome-only predictors (P1
|era-dummy t|, P2 |raw shift|, P3 standardized step, P4 calendar margin) predict it (AUC with
a cluster bootstrap over designs, threshold table).

Seeds are era-break-1's step-cell seeds, so Y = 1980 reproduces its NONE rows.

    uv run python -I research/lib/erascreen1.py check   # designs and predictors
    uv run python -I research/lib/erascreen1.py sim     # all cells -> results/era-screen-1.md

Imports `erabreak1`, `sizepost1950`, `annualsize1`; statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import annualsize1 as a1  # noqa: E402
import erabreak1 as eb  # noqa: E402
import sizepost1950 as sp  # noqa: E402

RESULTS = HERE.parent / "results"
YEARS = tuple(range(1960, 2006, 5))
RULES = ("T", "F", "I", "B", "SQ")
LINE = sp.LINE  # 7.3
N_NULL = 2000
SCREEN = 1.5
THRESHOLDS = tuple(0.5 + 0.25 * i for i in range(11))  # 0.50 .. 3.00
N_BOOT = 2000
BOOT_SEED = 6060
PREDICTORS = ("P1", "P2", "P3", "P4")
P_NAMES = {
    "P1": "abs era-dummy t",
    "P2": "abs raw shift (SD)",
    "P3": "standardized step",
    "P4": "calendar margin",
}


# --- simulation (NONE only) ---


def draw_none(
    d: sp.Design, x: np.ndarray, x0: int, rng: np.random.Generator
) -> dict[str, np.ndarray]:
    """`erabreak1.draw_stats_modes` for NONE only, with the same single random call (one IAAFT
    batch of the raw doses over the design's IAAFT span), so the stream matches."""
    s = x.shape[1]
    span = np.arange(d.gate[0], d.gate[1] + 1)
    xs = x[span - x0]
    isp = np.arange(d.iaaft[0], d.iaaft[1] + 1)
    sur = a1.iaaft_batch(rng, x[isp - x0])
    return {
        "t0": sp.t_stats(d.true, x, x0, d.lags),
        "tf": np.column_stack([sp.t_stats(r, x, x0, d.lags) for r in d.cal]),
        "ti": sp.t_stats(d.true, sur, d.iaaft[0], d.lags).reshape(s, a1.N_SURR),
        "acf": a1.acf1_rows(xs),
    }


def run_cell(d: sp.Design, c: eb.Cell, batch: int = 100) -> dict[str, float]:
    """Keys '<rule>_<sign>' and 'T2' (%), 'n'."""
    x0 = d.gate[0] - sp.MAXK
    years = np.arange(x0, d.gate[1] + 1)
    rng = np.random.default_rng(eb.seed(d, c))
    acc: dict[str, list[np.ndarray]] = {}
    done = 0
    while done < c.sims:
        s = min(batch, c.sims - done)
        x = eb.ar1_step_year(rng, years, s, c.phi, eb.STEP, c.year)
        st = draw_none(d, x, x0, rng)
        for sg in (-1, 1):
            for k, v in a1.rule_rates(st, sg).items():
                acc.setdefault(f"{k}_{sg:+d}", []).append(v)
        acc.setdefault("T2", []).append(np.abs(st["t0"]) >= 2)
        done += s
    out: dict[str, float] = {"n": float(c.sims)}
    for k, v in acc.items():
        out[k] = float(100 * np.concatenate(v).mean())
    return out


def cells(ds: Sequence[sp.Design], sims: int = N_NULL) -> list[eb.Cell]:
    return [eb.Cell(d.name, phi, y, 0.0, sims) for d in ds for y in YEARS for phi in sp.PHIS]


# --- outcome-only predictors ---


def dummy_col(x0: int, x1: int, year: int) -> np.ndarray:
    return (np.arange(x0, x1 + 1) >= year).astype(float)[:, None]


def std_step(r: a1.Rows, year: int) -> float:
    """|OLS coefficient on 1[dose year >= year]| (with r's controls) / SD of the residuals."""
    g = (r.t >= year).astype(float)
    q, _ = np.linalg.qr(r.z)
    gt = g - q @ (q.T @ g)
    yt = r.y - q @ (q.T @ r.y)
    b = float(gt @ yt / (gt @ gt))
    e = yt - gt * b
    dof = len(r.y) - r.z.shape[1] - 1
    return abs(b) / float(np.sqrt(e @ e / dof))


def calendar_t(d: sp.Design, year: int) -> np.ndarray:
    """Era-dummy t of each earlier-dose calendar (its own rows, dummy 1[its dose year >= year]);
    0 where either side has fewer than 2 rows (a constant or one-row dummy)."""
    x0 = d.gate[0] - sp.MAXK
    x = dummy_col(x0, d.gate[1], year)
    out = []
    for r in d.cal:
        g = r.t >= year
        if g.sum() < 2 or (~g).sum() < 2:
            out.append(0.0)
        else:
            out.append(float(sp.t_stats(r, x, x0, d.lags)[0]))
    return np.array(out)


def calendar_margin(t0: float, tcal: np.ndarray) -> float:
    """Favoured-signed t0 minus the second-largest favoured-signed calendar t: a pure step dose
    ranks <= 2 of 41 on the earlier-dose rule iff this is > 0."""
    s = 1.0 if t0 > 0 else -1.0
    v = np.sort(s * tcal)[::-1]
    return float(s * t0 - v[1])


def predictors(d: sp.Design, year: int) -> dict[str, float]:
    y = d.true.y
    post = d.true.t >= year
    t0 = sp.era_dummy_t(d, year)
    tcal = calendar_t(d, year)
    return {
        "era_t": t0,
        "shift": float((y[post].mean() - y[~post].mean()) / y.std(ddof=1)),
        "P1": abs(t0),
        "P2": abs(float((y[post].mean() - y[~post].mean()) / y.std(ddof=1))),
        "P3": std_step(d.true, year),
        "P4": calendar_margin(t0, tcal),
        "rows_after": float(post.sum()),
        "rank_cal": float(1 + np.sum((1 if t0 > 0 else -1) * tcal >= abs(t0))),
    }


# --- scoring ---


def auc(score: Sequence[float], label: Sequence[bool]) -> float:
    """P(score of a random positive > a random negative), ties 1/2; NaN if a class is empty."""
    s = np.asarray(score, float)
    lab = np.asarray(label, bool)
    pos, neg = s[lab], s[~lab]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    gt = (pos[:, None] > neg[None, :]).sum()
    eq = (pos[:, None] == neg[None, :]).sum()
    return float((gt + 0.5 * eq) / (len(pos) * len(neg)))


def cluster_boot(
    groups: Sequence[str],
    scores: Mapping[str, Sequence[float]],
    label: Sequence[bool],
    n_boot: int = N_BOOT,
    seed: int = BOOT_SEED,
) -> tuple[dict[str, float], dict[str, float], int]:
    """Cluster bootstrap (resample groups with replacement): SE of each AUC and of each AUC
    minus the first predictor's; the number of resamples skipped (one class empty)."""
    g = np.asarray(groups)
    names = list(dict.fromkeys(groups))
    lab = np.asarray(label, bool)
    keys = list(scores)
    rng = np.random.default_rng(seed)
    draws: dict[str, list[float]] = {k: [] for k in keys}
    skipped = 0
    for _ in range(n_boot):
        pick = rng.integers(0, len(names), len(names))
        idx = np.concatenate([np.flatnonzero(g == names[i]) for i in pick])
        if lab[idx].all() or not lab[idx].any():
            skipped += 1
            continue
        for k in keys:
            draws[k].append(auc(np.asarray(scores[k], float)[idx], lab[idx]))
    se = {k: float(np.std(v, ddof=1)) for k, v in draws.items()}
    base = np.asarray(draws[keys[0]])
    dse = {k: float(np.std(np.asarray(v) - base, ddof=1)) for k, v in draws.items()}
    return se, dse, skipped


def threshold_rows(score: Sequence[float], label: Sequence[bool]) -> list[dict[str, float]]:
    s = np.asarray(score, float)
    lab = np.asarray(label, bool)
    out = []
    for th in THRESHOLDS:
        f = s >= th
        out.append(
            {
                "th": th,
                "flagged": int(f.sum()),
                "caught": int((f & lab).sum()),
                "missed": int((~f & lab).sum()),
                "false": int((f & ~lab).sum()),
                "spec": float((~f & ~lab).sum() / max(1, (~lab).sum())),
            }
        )
    return out


def t_star(rows: Sequence[Mapping[str, float]]) -> float | None:
    ok = [r["th"] for r in rows if r["missed"] == 0]
    return max(ok) if ok else None


def label_design_year(cs: Sequence[Mapping[str, float]], fav: int) -> dict[str, object]:
    """era-break-1's rule on one design-year's six phi cells."""
    info: dict[str, object] = {}
    for side, s in (("fav", fav), ("other", -fav)):
        for r in ("B", "SQ"):
            v = [o[f"{r}_{s:+d}"] for o in cs]
            info[f"over_{side}_{r}"] = sum(x > LINE for x in v)
            info[f"max_{side}_{r}"] = max(v)
    worst = sorted((max(o[f"B_{fav:+d}"], o[f"SQ_{fav:+d}"]) for o in cs), reverse=True)
    n = cs[0]["n"]
    info["severity"] = worst[0]
    info["second"] = worst[1]
    info["borderline"] = abs(worst[1] - LINE) <= a1.se(LINE, n)
    info["dang_fav"] = info["over_fav_B"] >= 2 or info["over_fav_SQ"] >= 2  # type: ignore[operator]
    info["dang_other"] = info["over_other_B"] >= 2 or info["over_other_SQ"] >= 2  # type: ignore[operator]
    info["dangerous"] = bool(info["dang_fav"] or info["dang_other"])
    return info


# --- run ---

_DS: dict[str, sp.Design] = {}


def _work(c: eb.Cell) -> tuple[eb.Cell, dict[str, float], float]:  # pragma: no cover
    t0 = time.time()
    return c, run_cell(_DS[c.design], c), time.time() - t0


def reproduce(rows: Sequence[tuple[eb.Cell, Mapping[str, float]]]) -> list[str]:  # pragma: no cover
    old = json.loads((RESULTS / "era-break-1.json").read_text())["cells"]
    ref = {
        (o["design"], round(float(o["phi"]), 2)): o
        for o in old
        if o["year"] == 1980 and float(o["size"]) == 0.0
    }
    bad = []
    for c, o in rows:
        if c.year != 1980:
            continue
        r = ref[(c.design, round(c.phi, 2))]
        for k in [f"{rule}_{sg:+d}" for rule in RULES for sg in (-1, 1)] + ["T2"]:
            if r[f"none:{k}"] != o[k]:
                bad.append(f"{c.design} phi {c.phi:.2f} {k}: {r[f'none:{k}']} vs {o[k]}")
    return bad


def main(arg: str, workers: int = 2, sims: int = N_NULL) -> None:  # pragma: no cover
    import multiprocessing as mp

    ds = sp.designs()
    pred = {(d.name, y): predictors(d, y) for d in ds for y in YEARS}
    for (dn, y), p in pred.items():
        print(
            f"{dn} {y}: era t {p['era_t']:+.2f} shift {p['shift']:+.2f} P3 {p['P3']:.2f} "
            f"P4 {p['P4']:+.2f} rank {p['rank_cal']:.0f} after {p['rows_after']:.0f}"
        )
    if arg == "check":
        return
    _DS.update({d.name: d for d in ds})
    todo = cells(ds, sims)
    if arg == "time":
        t0 = time.time()
        run_cell(_DS[todo[0].design], eb.Cell(todo[0].design, 0.95, 1960, 0.0, 200))
        print(f"200 draws: {time.time() - t0:.1f}s")
        return
    got: dict[int, tuple[eb.Cell, dict[str, float]]] = {}
    with mp.get_context("fork").Pool(workers) as pool:
        for c, o, dt in pool.imap_unordered(_work, todo):
            got[todo.index(c)] = (c, o)
            print(
                f"{c.design} {c.year} {c.phi:.2f}: ({dt:.0f}s, {len(got)}/{len(todo)})", flush=True
            )
    rows = [got[i] for i in range(len(todo))]
    repro = reproduce(rows) if sims == eb.N_NULL else ["not checked: draws differ"]
    (RESULTS / "era-screen-1.json").write_text(
        json.dumps(
            {
                "predictors": {f"{dn}:{y}": p for (dn, y), p in pred.items()},
                "reproduction_mismatches": repro,
                "cells": [a1._clean({**c.__dict__, **o}) for c, o in rows],
            },
            indent=1,
        )
    )
    text = report(rows, pred, repro, [d.name for d in ds])
    (RESULTS / "era-screen-1.md").write_text(text)
    print(text)


def assess(
    rows: Sequence[tuple[eb.Cell, Mapping[str, float]]],
    pred: Mapping[tuple[str, int], Mapping[str, float]],
    names: Sequence[str],
) -> dict[str, object]:
    dy: list[dict[str, object]] = []
    for dn in names:
        for y in YEARS:
            cs = [o for c, o in rows if c.design == dn and c.year == y]
            p = pred[(dn, y)]
            fav = 1 if p["era_t"] > 0 else -1
            dy.append({"design": dn, "year": y, **p, **label_design_year(cs, fav)})
    lab = [bool(r["dangerous"]) for r in dy]
    groups = [str(r["design"]) for r in dy]
    scores = {k: [float(r[k]) for r in dy] for k in PREDICTORS}  # type: ignore[arg-type]
    aucs = {k: auc(v, lab) for k, v in scores.items()}
    se, dse, skipped = cluster_boot(groups, scores, lab)
    thr = threshold_rows(scores["P1"], lab)
    ts = t_star(thr)
    # cell level: favoured-side max(B, SQ) > LINE
    cl_s, cl_l = [], []
    for c, o in rows:
        p = pred[(c.design, c.year)]
        fav = 1 if p["era_t"] > 0 else -1
        cl_s.append(p["P1"])
        cl_l.append(max(o[f"B_{fav:+d}"], o[f"SQ_{fav:+d}"]) > LINE)
    p5 = [float(r["P1"]) >= SCREEN and float(r["P4"]) > 0 for r in dy]  # type: ignore[arg-type]
    p15 = [float(r["P1"]) >= SCREEN for r in dy]  # type: ignore[arg-type]

    def hits(flag: Sequence[bool]) -> dict[str, int]:
        return {
            "right": sum(f == g for f, g in zip(flag, lab, strict=True)),
            "missed": sum(g and not f for f, g in zip(flag, lab, strict=True)),
            "false": sum(f and not g for f, g in zip(flag, lab, strict=True)),
        }

    a = aucs["P1"]
    in_band = ts is not None and 1.25 <= ts <= 1.75
    if a < 0.70:
        verdict = "no usable screen"
    elif a < 0.85:
        verdict = "weak screen"
    elif in_band:
        verdict = "1.5 confirmed"
    else:
        verdict = f"screen holds, threshold moves to {ts}"
    beats = {
        k: (
            "beats P1"
            if aucs[k] - a > 2 * dse[k]
            else ("worse" if a - aucs[k] > 2 * dse[k] else "ties")
        )
        for k in PREDICTORS[1:]
    }
    return {
        "design_years": dy,
        "n_dangerous": sum(lab),
        "n_dang_fav": sum(bool(r["dang_fav"]) for r in dy),
        "n_dang_other": sum(bool(r["dang_other"]) for r in dy),
        "n_borderline": sum(bool(r["borderline"]) for r in dy),
        "auc": aucs,
        "auc_se": se,
        "diff_se": dse,
        "boot_skipped": skipped,
        "thresholds": thr,
        "t_star": ts,
        "cell_thresholds": threshold_rows(cl_s, cl_l),
        "cell_auc": auc(cl_s, cl_l),
        "n_cells_over": sum(cl_l),
        "screen15": hits(p15),
        "p5": hits(p5),
        "beats": beats,
        "verdict": verdict,
    }


def report(
    rows: Sequence[tuple[eb.Cell, Mapping[str, float]]],
    pred: Mapping[tuple[str, int], Mapping[str, float]],
    repro: Sequence[str],
    names: Sequence[str],
) -> str:  # pragma: no cover - formatting only
    res = assess(rows, pred, names)
    n = rows[0][1]["n"]
    dy = res["design_years"]
    assert isinstance(dy, list)
    lines = [
        "# era-screen-1: the era-dummy screen as a curve, break years 1960-2005, NONE",
        "",
        "Card `research/cards/era-screen-1.md`; code `research/lib/erascreen1.py`. JST R6 (CC "
        "BY-NC-SA 4.0): statistics only. Synthetic AR(1) doses (+1.5 AR-SD step at dose years "
        f">= Y) against the real outcome designs of size-post1950-1; {int(n):,} nulls per cell "
        f"(MC SE {a1.se(LINE, n):.1f} at 7.3%).",
        "",
        "## Code check: Y = 1980 vs era-break-1's NONE rows",
        "",
        (
            "**Passed**: every T, E, I, B, SQ rate (both signs) and |t| >= 2 at 1980 equals "
            "era-break-1's NONE row exactly."
            if not repro
            else "**FAILED or not run**:\n\n" + "\n".join(f"- {b}" for b in repro[:20])
        ),
        "",
        "## Design-years sorted by |era-dummy t| (P1)",
        "",
        "Severity = max over phi of max(B, SQ) on the favoured side (sign of the era-dummy t). "
        "Over = phi cells over 7.3% (B / SQ). Dangerous = over in >= 2 cells, either side.",
        "",
        "| Design | Y | era-dummy t | raw shift | P3 | P4 | cal rank | B / SQ over fav | "
        "severity | 2nd | B / SQ over other | max other | dangerous |",
        "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---:|---|",
    ]
    for r in sorted(dy, key=lambda r: -float(r["P1"])):
        lines.append(
            f"| {r['design']} | {r['year']} | {r['era_t']:+.2f} | {r['shift']:+.2f} | "
            f"{r['P3']:.2f} | {r['P4']:+.2f} | {r['rank_cal']:.0f} | {r['over_fav_B']} / "
            f"{r['over_fav_SQ']} | {r['severity']:.1f} | {r['second']:.1f}"
            f"{' (b)' if r['borderline'] else ''} | {r['over_other_B']} / {r['over_other_SQ']} | "
            f"{max(r['max_other_B'], r['max_other_SQ']):.1f} | "
            f"{'fav' if r['dang_fav'] else ''}{' other' if r['dang_other'] else ''}"
            f"{'' if r['dangerous'] else 'no'} |"
        )
    aucs, se, dse = res["auc"], res["auc_se"], res["diff_se"]
    assert isinstance(aucs, dict) and isinstance(se, dict) and isinstance(dse, dict)
    beats = res["beats"]
    assert isinstance(beats, dict)
    lines += [
        "",
        f"Dangerous: {res['n_dangerous']} of 50 (favoured side {res['n_dang_fav']}, other side "
        f"{res['n_dang_other']}); borderline labels (2nd-worst cell within 1 MC SE of 7.3%): "
        f"{res['n_borderline']}.",
        "",
        "## AUC (50 design-years; cluster bootstrap over the 5 designs, "
        f"{N_BOOT} resamples, {res['boot_skipped']} skipped)",
        "",
        "| Predictor | AUC | SE | minus P1 | SE of difference | vs P1 |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for k in PREDICTORS:
        lines.append(
            f"| {k} {P_NAMES[k]} | {aucs[k]:.3f} | {se[k]:.3f} | {aucs[k] - aucs['P1']:+.3f} | "
            f"{dse[k]:.3f} | {beats.get(k, '-')} |"
        )
    lines += [
        "",
        "## Threshold table, P1 (design-years)",
        "",
        "| abs era t >= | flagged | dangerous caught | missed | false alarms | specificity |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for t in res["thresholds"]:  # type: ignore[attr-defined]
        lines.append(
            f"| {t['th']:.2f} | {t['flagged']} | {t['caught']} | {t['missed']} | {t['false']} | "
            f"{t['spec']:.2f} |"
        )
    lines += [
        "",
        f"Cell level (300 cells, favoured-side max(B, SQ) > 7.3%: {res['n_cells_over']} cells; "
        f"AUC of P1 {res['cell_auc']:.3f}):",
        "",
        "| abs era t >= | flagged | over caught | missed | false | specificity |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for t in res["cell_thresholds"]:  # type: ignore[attr-defined]
        lines.append(
            f"| {t['th']:.2f} | {t['flagged']} | {t['caught']} | {t['missed']} | {t['false']} | "
            f"{t['spec']:.2f} |"
        )
    s15, p5 = res["screen15"], res["p5"]
    assert isinstance(s15, dict) and isinstance(p5, dict)
    bins = [(0, 1), (1, 1.5), (1.5, 2), (2, 3), (3, 99)]
    lines += ["", "## Share dangerous by P1 bin", "", "| P1 bin | design-years | dangerous |",
              "|---|---:|---:|"]  # fmt: skip
    for lo, hi in bins:
        sel = [r for r in dy if lo <= float(r["P1"]) < hi]
        lines.append(f"| {lo}-{hi if hi < 99 else 'up'} | {len(sel)} | "
                     f"{sum(bool(r['dangerous']) for r in sel)} |")  # fmt: skip
    lines += [
        "",
        "## Reading rule (card)",
        "",
        f"- t* (largest P1 threshold with no dangerous design-year missed): {res['t_star']}.",
        f"- 1.5 screen: {s15['right']} of 50 right, {s15['missed']} missed, {s15['false']} false "
        "alarms.",
        f"- P5 (P1 >= 1.5 and P4 > 0): {p5['right']} of 50 right, {p5['missed']} missed, "
        f"{p5['false']} false alarms.",
        f"- Alternatives vs P1: {', '.join(f'{k} {v}' for k, v in beats.items())}.",
        f"- **Verdict: {res['verdict']}** (AUC P1 {aucs['P1']:.3f}).",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":  # pragma: no cover
    main(
        sys.argv[1] if len(sys.argv) > 1 else "check",
        sims=int(sys.argv[2]) if len(sys.argv) > 2 else N_NULL,
    )
