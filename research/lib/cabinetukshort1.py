# ruff: noqa: E501  (long table rows)
"""cabinet-uk-short-1 step 1: dose-only R1 power of design A1 (W41 re-test) on the untouched leg.

Card: research/cards/cabinet-uk-short-1.md (pushed before any number). STEP 1 ONLY: no share
return, no short rate and no statistic involving the outcome is read or computed here; the Bank of
England workbook is not opened, and no cached file is read (the dose is #607's transcribed event
list in `cabinetuklong1`). A1 = #607's event month, held in month m+2 only; outcome months
1721-01 .. 1920-12 and 1960-01 .. 1975-12. Power comes from `shortrateuklong1.guard_power`
(unchanged engine) on the true dose grid, synthetic outcomes only, four cells x four seeds, twice:
(A) the engine's 500-draw ratio probe, (B) the 50,000-draw seed-stable probe (#614). Both bind.

    uv run python -I research/lib/p8audit.py research/lib/cabinetukshort1.py
        -> research/results/cabinet-uk-short-1-step1.md and .json (3 processes at most)
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import longdatashorthold1 as lds  # noqa: E402
import powercalib1 as pc  # noqa: E402
import shortrateuklong1 as sr  # noqa: E402

RESULTS = HERE.parents[0] / "results"
WORKERS = 3
DESIGN = "A1"
SEEDS = (1313, 9071, 5557, 2468)  # card: #612's two, its review's, 2468 as #616
NULL_DRAWS = 100_000
MARK = 0.70
EARLIER_BEST = {"W41": 0.105, "W41n": 0.027}  # power-floor-1, R1 lower readings at pooled IR 0.30
SHOWN_607 = 0.468  # cabinet-uk-long-1's step-1 figure (no gate ran): shown only
SHOWN_612 = {1313: 0.742, 9071: 0.762, 5557: 0.735}  # longdata-shorthold-1 and its review: shown
PROBE_DRAWS = 50_000  # card: run (B), the seed-stable probe of r1-persistence-map-1, binding
JSON_NAME = "cabinet-uk-short-1-step1.json"

Job = tuple[str, int, int, int, int]  # (design, cell index, null draws, seed, probe draws)


def jobs() -> list[Job]:
    return [
        (DESIGN, ci, NULL_DRAWS, seed, pd)
        for pd in (500, PROBE_DRAWS)
        for seed in SEEDS
        for ci in range(len(lds.MONTHLY_CELLS))
    ]


def _job(args: Job) -> tuple[Job, dict[str, Any]]:  # pragma: no cover - minutes of CPU
    design, ci, nd, seed, pd = args
    g, _ppy, lags, stale = lds.design_grid(design, "")
    cell = lds.MONTHLY_CELLS[ci]
    lds.cab.set_stale(stale if cell.get("stale") else None)
    try:
        r = sr.guard_power(g, 12, "market", lags, nd, cell, seed=seed,
                           probe_draws=pd, probe_seed=seed)  # fmt: skip
    finally:
        lds.cab.set_stale(None)
    return args, r


def verdict(power: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """One run: every seed's lower reading (lowest over cells and both readings at pooled IR
    0.30) >= 0.70 and the guard figure >= twice the earlier best."""
    per_seed = {s: lds.lowest_by(power, DESIGN, "", s) for s in SEEDS}
    guard = min(v["power"] for v in per_seed.values())
    best = max(EARLIER_BEST.values())
    every_seed = all(v["power"] >= MARK for v in per_seed.values())
    go = bool(every_seed and guard >= 2 * best)
    crit = max(r["null_crit"] for r in power if r["design"] == DESIGN)
    return {"per_seed": {str(k): v for k, v in per_seed.items()}, "guard": guard,
            "best_earlier": best, "twice_best": 2 * best, "every_seed_ok": every_seed,
            "go": go, "crit_own_max": crit, "shown_twice_607": 2 * SHOWN_607}  # fmt: skip


def binding(v500: Mapping[str, Any], vprobe: Mapping[str, Any]) -> dict[str, Any]:
    """Card: GO only if both runs pass (every seed >= 0.70 in each, twice the earlier best); the
    guard figure is the lowest over both runs."""
    return {"guard": min(v500["guard"], vprobe["guard"]), "guard_probe": vprobe["guard"],
            "guard_500": v500["guard"], "go": bool(v500["go"] and vprobe["go"]),
            "crit_own_max": max(v500["crit_own_max"], vprobe["crit_own_max"])}  # fmt: skip


def run(workers: int = WORKERS) -> dict[str, Any]:  # pragma: no cover - minutes of CPU
    from multiprocessing import get_context

    g, *_ = lds.design_grid(DESIGN, "")
    dm, _ = lds.cab.event_months()
    out: dict[str, Any] = {"z": sr.Z, "mechanisms": sr.MECHANISMS, "props": lds.acf_rows(g),
                           "event_months_leg_span": len(dm)}  # fmt: skip
    with get_context("spawn").Pool(workers) as pool:
        res = pool.map(_job, jobs(), chunksize=1)
    for pd, key in ((500, "run_500"), (PROBE_DRAWS, "run_probe")):
        pw = [{"design": a[0], "extra": "", "cell_index": a[1], "null_draws": a[2], "seed": a[3],
               "probe_draws": a[4], **r} for a, r in res if a[4] == pd]  # fmt: skip
        out[key] = {"probe_draws": pd, "power": pw, "verdict": verdict(pw)}
    out["binding"] = binding(out["run_500"]["verdict"], out["run_probe"]["verdict"])
    return out


def _run_md(r: Mapping[str, Any], title: str) -> list[str]:
    v = r["verdict"]
    L = [title, "",
         "| Seed | Cell | Years | Own crit | Ratio t / s | IR 0.15 (i) / (ii) | **IR 0.30 (i)** | **IR 0.30 (ii)** | IR 0.50 (i) / (ii) | analytic 0.30 |",
         "|---:|---|---:|---:|---|---|---:|---:|---|---:|"]  # fmt: skip
    for x in r["power"]:
        rd = {round(q["pooled_ir"], 2): q for q in x["readings"]}
        a, b, c = rd[0.15], rd[0.3], rd[0.5]
        L.append(f"| {x['seed']} | {x['cell']} | {x['years']:.1f} | {x['null_crit']:.3f} | {x['ratio_t']:.3f} / {x['ratio_s']:.3f} | "
                 f"{100 * a['t_power_crit']:.1f} / {100 * a['s_power_crit']:.1f} | {100 * b['t_power_crit']:.1f} | {100 * b['s_power_crit']:.1f} | "
                 f"{100 * c['t_power_crit']:.1f} / {100 * c['s_power_crit']:.1f} | {100 * sr.analytic(0.30, x['years'], x['null_crit']):.1f} |")  # fmt: skip
    L += ["", "Lower reading per seed (lowest at pooled IR 0.30 over the four cells and both readings):", "",
          "| Seed | Lower reading | Cell, reading | At least 0.70 |", "|---:|---:|---|---|"]  # fmt: skip
    for s, q in v["per_seed"].items():
        L.append(
            f"| {s} | {100 * q['power']:.1f} | {q['cell']}, {q['reading']} | {'yes' if q['power'] >= MARK else 'no'} |"
        )
    L += [
        "",
        f"Run guard figure: **{100 * v['guard']:.1f}%**; every seed at least 70%: **{'yes' if v['every_seed_ok'] else 'no'}**.",
    ]
    return L


def report_md(o: Mapping[str, Any]) -> str:
    p, b = o["props"], o["binding"]
    v5, vp = o["run_500"]["verdict"], o["run_probe"]["verdict"]
    L = ["# cabinet-uk-short-1 step 1: dose-only R1 power of design A1 (no outcome read)", "",
         f"Bar 0.10 / {o['mechanisms']} mechanisms, z {o['z']:.3f}. Code `research/lib/cabinetukshort1.py`; engine "
         "`shortrateuklong1.guard_power` (unchanged) through `longdatashorthold1`. Synthetic outcomes only. Power in %, "
         "at the design's own null critical value (100,000 null draws, 2,000 power draws); reading (i) mean t, "
         "(ii) direct annualised Sharpe. Run (A): the engine's 500-draw ratio probe; run (B): the 50,000-draw "
         "seed-stable probe seeded by the run seed (#614). Both bind (card).", "",
         f"Position P(t) = D(t-2) (event month held one month): rows {p['rows']}, {p['years']:.1f} years; non-zero rows "
         f"{100 * p['share_nonzero']:.2f}%; acf1 {p['acf1']:.3f}, acf2 {p['acf2']:.3f}, acf3 {p['acf3']:.3f}, acf12 {p['acf12']:.3f}. "
         f"Event months over the whole defined dose span (1716-01 .. 1920-12 and 1950-01 .. 1975-12, `cabinetuklong1.event_months`): {o['event_months_leg_span']}; of these 42 enter the leg's position (the other four, 1717-04, 1718-03, 1955-04, 1957-01, serve the placebo calendars only).", ""]  # fmt: skip
    L += _run_md(o["run_500"], "## Run (A): 500-draw ratio probe")
    L += [""] + _run_md(o["run_probe"], "## Run (B): 50,000-draw seed-stable probe (binding)")
    L += ["", "## Step-1 stop rule (card): the lower reading per seed, both runs", "",
          "| Seed | Run (A) 500 draws | Run (B) 50,000 draws | Lower | #612 (500 draws; shown) |", "|---:|---:|---:|---:|---:|"]  # fmt: skip
    for s in SEEDS:
        a, q = v5["per_seed"][str(s)]["power"], vp["per_seed"][str(s)]["power"]
        sh = f"{100 * SHOWN_612[s]:.1f}" if s in SHOWN_612 else "-"
        L.append(f"| {s} | {100 * a:.1f} | {100 * q:.1f} | **{100 * min(a, q):.1f}** | {sh} |")
    L += ["",
          f"- Guard figure (lowest over seeds and both runs): **{100 * b['guard']:.1f}%** (run (A) {100 * b['guard_500']:.1f}%, run (B) {100 * b['guard_probe']:.1f}%).",
          f"- Twice the earlier best (power-floor-1: W41 10.5%, W41n 2.7%): {100 * v5['twice_best']:.1f}%. Shown, never deciding: twice #607's step-1 figure = {100 * v5['shown_twice_607']:.1f}%.",
          f"- Own simulated null critical value for step 2 (largest over cells, seeds and both runs): **{b['crit_own_max']:.3f}**.",
          f"- **{'GO (every seed at least 0.70 in both runs): step 2 may run after a fresh review of the card' if b['go'] else 'STOP at step 1: W41 A1 stopped; no gate booked'}**. No outcome read."]  # fmt: skip
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ amendment A: the rank decides

SHIFTS = tuple(range(25, 104, 2))  # amendment A (2): k = 25, 27, ..., 103 (40 calendars, W41's)
RANK_NEED = 2  # pass needs rank <= 2 of 41
RANK_JSON = "cabinet-uk-short-1-step1-rank.json"


def calendar_grid(dm: Mapping[int, int], g: np.ndarray, k: int) -> np.ndarray:
    """Calendar k on the true grid's rows: D(t - 2 - k) (binary), NaN where the shifted dose month
    is undefined or the row is not a leg row (amendment A (2))."""
    lo = lds.cab.GRID[0]
    out = np.full_like(g, np.nan)
    for i in np.flatnonzero(np.isfinite(g[:, 0])):
        m = lo + int(i) - lds.cab.SKIP - k
        if lds.cab.dose_defined(m):
            out[i, 0] = 1.0 if dm.get(m, 0) > 0 else 0.0
    return out


def rank_pass(t: np.ndarray, shift_t: np.ndarray, crit: float) -> np.ndarray:
    """Amendment A (1), (3): t >= crit AND 1 + #calendars strictly above t <= 2 (ties and NaN
    calendars count in the true calendar's favour)."""
    return (t >= crit) & (pc.rank_pred(t, shift_t) <= RANK_NEED)


