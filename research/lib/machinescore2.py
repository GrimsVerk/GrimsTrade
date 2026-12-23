"""Lane machine-2: score worlds with today's rules, the present rules and the repaired ones.

    uv run python research/lib/machinescore2.py score DIR [--json OUT] [--boot 1000]
        [--work FOLDER] [--part 1/4] [--minutes 18]
    uv run python research/lib/machinescore2.py dev KIND N SEED [--json OUT] [--work FOLDER] ...

`score` reads worlds from files (research/machine-format.md), opens the answers only when every
world is done, and goes on where it stopped when the same command is given again. `dev` makes the
worlds itself: a kind of machinesim2, "old:KIND" for one of machinesim1, or "case:CASE"
for one of machinecheck1 (blanks written as _).

What is reported, under both meanings of "unused":
- today_best, today_run, machine: as in machinescore1, to the last digit.
- checked: `machine` with its check, that is, without the data sets machinecheck1 turns away.
- machine2: the repaired rules.
- any, all: each of today_best, checked and machine2 runs its own programme; an idea counts if one
  of them, or if all three, call it a find.
- side_today, side_checked, side_any, side_all: machine2 chooses the tests, and all three give their
  verdict on those same tests. This is what three verdicts side by side means in practice.
"""

from __future__ import annotations

import json
import sys
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import machinecheck1 as mc
import machinerules1 as mr
import machinerules2 as m2
import machinescore1 as sc
import machinesim1 as ms
import machinesim2 as mw
import numpy as np
from nexttest1 import judge_today
from scipy.signal import lfilter


def run(table: m2.Table2, unused: str) -> dict[str, mr.Result]:
    out = {k: mr.RULES[k](mr.Lab(table, unused)) for k in ("today_best", "today_run", "machine")}
    out["checked"] = mr.machine(mr.Lab(m2.checked(table), unused))
    lab = mr.Lab(table, unused)
    lead = out["machine2"] = m2.machine2(lab)
    three = [out["today_best"], out["checked"], lead]
    out["any"], out["all"] = m2.votes(three, 1, lead), m2.votes(three, 3, lead)
    out["side_today"], out["side_checked"] = judge_today(lab), m2.judge(lab, new=False)
    side = [out["side_today"], out["side_checked"], lead]
    out["side_any"], out["side_all"] = m2.votes(side, 1, lead), m2.votes(side, 3, lead)
    return out


def one(world: ms.World, tab: dict[str, Any]) -> dict[str, Any]:
    table = m2.tabulate2(world, tab)
    got: dict[str, Any] = {"family": table.family}
    for u in sc.UNUSED:
        res = run(table, u)
        got[u] = {k: [r.finds, list(r.score.items()), r.tests] for k, r in res.items()}
    return got


def source(argv: list[str]) -> tuple[list[tuple[str, Any]], Any, str]:
    """(name, how to make or read it) of every world, how to get its answer, the default folder."""
    if argv[0] == "score":
        d = Path(argv[1])
        ps = sorted(p for p in d.glob("*.npz") if not p.name.endswith(".truth.npz"))
        if not ps:
            raise SystemExit(f"no worlds in {d}")

        def truth(p: Path) -> np.ndarray:
            return ms.load_truth(p.with_name(p.stem + ".truth.npz")).real

        return [(p.stem, p) for p in ps], truth, str(d).rstrip("/") + "-scored2"
    kind, n, seed = argv[1], int(argv[2]), int(argv[3])
    names = [(f"{kind.replace(':', '_')}-{i:04d}", (kind, seed, i)) for i in range(n)]
    return names, lambda how: make(how)[1].real, ""


def make(how: Any) -> tuple[ms.World, ms.Truth]:
    if isinstance(how, Path):
        return ms.load_world(how), ms.Truth(np.zeros(0), np.zeros(0))
    kind, seed, i = how
    rng, des = np.random.default_rng([seed, i]), ms.designs()
    if kind.startswith("vol"):  # "vol30:KIND": 30% of the ideas without effect measure volatility
        share, kind = kind[3:].split(":", 1)
        w, truth = make((kind, seed, i))
        r2 = np.random.default_rng([seed, i, 7])
        for k, d in enumerate(w.ideas):
            if not truth.real[k] and r2.random() < int(share) / 100:
                for g in d.legs:
                    v = lfilter([0.1], [1.0, -0.9], np.abs(g.y - g.y.mean()) - np.abs(g.y).mean())
                    g.x = ms.unit(r2.choice([-1.0, 1.0]) * np.r_[0.0, v[:-1]])
        return w, truth
    if kind.startswith("case:"):
        k = {**ms.KINDS["sparse"], "pi": 0.08, **mc.CASES[kind[5:].replace("_", " ")], "_des": des}
        return ms.make_world(rng, k)
    if kind.startswith("old:"):
        return ms.make_world(rng, {**ms.KINDS[kind[4:]], "_des": des})
    return mw.make_world(rng, {**mw.KINDS[kind], "_des": des})


def rows(names: list[tuple[str, Any]], truth: Any, work: Path) -> Iterator[tuple[str, str, Any]]:
    for name, how in names:
        real = truth(how)
        done = json.loads((work / f"{name}.json").read_text())
        for u in sc.UNUSED:
            for k, (finds, scores, tests) in done[u].items():
                row = sc.mark(mr.Result(finds, dict(scores), tests), real, done["family"])
                yield f"{name.rsplit('-', 1)[0]} | unused by {sc.WORDS[u]}", k, row


