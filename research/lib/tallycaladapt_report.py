"""Report of lane tally-calendar-adapters (research/cards/tally-calendar-adapters.md): R117's and
W115's power on the per-calendar adapter against their stored k = 0-scale draws, and the R114 /
R117 pair on one yardstick.

    uv run python -I research/lib/tallycaladapt.py report   # -> results/tally-calendar-adapters.*

p8-exit-1 section 5.1 (coordinator, 2026-12-09): the family readings (tally-9's pieces) read the
cached draws and curves of W50 and the joint five (W53-W56, W59), which were built from
P8-origin files. They are WITHHELD: this module computes no family reading. It reads only the
per-draw summaries of R117, W115 and R114 (READS below), each built from that gate's own
non-P8 inputs.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from datetime import UTC, datetime
from typing import Any

import numpy as np
import tally2 as t2
import tally3 as t3
import tally7 as t7
import tally8 as t8
import tallycaladapt as tc
import tallyr114 as tr

R2 = t2.R2
SHOW = (0.0, 0.005, 0.01, 0.02, 0.04)
R114 = "R114"
# every cache file this report reads: (cache folder, file pattern, which lane wrote it)
READS = (
    (tc.LANE, "check-ok.json", "this lane, `tallycaladapt.py check`"),
    (tc.LANE, "R117-NNN.npz, W115-NNN.npz (40 each)", "this lane, `tallycaladapt.py run`"),
    (tc.LANE, "A-R117.npz, A-W115.npz", "this lane, `tallycaladapt.py a`"),
    ("tally-8", "R117-NNN.npz (40), A-R117.npz", "tally-8 (#505), R117's own design"),
    ("tally-7", "W115-NNN.npz (40), A-W115.npz", "tally-7, W115's own design"),
    ("tally-r114", "R114-NNN.npz (40), A-R114.npz", "tally-r114 (#528), R114's own design"),
)


def per_gate(v: Mapping[str, Any]) -> dict[str, Any]:
    rates = list(v["passes"].mean(axis=1))
    pw = [float(np.interp(math.sqrt(r), np.sqrt(R2), rates)) for r in SHOW]
    dl = np.nanmean(v["z"]["t"][0][None, :] - v["z"]["t"], axis=1)
    return {"rates": rates, "power": pw, "r50": t3.r_level(rates, 0.5),
            "r95": t3.r_level(rates, 0.95),
            "IR_r1": float(np.interp(0.1, np.sqrt(R2), dl) / math.sqrt(v["years"])),
            "years": v["years"], "rows": v["rows"], "A0": v["A0"],
            "mean_t0": float(np.nanmean(v["z"]["t"][0])),
            "draws": int(v["passes"].shape[1])}  # fmt: skip


def stored(name: str) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """The gate's own stored draws (tally-8 for R117, tally-7 for W115, tally-r114 for R114)."""
    if name == "R117":
        z, a, py = t8.load_draws(name), np.load(t8.cache_dir() / "A-R117.npz"), 12
    elif name == "W115":
        z, a, py = t7.load_draws(name), np.load(t7.cache_dir() / "A-W115.npz"), 4
    else:
        z, a, py = tr.load_draws(), np.load(tr.cache_dir() / f"A-{R114}.npz"), 12
    return {"z": z, "passes": t2.rule_d(z, 2), "years": float(a["distinct"]) / py,
            "rows": int(a["rows"]), "A0": (float(a["gap0"]), float(a["gap1"]))}  # fmt: skip


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    import json

    ck = json.loads((tc.cache_dir() / "check-ok.json").read_text())
    ok = [n for n in tc.GATES if ck[n]["ok"]]
    js: dict[str, Any] = {"check": ck, "adapted": ok, "reads": [list(r) for r in READS],
                          "family_readings": "withheld under p8-exit-1 section 5.1"}  # fmt: skip
    js["per_gate"] = {n: {"old": per_gate(stored(n)), "new": per_gate(tc.passes(n))} for n in ok}
    js["per_gate"][R114] = per_gate(stored(R114))
    if "R117" in ok:
        a = np.array(js["per_gate"][R114]["rates"])
        b_new = np.array(js["per_gate"]["R117"]["new"]["rates"])
        b_old = np.array(js["per_gate"]["R117"]["old"]["rates"])
        js["R114_vs_R117"] = {"r": list(R2), "R114_minus_R117new": list(a - b_new),
                              "R114_minus_R117old": list(a - b_old),
                              "R114_above_new_at": [float(r) for r, x in zip(R2, a - b_new,
                                                                             strict=True)
                                                    if x > 0]}  # fmt: skip
    return render(js), js


def render(js: Mapping[str, Any]) -> str:  # pragma: no cover - formatting only
    def fr(x: float) -> str:
        return "> 4%" if math.isinf(x) else f"{100 * x:.2f}%"

    L = [f"# tally-calendar-adapters: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-calendar-adapters.md`; checks "
         "`results/tally-calendar-adapters-check.md`. Post hoc, descriptive. Adapted gates "
         f"(per-calendar adapter, 1,000 PS draws on each gate's earlier seeds): {js['adapted']}.",
         "", "**Family readings: withheld under p8-exit-1 section 5.1** (tally-9's pieces read "
         "the cached draws and curves of W50 and the joint five, built from P8-origin files). "
         "This file holds per-gate numbers only.", "",
         "## Per gate: rule (d) power, %, old adapter (k = 0 scale) against new (per calendar)",
         "", "| Gate | adapter | " + " | ".join(f"r {100 * r:g}%" for r in SHOW)
         + " | r50 | IR at r 1% | mean t at r 0 | A0 gaps |",
         "|---|---|" + "---:|" * len(SHOW) + "---:|---:|---:|---|"]  # fmt: skip
    for n, v in js["per_gate"].items():
        for lab, pg in ((("old", v["old"]), ("new", v["new"])) if "old" in v
                        else (("per calendar (tally-r114)", v),)):  # fmt: skip
            L.append(f"| {n} | {lab} | " + " | ".join(f"{100 * x:.1f}" for x in pg["power"])
                     + f" | {fr(pg['r50'])} | {pg['IR_r1']:.3f} | {pg['mean_t0']:+.2f} | "
                     f"{pg['A0'][0]:.0e} / {pg['A0'][1]:.0e} |")  # fmt: skip
    if "R114_vs_R117" in js:
        c = js["R114_vs_R117"]
        L += ["", "R114 minus R117 pass rate, points, on the tally grid (r: "
              + ", ".join(f"{100 * r:g}%" for r in c["r"]) + "): R117 old adapter "
              + ", ".join(f"{100 * x:+.1f}" for x in c["R114_minus_R117old"])
              + "; R117 per calendar " + ", ".join(f"{100 * x:+.1f}" for x in
                                                   c["R114_minus_R117new"])
              + ". R114 above R117 (per calendar) at r = "
              + f"{c['R114_above_new_at'] or 'none'}."]  # fmt: skip
    L += [
        "",
        "## Cache files read by this report",
        "",
        "| cache folder | files | written by |",
        "|---|---|---|",
    ]
    L += [f"| `{a}/` | {b} | {c} |" for a, b, c in js["reads"]]
    return "\n".join(L) + "\n"