def rank_power(
    g: np.ndarray, cals: Sequence[np.ndarray], cell: Mapping[str, Any], seed: int,
    ratios: Mapping[int, tuple[float, float]], null_draws: int, draws: int = sr.DRAWS,
    lags: int = 12, batch: int = 50,
) -> dict[str, Any]:  # fmt: skip
    """`powercalib1.design_power` as `guard_power` calls it (same random order: noise scale, power
    draws, null draws), with the 40 calendars added to `calendars_bt` and the plants of both probe
    runs in one pass over the same noise. Returns, per run, both readings' power at the own null
    critical value alone (reproduces step 1) and with the rank condition (amendment A (4))."""
    effects, ppy = "market", 12
    x = np.asarray(g, dtype=float)
    mask = np.isfinite(x)
    tt, mm = x.shape
    rng = np.random.default_rng([seed, tt, mm])
    kw = sr._cell_kw(ppy, lags, effects, cell)
    pcell = pc.Cell("helper", kw["eg"], 0.0, kw["df"], kw["w_slow"], kw["phi_slow"])
    sig = pc.noise_sd(pc.synth_noise(rng, tt, mm, 100, pcell, ppy), mask, effects)
    runs = sorted(ratios)
    irs = [0.0]
    for pd in runs:
        rt, rs = ratios[pd]
        irs += [v / rt for v in sr.IRS_POOLED] + [v / rs for v in sr.IRS_POOLED]
    betas = [ir / np.sqrt(ppy) * sig for ir in irs]
    doses, masks = [np.where(mask, x, 0.0)[:, :, None]], [mask]
    for c in cals:
        mk = mask & np.isfinite(c)
        doses.append(np.where(mk, c, 0.0)[:, :, None])
        masks.append(mk)
    ts = []
    for start in range(0, draws, batch):
        s = min(batch, draws - start)
        e = pc.synth_noise(rng, tt, mm, s, pcell, ppy)
        ts.append(pc.calendars_bt(doses, masks, e, betas, effects, lags)[1])
    t_all = np.concatenate(ts, axis=1)
    tn = []
    for start in range(0, null_draws, batch):
        s = min(batch, null_draws - start)
        e = pc.synth_noise(rng, tt, mm, s, pcell, ppy)
        tn.append(pc.calendars_bt(doses[:1], masks[:1], e, [0.0], effects, lags)[1][0, :, 0])
    crit = float(np.quantile(np.concatenate(tn), 1 - 0.10 / pc.MECHANISMS))
    t0, sh0 = t_all[0, :, 0], t_all[0, :, 1:]
    out: dict[str, Any] = {"cell": cell["name"], "null_crit": crit, "years": float(mask.sum() / ppy),
                           "size_rank_at_crit": float(rank_pass(t0, sh0, crit).mean()),
                           "rank_le2_at_ir0": float((pc.rank_pred(t0, sh0) <= RANK_NEED).mean()), "runs": {}}  # fmt: skip
    n = len(sr.IRS_POOLED)
    for j, pd in enumerate(runs):
        base = 1 + j * 2 * n
        rd = []
        for q, ir in enumerate(sr.IRS_POOLED):
            a, b = base + q, base + n + q
            ta, tb = t_all[a, :, 0], t_all[b, :, 0]
            rd.append({"pooled_ir": ir,
                       "t_power_crit": float((ta >= crit).mean()), "s_power_crit": float((tb >= crit).mean()),
                       "t_power_rank": float(rank_pass(ta, t_all[a, :, 1:], crit).mean()),
                       "s_power_rank": float(rank_pass(tb, t_all[b, :, 1:], crit).mean())})  # fmt: skip
        out["runs"][str(pd)] = {"ratio_t": ratios[pd][0], "ratio_s": ratios[pd][1], "readings": rd}
    return out


