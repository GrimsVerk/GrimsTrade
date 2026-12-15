# ruff: noqa: E501  (long table rows)
"""drought-uk-short-1 step 1: dose-only R1 power of design B1 (W32 re-test) on the untouched leg.

Card: research/cards/drought-uk-short-1.md (pushed before any number). STEP 1 ONLY: no consol
return, no short rate and no statistic involving the outcome is read or computed here; the Bank of
England workbook is not opened. B1 = one month's standardised England and Wales rainfall (HadEWP,
#604's climatology), held in month m+2 only; outcome months 1767-05 .. 1961-12. Power comes from
`shortrateuklong1.guard_power` (unchanged engine, through `longdatashorthold1._job`) on the true
dose grid, synthetic outcomes only, four cells x four seeds.

    uv run python -I research/lib/p8audit.py research/lib/droughtukshort1.py
        -> research/results/drought-uk-short-1-step1.md and .json (3 processes at most)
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
DESIGN = "B1"
SEEDS = (1313, 9071, 5557, 2468)  # card: #612's two, its review's, one new
NULL_DRAWS = 100_000
MARK = 0.70
EARLIER_BEST = {"W32": 0.006, "R32": 0.005}  # power-floor-1, R1 lower readings at pooled IR 0.30
SHOWN_604 = 0.385  # drought-uk-long-1's step-1 figure (no gate ran): shown only
PROBE_AVAILABLE = False  # the 500-draw run (20:48-20:50 UTC) ran before #614 merged (20:58 UTC)
PROBE_DRAWS = 50_000  # amendment A (c): the seed-stable probe of r1-persistence-map-1, binding
PROBE_JSON = "drought-uk-short-1-step1-probe.json"
REVIEW_PROBE = 0.800  # review of #616: 50,000-draw probe, seeds 1313 and 5557 (shown only)

Job = lds.Job


def jobs() -> list[Job]:
    return [
        (DESIGN, "", ci, NULL_DRAWS, seed) for seed in SEEDS for ci in range(len(lds.MONTHLY_CELLS))
    ]


def verdict(power: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Card's stop rule: GO only if every seed's lower reading (lowest over cells and both
    readings at pooled IR 0.30) is >= 0.70 and the guard figure is >= twice the earlier best."""
    per_seed = {s: lds.lowest_by(power, DESIGN, "", s) for s in SEEDS}
    guard = min(v["power"] for v in per_seed.values())
    best = max(EARLIER_BEST.values())
    every_seed = all(v["power"] >= MARK for v in per_seed.values())
    go = bool(every_seed and guard >= 2 * best)
    crit = max(r["null_crit"] for r in power if r["design"] == DESIGN)
    return {"per_seed": {str(k): v for k, v in per_seed.items()}, "guard": guard,
            "best_earlier": best, "twice_best": 2 * best, "every_seed_ok": every_seed,
            "go": go, "crit_own_max": crit, "shown_twice_604": 2 * SHOWN_604}  # fmt: skip


def _probe_job(args: Job) -> tuple[Job, dict[str, Any]]:  # pragma: no cover - needs the cache
    """As `longdatashorthold1._job`, with the 50,000-draw ratio probe seeded by the run seed."""
    design, extra, ci, nd, seed = args
    g, _ppy, lags, stale = lds.design_grid(design, extra)
    cell = lds.MONTHLY_CELLS[ci]
    lds.cab.set_stale(stale if cell.get("stale") else None)
    try:
        r = sr.guard_power(g, 12, "market", lags, nd, cell, seed=seed,
                           probe_draws=PROBE_DRAWS, probe_seed=seed)  # fmt: skip
    finally:
        lds.cab.set_stale(None)
    return args, r


def binding(v500: Mapping[str, Any], vprobe: Mapping[str, Any]) -> dict[str, Any]:
    """Amendment A (c): GO only if both runs pass the card's rule (every seed >= 0.70 and twice
    the earlier best); the binding guard figure is the probe run's lowest."""
    return {"guard_probe": vprobe["guard"], "guard_500": v500["guard"],
            "go": bool(v500["go"] and vprobe["go"]), "crit_own_max": max(v500["crit_own_max"], vprobe["crit_own_max"])}  # fmt: skip


def run(
    workers: int = WORKERS, probe: bool = False
) -> dict[str, Any]:  # pragma: no cover - minutes of CPU
    from multiprocessing import get_context

    g, *_ = lds.design_grid(DESIGN, "")
    out: dict[str, Any] = {"z": sr.Z, "mechanisms": sr.MECHANISMS, "props": lds.acf_rows(g),
                           "probe_available": probe, "probe_draws": PROBE_DRAWS if probe else 500}  # fmt: skip
    with get_context("spawn").Pool(workers) as pool:
        res = pool.map(_probe_job if probe else lds._job, jobs(), chunksize=1)
    out["power"] = [{"design": a[0], "extra": a[1], "cell_index": a[2], "null_draws": a[3],
                     "seed": a[4], **r} for a, r in res]  # fmt: skip
    out["verdict"] = verdict(out["power"])
    return out


