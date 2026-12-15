"""Lane gate-power-custody, step 3: the one recompute of gate-power-2's and gate-power-3's
aggregates (card `research/cards/gate-power-custody.md`, pushed before this script's first run).

Reads only `research/results/gate-power.json` and `gate-power-3.json` AS RECORDED, i.e. as
committed at gate-power-3's merge (`AS_RECORDED`, read with `git show`; no draw, no cache): since
then p8-slip-3 (#547) removed W50 and W53-W55 from `gate-power.json` and this lane removed R36
from `gate-power-3.json`, so the current files would give a smaller "before". Prints the before /
after table: "before" over every row as recorded (83 + 20), "after" without the rows p8-slip-3
withdrew (W50, W53-W55) and the rows this lane holds or withdraws.

    uv run python -I research/lib/gpcustody_recompute.py
    # -> research/results/gate-power-custody.json
"""

from __future__ import annotations

import json
import math
import statistics
import subprocess
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gatepower2 as gp2  # noqa: E402
from gatepower3 import IR_TARGETS, ir_power  # noqa: E402

RESULTS = HERE.parent / "results"
# merge of gate-power-3 (#518): both result files as their lanes wrote them
AS_RECORDED = "778929d7"
P8_SLIP3 = ("W50", "W53", "W54", "W55")  # withdrawn by p8-slip-3 (#547)
# confirmed rows (the audit, research/gate-power-custody.md): open route, copy not on disk
# (review of #550: W95, W99, W100 and W101 are untouched, their run's P8 open fed other gates'
# inputs; each rebuilt alone with every P8 open blocked reproduces its true-fit t)
# W96 was cured later (held-rows-rebuild-3): its open-copy row and the aggregates with it are in
# results/held-rows-rebuild-3-power.json; re-running this script alone would drop W96 again.
# W97 and W102 were cured by held-rows-cure-4 (BEA release-archive files, same rows, t gap 0.0):
# their open-copy rows and the aggregates with W96, W97 and W102 in are in
# results/held-rows-cure-4-power.json.
HELD = ("W48", "W51", "W73", "R73", "W82", "W83", "W90", "W96", "W97", "W102", "R99", "W63",
        "W66", "W78")  # fmt: skip
WITHDRAWN = ("R36",)  # confirmed, no open route (publisher D via P8)
NOT_USED = ("W39",)  # gate-power-2's "not used" row, kept in the counts as there


def rows_of(path: Path) -> list[dict[str, Any]]:
    rel = path.relative_to(HERE.parents[1]).as_posix()
    text = subprocess.run(["git", "show", f"{AS_RECORDED}:{rel}"], cwd=HERE, check=True,
                          capture_output=True, text=True).stdout  # fmt: skip
    gates = json.loads(text)["gates"]
    seq = gates.values() if isinstance(gates, dict) else gates
    return [g for g in seq if g.get("ok") and "main" in g]


def ir_of(g: Mapping[str, Any], v: float) -> float:
    if "ir_power" in g:
        return float(g["ir_power"][str(v)])
    ir = g.get("ir")
    return ir_power(g["main"], ir, v) if ir and all(math.isfinite(x) for x in ir) else math.nan


def summary(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """gate-power-2's aggregates over `rows`."""
    k = len(gp2.R_GRID)
    used = [g for g in rows if g["gid"] not in NOT_USED]
    d1 = [g["d"][2] for g in rows if g.get("d")]
    ir = {}
    for v in IR_TARGETS:
        got = [x for x in (ir_of(g, v) for g in rows) if math.isfinite(x)]
        ir[str(v)] = {"reaching": len(got), "ge50": sum(1 for x in got if x >= 0.5),
                      "median": statistics.median(got) if got else math.nan}  # fmt: skip
    return {
        "n": len(rows),
        "size_median": statistics.median(g["main"][0] for g in rows),
        "size_above_6": sum(1 for g in rows if g["main"][0] > 0.06),
        "median": [statistics.median(g["main"][i] for g in rows) for i in range(k)],
        "median_r1_without_not_used": statistics.median(g["main"][2] for g in used),
        "classes": {
            c: sum(1 for g in rows if g["class"] == c)
            for c in ("realistic", "moderate", "large only")
        },  # fmt: skip
        "expected": [sum(g["main"][i] for g in rows) for i in range(k)],
        "expected_r1_without_not_used": sum(g["main"][2] for g in used),
        "rule_d_n": len(d1),
        "rule_d_median_r1": statistics.median(d1) if d1 else math.nan,
        "rule_d_expected": [sum(g["d"][i] for g in rows if g.get("d")) for i in (0, 2)],
        "ir": ir,
    }


def main() -> None:
    gp2_rows = rows_of(RESULTS / "gate-power.json")
    gp3_rows = rows_of(RESULTS / "gate-power-3.json")
    out_ = set(P8_SLIP3) | set(HELD) | set(WITHDRAWN)
    missing = sorted(out_ - {g["gid"] for g in gp2_rows + gp3_rows})
    if missing:  # every excluded id must be a row of the tables (or already a non-row)
        print("not rows of the tables:", missing)
    res = {
        "excluded": {"p8_slip3": P8_SLIP3, "held": HELD, "withdrawn": WITHDRAWN},
        "gate_power_2": {
            "before": summary(gp2_rows),
            "after": summary([g for g in gp2_rows if g["gid"] not in out_]),
        },
        "gate_power_3": {
            "before": summary(gp3_rows),
            "after": summary([g for g in gp3_rows if g["gid"] not in out_]),
        },
        "all": {
            "before": summary(gp2_rows + gp3_rows),
            "after": summary([g for g in gp2_rows + gp3_rows if g["gid"] not in out_]),
        },
    }
    (RESULTS / "gate-power-custody.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