RJob = tuple[int, int]  # (cell index, seed)


def rank_jobs() -> list[RJob]:
    return [(ci, seed) for seed in SEEDS for ci in range(len(lds.MONTHLY_CELLS))]


def _rank_job(args: RJob) -> tuple[RJob, dict[str, Any]]:  # pragma: no cover - minutes of CPU
    ci, seed = args
    g, _ppy, lags, stale = lds.design_grid(DESIGN, "")
    dm, _ = lds.cab.event_months()
    cals = [calendar_grid(dm, g, k) for k in SHIFTS]
    cell = lds.MONTHLY_CELLS[ci]
    lds.cab.set_stale(stale if cell.get("stale") else None)
    try:
        ratios = {
            pd: sr.probe_ratios(g, 12, lags, "market", cell, pd, seed) for pd in (500, PROBE_DRAWS)
        }
        r = rank_power(g, cals, cell, seed, ratios, NULL_DRAWS, lags=lags)
    finally:
        lds.cab.set_stale(None)
    return args, r


def rank_lowest(
    rows: Sequence[Mapping[str, Any]], seed: int, pd: int, key: str = "rank"
) -> dict[str, Any]:
    best: dict[str, Any] = {"power": 2.0}
    for r in rows:
        if r["seed"] != seed:
            continue
        for x in r["runs"][str(pd)]["readings"]:
            if abs(x["pooled_ir"] - 0.30) > 1e-12:
                continue
            for k, lab in ((f"t_power_{key}", "mean-t"), (f"s_power_{key}", "direct-Sharpe")):
                if x[k] < best["power"]:
                    best = {"power": x[k], "cell": r["cell"], "reading": lab}
    return best


