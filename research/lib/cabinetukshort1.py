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

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import longdatashorthold1 as lds  # noqa: E402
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


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    js = RESULTS / JSON_NAME
    if argv[1:2] != ["report"]:
        js.write_text(json.dumps(run(), indent=1, default=float) + "\n")
    o = json.loads(js.read_text())
    md = report_md(o)
    (RESULTS / "cabinet-uk-short-1-step1.md").write_text(md)
    print(md)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