LEAD = ("today_best", "checked", "machine2", "any", "all", "side_any", "side_all")


def extra(rows: dict[str, list[sc.Row]], boot: int, seed: int = 5) -> dict[str, Any]:
    """What the machine-1 report leaves out: how many worlds have a claim, or a false one, and
    machine2 against `machine` with its check. 90% ranges from resampling worlds."""
    cv = {k: sc.Curve(rows[k]) for k in ("checked", "machine2")}
    n = cv["checked"].n
    rng = np.random.default_rng(seed)
    bs = [np.ones(n)] + [np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
                         for _ in range(boot)]  # fmt: skip

    def spread(f: Any) -> list[float]:
        v = np.array([f(b) for b in bs])
        lo, hi = (
            np.nanpercentile(v[1:], [5, 95]) if boot and np.isfinite(v[1:]).any() else (v[0],) * 2
        )
        return [round(float(q), 4) for q in (v[0], lo, hi)]

    def ratio(a: float, b: float) -> float:
        return a / b if b > 0 else float("nan")

    out: dict[str, Any] = {"claims": {}, "machine2 / checked": {}}
    for k, r in rows.items():
        some = np.array([f > 0 for _, f, _, _ in r], dtype=float)
        false = np.array([f > t for _, f, t, _ in r], dtype=float)
        out["claims"][k] = {
            "worlds_with_a_claim": spread(lambda b, v=some: float(b @ v / b.sum())),
            "worlds_with_a_false_claim": spread(lambda b, v=false: float(b @ v / b.sum())),
        }
    a, b0 = cv["machine2"], cv["checked"]
    out["machine2 / checked"] = {
        "own": spread(lambda b: ratio(a.own(b)[0], b0.own(b)[0])),
        "both at 0.1": spread(lambda b: ratio(a.at_share(0.10, b), b0.at_share(0.10, b))),
    }
    return out


def brief(name: str, r: dict[str, Any]) -> str:
    """The lines that decide."""
    f = lambda v: f"{v[0]:5.2f} [{v[1]:.2f} {v[2]:.2f}]"  # noqa: E731
    heads = ("winners, own setting", "false share, own", "winners at 10% false",
             "worlds with a claim", "with a false one")  # fmt: skip
    out = [
        f"== {name}: {r['worlds']} worlds",
        " " * 15 + "".join(f"{h:23s}" for h in heads).rstrip(),
    ]
    for k in LEAD:
        v, c = r["rules"][k], r["claims"][k]
        cells = (v["winners"], v["false_share"], v["at_share"]["0.1"],
                 c["worlds_with_a_claim"], c["worlds_with_a_false_claim"])  # fmt: skip
        out.append(f"   {k:12s}" + "".join(f"{f(q):23s}" for q in cells).rstrip())
    for old, g in (
        ("today_best", r["gain"]["machine2 / today_best"]),
        ("checked", r["machine2 / checked"]),
    ):
        own, ten = f(g["own"]), f(g["both at 0.1"])
        out.append(f"   machine2 / {old}: at own settings {own}, both at 10% false {ten}")
    return "\n".join(out)


def main(argv: list[str]) -> None:
    if len(argv) < 2 or argv[0] not in ("score", "dev") or (argv[0] == "dev" and len(argv) < 4):
        raise SystemExit(__doc__)
    first = 2 if argv[0] == "score" else 4
    opt = dict(zip(argv[first::2], argv[first + 1 :: 2], strict=True))
    names, truth, folder = source(argv)
    work = Path(opt.get("--work", folder or "machine2-dev"))
    if argv[0] == "dev":
        work = work / f"{argv[1].replace(':', '_')}-{argv[3]}"
    work.mkdir(parents=True, exist_ok=True)
    k, n = (int(v) for v in opt.get("--part", "1/1").split("/"))
    end, tab = time.monotonic() + 60 * float(opt.get("--minutes", 1e9)), mr.own_bar_table()
    for name, how in names[k - 1 :: n]:
        out = work / f"{name}.json"
        if out.exists():
            continue
        if time.monotonic() > end:
            break
        half = out.with_suffix(f".part{k}")
        half.write_text(json.dumps(one(make(how)[0], tab)))
        half.replace(out)
    left = sum(not (work / f"{name}.json").exists() for name, _ in names)
    if left:
        print(f"{len(names) - left} of {len(names)} worlds done; run the same command again")
        return
    groups: dict[str, dict[str, list[sc.Row]]] = {}
    for g, rule, row in rows(names, truth, work):
        groups.setdefault(g, {}).setdefault(rule, []).append(row)
    boot = int(opt.get("--boot", 1000))
    res: dict[str, Any] = {}
    for g, v in groups.items():  # a report of 300 worlds takes about two minutes: keep each one
        v.pop("today_run", None)
        out = work / f"{g.replace(' ', '-').replace('|', 'x')}-{len(v['machine2'])}-{boot}.report"
        if not out.exists():
            if time.monotonic() > end:
                print(f"{len(res)} of {len(groups)} reports done; run the same command again")
                return
            half = out.with_suffix(f".half{k}")
            half.write_text(json.dumps({**sc.report(v, boot), **extra(v, boot)}))
            half.replace(out)
        res[g] = json.loads(out.read_text())
    print("\n".join(brief(g, v) for g, v in res.items()))
    if "--json" in opt:
        Path(opt["--json"]).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
