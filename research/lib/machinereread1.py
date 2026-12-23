"""Lane machine-1: the 134 past gates read again with the new rules, as candidates only.

No recorded verdict changes here and nothing is written to the register or the ledger. The gates'
rows are not in the repository, so the new statistic cannot be computed: this reads the RECORDED t
of each gate in its predicted direction, divides it by the gate's own real-null SD (median of the
measured ones where it was not measured) and passes it through the same family posterior
(`machinerules1.believe`). First gates count as picked-over legs, replications and the two long
re-tests as fresh ones.

    uv run python research/lib/machinereread1.py    # -> research/results/machine-1-reread.json
"""

from __future__ import annotations

import json
import math
import re
from typing import Any

import machinerules1 as mr
import numpy as np
from machinesim1 import RESULTS

# Gates whose t is in the record but not in the gate-power files: (t in the predicted direction,
# years of outcomes), read from the verdict table of research/gate-null.md.
BY_HAND: dict[str, tuple[float, float]] = {
    "R36": (0.32, 29.0),
    "W53": (2.71, 45.0),
    "W70": (-2.49, 33.0),
    "W76": (2.67, 33.0),
    "R76": (1.25, 30.0),
    "W80": (-1.20, 84.3),
    "W81": (-1.00, 45.3),
    "W105": (0.00, 31.7),
    "W109": (0.71, 31.7),
    "W110": (0.01, 31.7),
    "W120": (0.64, 26.0),
    "W123": (2.11, 9.0),
    "R123": (-0.07, 27.0),
    "W124": (0.42, 42.1),
    "W132": (0.353, 194.7),
    "W133": (2.197, 216.0),
}
KIN = {"R32": "W32", "R36": "W36", "R45": "W45", "R53": "W53", "R64": "W64", "R73": "W73",
       "R76": "W76", "R99": "W99", "R106": "W106", "R106b": "W106", "R111": "W111", "R114": "W114",
       "R117": "W114", "R123": "W123", "W132": "W32", "W133": "W41"}  # fmt: skip
FRESH = {k for k in KIN if k[0] == "R"} | {"W132", "W133"}
SAME = {("W117", "W114"): 0.5, ("R117", "R114"): 0.37}  # tests on the same outcomes (tally-12)


def mechanisms() -> dict[str, str]:
    """Gate -> the mechanism it is counted under, from the record's own words."""
    text = (RESULTS.parent / "gate-null.md").read_text()
    out = {}
    for row in text.splitlines():
        m = re.match(r"^\| (W\d+n?) ", row)
        k = re.search(r"counted under `?([\w\-]+)`?'s mechanism", row[:900])
        if m and k:
            out[m.group(1)] = k.group(1)
    out.update(KIN)
    for g in list(out):
        seen = {g}
        while out[g] in out and out[g] not in seen:
            seen.add(out[g])
            out[g] = out[out[g]]
    return out


def load() -> tuple[dict[str, dict[str, Any]], list[str]]:
    sd = json.loads((RESULTS / "power-floor-1.json").read_text())["rows"]
    sd = {**json.loads((RESULTS / "gate-power-5.json").read_text())["rows"], **sd}
    mid = float(np.median([v["null_sd"] for v in sd.values()]))
    got: dict[str, dict[str, Any]] = {}
    for f in ("gate-power.json", "gate-power-3.json", "gate-power-4.json"):
        for r in json.loads((RESULTS / f).read_text())["gates"]:
            g = r["gid"]
            if g in got or r.get("t") is None or r.get("sign") is None or not r.get("years", 0) > 0:
                continue
            s = sd[g]["null_sd"] if g in sd else mid
            got[g] = {"t": r["t"] * r["sign"], "years": r["years"], "null_sd": s, "sd_own": g in sd}
    for g, (t, y) in BY_HAND.items():
        got.setdefault(g, {"t": t, "years": y, "null_sd": mid, "sd_own": False})
    names = set(re.findall(r"^\| ((?:W|R)\d+[bn]?)\b", (RESULTS.parent / "gate-null.md")
                           .read_text(), flags=re.M))  # fmt: skip
    return got, sorted(names - set(got))


class Record:
    """Stands in for the Lab: only the noise correlation of two recorded tests is asked of it."""

    def __init__(self, names: list[str]) -> None:
        self.names = names

    def corr(self, i: int, k: int, _: int) -> float:
        a, b = self.names[i], self.names[k]
        return SAME.get((a, b), SAME.get((b, a), 0.0))


def main() -> None:
    got, missing = load()
    kin = mechanisms()
    names = sorted(got)
    lab: Any = Record(names)
    fams: dict[int, mr.Family] = {}
    ids: dict[str, int] = {}
    for i, g in enumerate(names):
        r = got[g]
        f = ids.setdefault(kin.get(g, g), len(ids))
        sd = r["null_sd"]
        e = mr.Evidence(r["t"], 0, 0, 0, r["t"] / sd, math.sqrt(r["years"]) / sd)
        # leg numbers matter only for pairs that share outcomes; give those the same one
        leg = 0 if any(g in p for p in SAME) else i + 1
        fams.setdefault(f, mr.Family()).add(lab, i, leg, e, g in FRESH)
    bel = mr.believe(fams)
    rows = []
    for f, n in ids.items():
        mem = [g for i, g in enumerate(names) if i in fams[n].ids]
        best = min(mem, key=lambda g: bel.p0[names.index(g)])
        i = names.index(best)
        rows.append({"mechanism": f, "best": best, "chance_false": round(bel.p0[i], 3),
                     "size_if_real": round(float(bel.size[i] @ mr.V), 2),
                     "gates": {g: {k: (round(v, 2) if isinstance(v, float) else v)
                                   for k, v in got[g].items()} for g in mem},
                     "fresh_leg": any(g in FRESH for g in mem)})  # fmt: skip
    rows.sort(key=lambda r: r["chance_false"])
    pi = float((bel.hyper.sum(axis=(0, 2, 3)) * mr.PI).sum())
    out = {
        "note": "candidates only; no recorded verdict changes; practice reading of recorded t's",
        "gates_read": len(names),
        "gates_named_but_without_a_usable_t": missing,
        "estimated_share_of_real_mechanisms": round(pi, 3),
        "share_prior": round(float(mr.PI @ mr.P_PI), 3),
        "estimated_flattery_of_first_gates_z": round(
            float((bel.hyper.sum(axis=(0, 1, 3)) * mr.BIAS[:, 0]).sum()), 2),
        "finds_at_the_frozen_dial": [r["mechanism"] for r in rows if r["chance_false"] <= 0.10],
        "mechanisms": rows,
    }  # fmt: skip
    (RESULTS / "machine-1-reread.json").write_text(json.dumps(out, indent=1) + "\n")
    print({k: v for k, v in out.items() if k != "mechanisms"})
    for r in rows[:15]:
        z = {g: (v["t"], round(v["t"] / v["null_sd"], 2)) for g, v in r["gates"].items()}
        print(r["mechanism"], r["best"], r["chance_false"], r["size_if_real"], z)


if __name__ == "__main__":
    main()
