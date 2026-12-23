"""Lane machine-1: score any folder of worlds with the frozen rules, in one command.

    uv run python research/lib/machinescore1.py score DIR [--json OUT] [--boot 1000]

DIR holds NAME.npz (what the rules may see) and NAME.truth.npz (the answers), written by any
program that follows research/machine-format.md. Worlds are grouped by the part of NAME before the
last "-". The rules are run first, on the public files only; the answers are opened after.

For every group: true winners found per world and the share of finds that are false (all finds of
the group pooled, and the average over worlds), at each rule's own setting and at equal shares.
Every group is reported twice, once for each meaning of "unused" (see machinerules1.Lab).

    uv run python research/lib/machinescore1.py dev KIND N SEED OUT.pkl [knob=value]

The last form keeps tables of worlds for design work.
"""

from __future__ import annotations

import json
import pickle
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import machinerules1 as mr
import machinesim1 as ms
import numpy as np

SHARES = (0.01, 0.02, 0.05, 0.10)
UNUSED = ("mechanism", "project")
WORDS = {"mechanism": "this mechanism", "project": "any test of ours"}


Row = tuple[list[tuple[float, bool]], int, int, int]  # (score, real) pairs, finds, true, tests


def run_rules(
    tab: mr.Table, rules: Mapping[str, Callable[[mr.Lab], mr.Result]], unused: str = "mechanism"
) -> dict[str, Any]:
    return {name: rule(mr.Lab(tab, unused)) for name, rule in rules.items()}


def mark(res: mr.Result, real: np.ndarray, family: Sequence[int]) -> Row:
    """One mechanism counts once, as in the project's own count of 150: of an idea, its siblings
    and its follow-ups only the best-scored one is a find, true if that very idea is real."""
    best: dict[int, tuple[float, int]] = {}
    for i, s in res.score.items():
        if family[i] not in best or s > best[family[i]][0]:
            best[family[i]] = (float(s), i)
    top: dict[int, int] = {}
    for i in res.finds:
        f = family[i]
        if f not in top or res.score[i] > res.score[top[f]]:
            top[f] = i
    pairs = [(s, bool(real[i])) for s, i in best.values()]
    return pairs, len(top), int(sum(bool(real[i]) for i in top.values())), res.tests


class Curve:
    """Pooled finds of many worlds, sorted by score, so any dial and any bootstrap is a sum."""

    def __init__(self, rows: Sequence[Row]) -> None:
        self.n = len(rows)
        sc = np.array([s for r in rows for s, _ in r[0]] or [0.0])
        self.real = np.array([v for r in rows for _, v in r[0]] or [False])
        self.w = np.array([k for k, r in enumerate(rows) for _ in r[0]] or [0])
        o = np.argsort(-sc, kind="stable")
        self.sc, self.real, self.w = sc[o], self.real[o], self.w[o]
        self.finds = np.array([r[1] for r in rows], dtype=float)
        self.true = np.array([r[2] for r in rows], dtype=float)
        self.last = np.append(self.sc[1:] != self.sc[:-1], True)  # ties enter together

    def own(self, b: np.ndarray) -> tuple[float, float]:
        f, t = float(b @ self.finds), float(b @ self.true)
        return t / b.sum(), 1 - t / f if f else 0.0

    def at_share(self, share: float, b: np.ndarray) -> float:
        """True winners per world at the loosest dial whose pooled false share is <= share."""
        wt = b[self.w]
        t = np.cumsum(wt * self.real)
        f = np.cumsum(wt)
        ok = self.last & (f > 0) & (f - t <= share * f + 1e-9) & (self.sc > -8)
        return float(t[ok].max() / b.sum()) if ok.any() else 0.0