def report_md(o: Mapping[str, Any], op: Mapping[str, Any] | None = None) -> str:
    """The 500-draw run, then (amendment A) the binding 50,000-draw probe run if given."""
    L = _run_md(o, "# drought-uk-short-1 step 1: dose-only R1 power of design B1 (no outcome read)")
    if op is None:
        return "\n".join(L) + "\n"
    b = binding(o["verdict"], op["verdict"])
    L += [
        "",
        *_run_md(
            op,
            "# Amendment A (c): the same step 1 with the 50,000-draw seed-stable probe (binding)",
        )[1:],
    ]
    L += ["", "## Binding result (amendment A)", "",
          f"- Binding guard figure (50,000-draw probe run, lowest over cells, readings and seeds): **{100 * b['guard_probe']:.1f}%**; "
          f"500-draw run: {100 * b['guard_500']:.1f}%. Shown: the review's own probe figure (seeds 1313 and 5557) {100 * REVIEW_PROBE:.1f}%.",
          f"- Own simulated null critical value for step 2: **{b['crit_own_max']:.3f}** (the probe does not move it).",
          f"- **{'GO (both runs pass on every seed): step 2 may run after a fresh review of the card' if b['go'] else 'STOP at step 1'}**. No outcome read."]  # fmt: skip
    return "\n".join(L) + "\n"


def _run_md(o: Mapping[str, Any], title: str) -> list[str]:
    p, v = o["props"], o["verdict"]
    L = [title, "",
         f"Bar 0.10 / {o['mechanisms']} mechanisms, z {o['z']:.3f}. Code `research/lib/droughtukshort1.py`; engine "
         "`shortrateuklong1.guard_power` (unchanged) through `longdatashorthold1`. Synthetic outcomes only. Power in %, "
         "at the design's own null critical value (100,000 null draws, 2,000 power draws); reading (i) mean t, "
         "(ii) direct annualised Sharpe.", "",
         f"Position P(t) = D1(t-2): rows {p['rows']}, {p['years']:.1f} years; acf1 {p['acf1']:.3f}, acf2 {p['acf2']:.3f}, "
         f"acf3 {p['acf3']:.3f}, acf12 {p['acf12']:.3f}.", "",
         "Ratio probe: " + (f"{o['probe_draws']:,} draws seeded by the run seed (r1-persistence-map-1's seed-stable probe, amendment A (c))" if o["probe_available"] else "500 draws (the engine default; this run preceded the merge of r1-persistence-map-1's seed-stable probe)") + ".", "",
         "## Power by seed and cell", "",
         "| Seed | Cell | Years | Own crit | Ratio t / s | IR 0.15 (i) / (ii) | **IR 0.30 (i)** | **IR 0.30 (ii)** | IR 0.50 (i) / (ii) | analytic 0.30 |",
         "|---:|---|---:|---:|---|---|---:|---:|---|---:|"]  # fmt: skip
    for r in o["power"]:
        rd = {round(x["pooled_ir"], 2): x for x in r["readings"]}
        a, b, c = rd[0.15], rd[0.3], rd[0.5]
        L.append(f"| {r['seed']} | {r['cell']} | {r['years']:.1f} | {r['null_crit']:.3f} | {r['ratio_t']:.3f} / {r['ratio_s']:.3f} | "
                 f"{100 * a['t_power_crit']:.1f} / {100 * a['s_power_crit']:.1f} | {100 * b['t_power_crit']:.1f} | {100 * b['s_power_crit']:.1f} | "
                 f"{100 * c['t_power_crit']:.1f} / {100 * c['s_power_crit']:.1f} | {100 * sr.analytic(0.30, r['years'], r['null_crit']):.1f} |")  # fmt: skip
    L += ["", "## Lower reading per seed (lowest at pooled IR 0.30 over the four cells and both readings)", "",
          "| Seed | Lower reading | Cell, reading | At least 0.70 |", "|---:|---:|---|---|"]  # fmt: skip
    for s, x in v["per_seed"].items():
        L.append(
            f"| {s} | {100 * x['power']:.1f} | {x['cell']}, {x['reading']} | {'yes' if x['power'] >= MARK else 'no'} |"
        )
    L += ["", "## Step-1 stop rule (card)", "",
          f"- Guard figure (lowest over seeds): **{100 * v['guard']:.1f}%**; every seed at least 70%: **{'yes' if v['every_seed_ok'] else 'no'}**.",
          f"- Twice the earlier best (power-floor-1: W32 0.6%, R32 0.5%): {100 * v['twice_best']:.1f}%. Shown, never deciding: twice #604's step-1 figure = {100 * v['shown_twice_604']:.1f}%.",
          f"- Own simulated null critical value for step 2 (largest over cells and seeds): **{v['crit_own_max']:.3f}**.",
          f"- **{'GO: step 2 may run after a fresh review of the card (later lane; gate id from the lead)' if v['go'] else 'STOP at step 1'}**. No outcome read."]  # fmt: skip
    return L


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    js, jp = RESULTS / "drought-uk-short-1-step1.json", RESULTS / PROBE_JSON
    if argv[1:2] == ["probe"]:
        op = run(probe=True)
        jp.write_text(json.dumps(op, indent=1, default=float) + "\n")
    elif argv[1:2] != ["report"]:
        js.write_text(json.dumps(run(), indent=1, default=float) + "\n")
    o = json.loads(js.read_text())
    op2 = json.loads(jp.read_text()) if jp.exists() else None
    md = report_md(o, op2)
    (RESULTS / "drought-uk-short-1-step1.md").write_text(md)
    print(md)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
