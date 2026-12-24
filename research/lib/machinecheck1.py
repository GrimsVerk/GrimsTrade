"""Check a data set before the machine-1 rules are used on it (machine-1.md, "Where the rules must
not be used"). The rules' statistic is wrong when the input reacts to past outcomes: a little by
itself, a lot when the outcomes also have a one-month echo (stale prices). So an input that reacts
is out, whatever the echo. It never looks at the link under test, that is, how the input goes with
the outcomes that follow it.

    from machinecheck1 import look
    look(x, y)      # x known before the outcome y of the same month; at least 48 months

    uv run python research/lib/machinecheck1.py measure SEED N CASE [--json OUT]
        # made-up worlds: the frozen rules with and without the check
    uv run python research/lib/machinecheck1.py legs SEED N   # how often one data set is caught
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any, NamedTuple

import machinerules1 as mr
import machinescore1 as sc
import machinesim1 as ms
import numpy as np
from scipy.signal import lfilter

LEAN = 3.0  # correlation of the input's surprises with one of the last six outcomes, x sqrt(months)


class Look(NamedTuple):
    echo: float  # last month's part in this month's outcome, above months 2 and 3 (information)
    lean: float
    use: bool  # False: do not use the machine-1 rules on this data set


def look(x: np.ndarray, y: np.ndarray) -> Look:
    n = len(y)
    y = y - y.mean()
    lr = float(y[: min(60, n)].var())
    e2 = np.asarray(lfilter([0.1], [1.0, -0.9], np.concatenate([[lr], y[:-1] ** 2]),
                            zi=np.array([0.9 * lr]))[0])  # fmt: skip
    u = y / np.sqrt(0.8 * e2 + 0.2 * lr)
    u = u - u.mean()
    ac = [float(u[q:] @ u[:-q]) / float(u @ u) for q in (1, 2, 3)]
    echo = ac[0] - (ac[1] + ac[2]) / 2
    x = x - x.mean()
    s = np.zeros(n)
    s[1:] = x[1:] - float(x[1:] @ x[:-1]) / float(x @ x) * x[:-1]
    s = s - s.mean()
    c = [float(s[q:] @ u[:-q]) / math.sqrt(float(s[q:] @ s[q:]) * float(u[:-q] @ u[:-q]))
         for q in range(1, 7)]  # fmt: skip
    lean = max(abs(v) for v in c) * math.sqrt(n)
    return Look(echo, lean, lean <= LEAN)


_BOTH = {"react": 0.5, "react_two": True}
CASES: dict[str, dict[str, Any]] = {  # changes to the `sparse` world, 8% real
    "neither": {},
    "stale only": {"stale": 0.7},
    "reacting only, one month late": _BOTH,
    "both": {**_BOTH, "react_lag": 3, "stale": 0.7},
    "both, one month late": {**_BOTH, "stale": 0.7},
    "all rough": {**_BOTH, "react_lag": 3, "stale": 0.7, "w_slow": 0.3, "df": 3.0, "vol_sd": 0.7,
                  "vol_phi": 0.985, "phi_up": 0.5},
    "like the record": {"react": 0.27, "react_two": True, "react_lag": 2, "stale": 0.33,
                        "stale_w": (0.05, 0.3)},
    "like the record, one month late": {"react": 0.27, "react_two": True, "stale": 0.33,
                                        "stale_w": (0.05, 0.3)},
}  # fmt: skip


def measure(seed: int, n: int, case: str) -> dict[str, Any]:
    """Own-setting winners and false share of the frozen rules, and with flagged data left out."""
    k = {**ms.KINDS["sparse"], "pi": 0.08, **CASES[case], "_des": ms.designs()}
    tab, legs, out_legs = mr.own_bar_table(), 0, 0
    rows: dict[str, list[tuple[int, int]]] = {
        f"{u}, {w}": [] for u in sc.UNUSED for w in ("no check", "check")
    }
    for i in range(n):
        w, t = ms.make_world(np.random.default_rng([seed, i]), k)
        for way in ("no check", "check"):
            if way == "check":
                for d in w.ideas:
                    keep = [g for g in d.legs if look(g.x, g.y).use]
                    legs, out_legs = legs + len(d.legs), out_legs + len(d.legs) - len(keep)
                    d.legs = keep
            table = mr.tabulate(w, tab)
            for u in sc.UNUSED:
                m = sc.mark(mr.machine(mr.Lab(table, u)), t.real, table.family)
                rows[f"{u}, {way}"].append((int(m[1]), int(m[2])))
    rng = np.random.default_rng(1)
    draw = rng.integers(0, n, (1000, n))
    res: dict[str, Any] = {"case": case, "seed": seed, "worlds": n, "legs_flagged": out_legs / legs}
    for name, v in rows.items():
        a = np.array(v, dtype=float)
        s = a[draw].sum(axis=1)
        false = 1 - s[:, 1] / np.maximum(s[:, 0], 1)
        res[name] = {
            "winners": float(a[:, 1].mean()),
            "false_share": [
                1 - a[:, 1].sum() / max(a[:, 0].sum(), 1),
                *np.quantile(false, [0.05, 0.95]),
            ],  # fmt: skip
        }
    return res


def legs(seed: int, n: int) -> list[dict[str, Any]]:
    """Share of single data sets flagged, by echo, delay and strength of the reaction."""
    base = {**ms.KINDS["sparse"], "pi": 0.0, "hack": 0.0, "kids": 0, "p_sib": 0.0}
    out = []
    for echo, late in ((0.0, 1), (0.0, 2), (0.3, 1), (0.3, 2)):
        for pull in (0.0, 0.15, -0.15, 0.3, -0.3, 0.7, -0.7):
            k = {**base, "stale": 1.0 if echo else 0.0, "stale_w": (echo, echo),
                 "react": 1.0 if pull else 0.0, "react_r": pull, "react_lag": late,
                 "_des": ms.designs()}  # fmt: skip
            z, hit = [], []
            for i in range(n):
                w, _ = ms.make_world(np.random.default_rng([seed, i]), k)
                for d in w.ideas:
                    for g in d.legs:
                        z.append(ms.sharp_z(g.x, g.y)[0])
                        hit.append(not look(g.x, g.y).use)
            q = {"echo": echo, "months_late": late, "reaction": pull,
                 "legs": len(z), "flagged": float(np.mean(hit)),
                 "mean_z_without_effect": float(np.mean(z))}  # fmt: skip
            print(json.dumps(q), flush=True)
            out.append(q)
    return out


def main(argv: list[str]) -> None:
    if len(argv) >= 4 and argv[0] == "measure":
        r: Any = measure(int(argv[1]), int(argv[2]), argv[3])
        print(json.dumps(r, indent=1))
    elif len(argv) >= 3 and argv[0] == "legs":
        r = legs(int(argv[1]), int(argv[2]))
    else:
        raise SystemExit(__doc__)
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(json.dumps(r, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
