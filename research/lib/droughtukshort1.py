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
PROBE_AVAILABLE = (
    False  # r1-persistence-map-1's seed-stable probe: not on main at run time (#614 open)
)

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


def run(workers: int = WORKERS) -> dict[str, Any]:  # pragma: no cover - minutes of CPU
    from multiprocessing import get_context

    g, *_ = lds.design_grid(DESIGN, "")
    out: dict[str, Any] = {"z": sr.Z, "mechanisms": sr.MECHANISMS, "props": lds.acf_rows(g),
                           "probe_available": PROBE_AVAILABLE}  # fmt: skip
    with get_context("spawn").Pool(workers) as pool:
        res = pool.map(lds._job, jobs(), chunksize=1)
    out["power"] = [{"design": a[0], "extra": a[1], "cell_index": a[2], "null_draws": a[3],
                     "seed": a[4], **r} for a, r in res]  # fmt: skip
    out["verdict"] = verdict(out["power"])
    return out


def report_md(o: Mapping[str, Any]) -> str:
    p, v = o["props"], o["verdict"]
    L = ["# drought-uk-short-1 step 1: dose-only R1 power of design B1 (no outcome read)", "",
         f"Bar 0.10 / {o['mechanisms']} mechanisms, z {o['z']:.3f}. Code `research/lib/droughtukshort1.py`; engine "
         "`shortrateuklong1.guard_power` (unchanged) through `longdatashorthold1`. Synthetic outcomes only. Power in %, "
         "at the design's own null critical value (100,000 null draws, 2,000 power draws); reading (i) mean t, "
         "(ii) direct annualised Sharpe.", "",
         f"Position P(t) = D1(t-2): rows {p['rows']}, {p['years']:.1f} years; acf1 {p['acf1']:.3f}, acf2 {p['acf2']:.3f}, "
         f"acf3 {p['acf3']:.3f}, acf12 {p['acf12']:.3f}.", "",
         "Seed-stable probe of r1-persistence-map-1: " + ("used" if o["probe_available"] else "not available (not on main at run time; PR #614 open)") + ".", "",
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
    return "\n".join(L) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    js = RESULTS / "drought-uk-short-1-step1.json"
    if argv[1:2] == ["report"]:
        o = json.loads(js.read_text())
    else:
        o = run()
        js.write_text(json.dumps(o, indent=1, default=float) + "\n")
    (RESULTS / "drought-uk-short-1-step1.md").write_text(report_md(o))
    print(report_md(o))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