def rank_verdict(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Amendment A (4): GO only if every seed's lower reading (rank modelled) is >= 0.70 in both
    probe runs and the lowest is >= twice the earlier best."""
    per = {f"{s}/{pd}": rank_lowest(rows, s, pd) for s in SEEDS for pd in (500, PROBE_DRAWS)}
    guard = min(v["power"] for v in per.values())
    every = all(v["power"] >= MARK for v in per.values())
    best = max(EARLIER_BEST.values())
    return {"per_seed_run": per, "guard": guard, "every_seed_ok": every, "twice_best": 2 * best,
            "go": bool(every and guard >= 2 * best),
            "crit_own_max": max(r["null_crit"] for r in rows)}  # fmt: skip


def run_rank(workers: int = WORKERS) -> dict[str, Any]:  # pragma: no cover - minutes of CPU
    from multiprocessing import get_context

    with get_context("spawn").Pool(workers) as pool:
        res = pool.map(_rank_job, rank_jobs(), chunksize=1)
    rows = [{"cell_index": a[0], "seed": a[1], **r} for a, r in res]
    return {
        "shifts": list(SHIFTS),
        "rank_need": RANK_NEED,
        "rows": rows,
        "verdict": rank_verdict(rows),
    }


def rank_md(o: Mapping[str, Any], step1: Mapping[str, Any]) -> str:
    v = o["verdict"]
    L = ["", "## Amendment A: step 1 re-run with the placebo rank modelled (binding)", "",
         "Pass rule simulated: t >= the own null critical value AND rank <= 2 of 41 among the 40 earlier-dose calendars "
         "D(t-2-k), k = 25, 27, ..., 103 (`powercalib1.calendars_bt`, the same noise draw in every calendar; ties and undefined "
         "calendars in the true calendar's favour). Same plants, probes, cells, seeds, 2,000 power and 100,000 null draws as "
         "step 1, in the same random order: the 'crit only' columns reproduce step 1's figures.", "",
         "| Seed | Cell | Own crit | Size of the joint rule at IR 0 | Run | IR 0.30 crit only (i) / (ii) | **IR 0.30 with rank (i)** | **IR 0.30 with rank (ii)** | IR 0.15 / 0.50 with rank (i) |",
         "|---:|---|---:|---:|---:|---|---:|---:|---|"]  # fmt: skip
    for r in o["rows"]:
        for pd, run in r["runs"].items():
            rd = {round(x["pooled_ir"], 2): x for x in run["readings"]}
            a, b, c = rd[0.15], rd[0.3], rd[0.5]
            L.append(f"| {r['seed']} | {r['cell']} | {r['null_crit']:.3f} | {100 * r['size_rank_at_crit']:.3f}% | {int(pd):,} | "
                     f"{100 * b['t_power_crit']:.1f} / {100 * b['s_power_crit']:.1f} | {100 * b['t_power_rank']:.1f} | {100 * b['s_power_rank']:.1f} | "
                     f"{100 * a['t_power_rank']:.1f} / {100 * c['t_power_rank']:.1f} |")  # fmt: skip
    L += ["", "Lower reading per seed (rank modelled; lowest at pooled IR 0.30 over the four cells and both readings):", "",
          "| Seed | Run (A) 500 draws | Run (B) 50,000 draws | Lower | Step 1 without the rank (lower; shown) |", "|---:|---|---|---:|---:|"]  # fmt: skip
    b1 = step1["run_500"]["verdict"]["per_seed"]
    b2 = step1["run_probe"]["verdict"]["per_seed"]
    for s in SEEDS:
        x, y = v["per_seed_run"][f"{s}/500"], v["per_seed_run"][f"{s}/{PROBE_DRAWS}"]
        old = min(b1[str(s)]["power"], b2[str(s)]["power"])
        L.append(f"| {s} | {100 * x['power']:.1f} ({x['cell']}, {x['reading']}) | {100 * y['power']:.1f} ({y['cell']}, {y['reading']}) | "
                 f"**{100 * min(x['power'], y['power']):.1f}** | {100 * old:.1f} |")  # fmt: skip
    L += ["",
          f"- Guard figure with the rank (lowest over seeds and both runs): **{100 * v['guard']:.1f}%**; every seed at least 70% in both runs: **{'yes' if v['every_seed_ok'] else 'no'}**; twice the earlier best {100 * v['twice_best']:.1f}%.",
          f"- Own simulated null critical value (unchanged): **{v['crit_own_max']:.3f}**.",
          f"- **{'GO (amendment A): step 2 may run after a fresh review of the card' if v['go'] else 'STOP at step 1 (amendment A): W41 A1 stopped at step 1; W41' + chr(39) + 's short-hold route closed; no gate booked'}**. No outcome read."]  # fmt: skip
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    js, jr = RESULTS / JSON_NAME, RESULTS / RANK_JSON
    if argv[1:2] == ["rank"]:
        jr.write_text(json.dumps(run_rank(), indent=1, default=float) + "\n")
    elif argv[1:2] != ["report"]:
        js.write_text(json.dumps(run(), indent=1, default=float) + "\n")
    o = json.loads(js.read_text())
    md = report_md(o)
    if jr.exists():
        md += rank_md(json.loads(jr.read_text()), o)
    (RESULTS / "cabinet-uk-short-1-step1.md").write_text(md)
    print(md)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