def report(rows: Mapping[str, Sequence[Row]], boot: int = 500, seed: int = 5) -> dict[str, Any]:
    """Every rule at its own dial, at today's false share, and at fixed shares; with 90% ranges
    from resampling worlds."""
    cv = {k: Curve(v) for k, v in rows.items()}
    n = next(iter(cv.values())).n
    rng = np.random.default_rng(seed)
    bs = [np.ones(n)] + [np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
                         for _ in range(boot)]  # fmt: skip

    def spread(f: Callable[[np.ndarray], float]) -> list[float]:
        v = np.array([f(b) for b in bs])
        v = np.where(np.isfinite(v), v, np.nan)
        lo, hi = np.nanpercentile(v[1:], [5, 95]) if boot else (v[0], v[0])
        return [round(float(v[0]), 4), round(float(lo), 4), round(float(hi), 4)]

    out: dict[str, Any] = {"worlds": n, "rules": {}, "gain": {}}
    for k, c in cv.items():
        fdp = np.where(c.finds > 0, 1 - c.true / np.maximum(c.finds, 1), 0.0)
        out["rules"][k] = {
            "winners": spread(lambda b, c=c: c.own(b)[0]),
            "false_share": spread(lambda b, c=c: c.own(b)[1]),
            "false_share_mean_world": spread(lambda b, fdp=fdp: float(b @ fdp / b.sum())),
            "tests": round(float(np.mean([r[3] for r in rows[k]])), 1),
            "at_share": {str(s): spread(lambda b, c=c, s=s: c.at_share(s, b)) for s in SHARES},
        }
    div = lambda a, b: a / b if b > 0 else float("nan")  # noqa: E731
    for old in ("today_best", "today_run", "today_bar", "today_chain"):
        if old not in cv:
            continue
        o = cv[old]
        for new, c in cv.items():
            if new == old:
                continue
            out["gain"][f"{new} / {old}"] = {
                "own": spread(lambda b, c=c, o=o: div(c.own(b)[0], o.own(b)[0])),
                "equal": spread(
                    lambda b, c=c, o=o: div(c.at_share(o.own(b)[1], b), o.at_share(o.own(b)[1], b))
                ),
                **{f"both at {s}": spread(
                    lambda b, c=c, o=o, s=s: div(c.at_share(s, b), o.at_share(s, b)))
                   for s in SHARES},
            }  # fmt: skip
    return out


def show(name: str, r: Mapping[str, Any]) -> str:
    f = lambda v, p=2: f"{v[0]:.{p}f} [{v[1]:.{p}f} {v[2]:.{p}f}]"  # noqa: E731
    out = [f"== {name}: {r['worlds']} worlds"]
    for k, v in r["rules"].items():
        a = "  ".join(f"{100 * float(s):.0f}%: {x[0]:.2f}" for s, x in v["at_share"].items())
        out.append(
            f"  {k:12s} winners/world {f(v['winners'])}  false {f(v['false_share'], 3)} "
            f"(world mean {v['false_share_mean_world'][0]:.3f})  tests {v['tests']}  | {a}"
        )
    for k, v in r["gain"].items():
        out.append(f"  {k:28s} own {f(v['own'])}  equal share {f(v['equal'])}  "
                   f"both 5% {f(v['both at 0.05'])}  both 10% {f(v['both at 0.1'])}")  # fmt: skip
    return "\n".join(out)


def score(folder: Path, boot: int = 1000, only: Sequence[str] = ()) -> dict[str, Any]:
    tab = mr.own_bar_table()
    rules = {k: v for k, v in mr.RULES.items() if not only or k in only}
    names = sorted(p for p in folder.glob("*.npz") if not p.name.endswith(".truth.npz"))
    if not names:
        raise SystemExit(f"no worlds in {folder}")
    got: dict[tuple[str, str], dict[str, Any]] = {}
    fam: dict[str, list[int]] = {}
    for n, p in enumerate(names, 1):
        table = mr.tabulate(ms.load_world(p), tab)
        fam[p.stem] = table.family
        for unused in UNUSED:
            got[(p.stem, unused)] = run_rules(table, rules, unused)
        if n % 20 == 0:
            print(f"{n} of {len(names)}", file=sys.stderr, flush=True)
    groups: dict[str, dict[str, list[Row]]] = {}
    for p in names:  # answers are opened only now
        real = ms.load_truth(p.with_name(p.stem + ".truth.npz")).real
        for unused in UNUSED:
            name = f"{p.stem.rsplit('-', 1)[0]} | unused by {WORDS[unused]}"
            g = groups.setdefault(name, {k: [] for k in rules})
            for k, res in got[(p.stem, unused)].items():
                g[k].append(mark(res, real, fam[p.stem]))
    return {k: report(v, boot) for k, v in groups.items()}


def main(argv: list[str]) -> None:
    if len(argv) >= 2 and argv[0] == "score":
        boot = int(argv[argv.index("--boot") + 1]) if "--boot" in argv else 1000
        res = score(Path(argv[1]), boot)
        print("\n".join(show(k, v) for k, v in res.items()))
        if "--json" in argv:
            Path(argv[argv.index("--json") + 1]).write_text(json.dumps(res, indent=1) + "\n")
    elif len(argv) >= 5 and argv[0] == "dev":
        kind, n, seed = argv[1], int(argv[2]), int(argv[3])
        tab = mr.own_bar_table()
        knobs = {**ms.KINDS[kind], "_des": ms.designs()}
        knobs.update({k: json.loads(v) for k, v in (a.split("=", 1) for a in argv[5:])})
        out = []
        for i in range(n):
            w, t = ms.make_world(np.random.default_rng([seed, i]), knobs)
            out.append((mr.tabulate(w, tab), t.real, t.ir))
        with Path(argv[4]).open("wb") as fh:
            pickle.dump(out, fh)
        print(kind, n, "done")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
