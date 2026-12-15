"""Report of lane tally-11-open (research/cards/tally-11-open.md): the trace of every draw set
read, check E on open doses, and tally-9's equity readings without W50 and W53-W55, with the
quarterly pair (W56, W59) on its rebuilt draws. Every command installs the lane's audit hook
(`tally11open.guard`) first.

    uv run python -I research/lib/tally11open.py trace     # -> cache trace.json, results check
    uv run python -I research/lib/tally11open.py checkE    # -> cache check-E-open.json
    uv run python -I research/lib/tally11open.py report    # -> results/tally-11-open.md / .json
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import tally2 as t2
import tally9 as t9
import tally11open as to

R2 = t2.R2
PAIR = to.PAIR
GROUPS: dict[str, tuple[str, ...]] = {
    "F2": PAIR, "CAL": PAIR, "J3": (*PAIR, "W38", "W39", "W57"),
    "J3S1": (*PAIR, "W38", "W39", "W57"),
}  # fmt: skip
MONTHLY_NEW = ("R111", "R117", "W121")
MONTHLY_X = (*MONTHLY_NEW, "R114")  # cross-calendar check E (R114: card amendment)
R114_SAME = ("R111", "R117", "W121", "W41")  # tally-8 / tally-r114's same-calendar pairs
QUARTERLY = (*PAIR, "W115")
ANNUAL = ("W38", "W39", "W57", "W41n", "R106b", "R106", "R53", "W64", "R64", "W125")
W125_SAME = ("W38", "W39", "W41n", "R53", "W64", "R64", "R106b", "R106")
NEW9 = (*t9.NEW8, "W125")
ORDER = (*t9.ORDER, "R114")  # R114 added last (tally-r114's reading B)
NEW_ALL = (*NEW9, "R114")
L, M = t9.leaf, "min"
LOO = 0.25
N_MC = 2000


# ------------------------------------------------------------------ reading trees (pure)


def f2b(w115_bound: bool) -> list[Any]:
    """tally-7's fixed factor min(F5, W115), now on the pair: kept if W115 binds with W56 or W59
    (check E on open doses), else two independent factors."""
    return [(M, [L("F2"), L("W115")])] if w115_bound else [L("F2"), L("W115")]


def common_bases(new: Sequence[str], w115_bound: bool) -> dict[str, list[Any]]:
    """tally-9's common-r readings (`tally9_report.common_bases`) with F5 -> F2 and no W50."""
    ind = [L("W38"), L("W39"), L("W57")]
    jst = [L(n) for n in ("W38", "W39", "W41n", "R106b", "R106", "W125") if n in
           ("W38", "W39", "W41n", "R106b") or n in new]  # fmt: skip
    mon = [L(n) for n in MONTHLY_NEW if n in new]
    es2: list[Any] = [(M, [L("F2"), L("W57"), L("W115")]), (M, jst)]
    if mon:
        es2.append((M, mon))
    cal = [(M, [L("CAL"), L("W115")])] if w115_bound else [L("CAL"), L("W115")]
    return {
        "main": [*f2b(w115_bound), *ind, L("W41"), L("W41n"), L("R106b")],
        "without W41": [*f2b(w115_bound), *ind, L("W41n"), L("R106b")],
        "without W41, calibrated": [*cal, *ind, L("W41n"), L("R106b")],
        "without W41, E-S2": es2,
    }


def j3_bases() -> dict[str, list[Any]]:
    return {
        "J3 main": [L("J3"), L("R106b")],
        "J3 S1": [L("J3S1"), L("R106b")],
        "tally-2 calibrated eight": [L("CAL"), L("W38"), L("W39"), L("W57"), L("R106b")],
    }


def ir_bases(add_eq: Sequence[str], new: Sequence[str], w115_bound: bool) -> dict[str, list[Any]]:
    """tally-9's IR readings (`tally9_report.ir_bases`) with F5 -> F2 and no W50."""
    ind = [L(n) for n in ("W38", "W39", "W57", "W41", "W41n")]
    nw41 = [x for x in ind if x[1] != "W41"]
    adds = [L(n) for n in add_eq]
    jst_add = [n for n in ("W64", "R53") if n in add_eq]
    rest = [L(n) for n in add_eq if n not in jst_add]
    jst = [L(n) for n in ("W38", "W39", "W41n", "W41", *jst_add, "R106b")]
    jst += [L(n) for n in ("R106", "W125") if n in new]
    mon = [L(n) for n in MONTHLY_NEW if n in new]
    es2: list[Any] = [(M, [L("F2"), L("W57"), L("W115")]), (M, jst), *rest]
    if mon:
        es2.append((M, mon))
    b = f2b(w115_bound)
    return {
        "equity main (eleven)": [*b, *ind, L("R106b")],
        "equity without W41 (ten)": [*b, *nw41, L("R106b")],
        "equity with additions": [*b, *ind, *adds, L("R106b")],
        "equity with additions, without W41": [*b, *nw41, *adds, L("R106b")],
        "equity with additions, E-S2": es2,
    }


def leaves(node: Any) -> set[str]:
    if node[0] == "leaf":
        return {node[1]}
    out: set[str] = set()
    for c in node[1]:
        out |= leaves(c)
    return out


def curves(bases: Mapping[str, list[Any]], q: Mapping[str, np.ndarray], new: Sequence[str],
           bound: Sequence[tuple[str, str]]) -> dict[str, np.ndarray]:  # fmt: skip
    out = {}
    for k, base in bases.items():
        nn = [n for n in ORDER if n in new]
        out[k] = t9.evaluate(t9.build(base, nn, bound, GROUPS), q)
    return out


def change(new: float, old: float) -> float:
    if not (math.isfinite(new) and math.isfinite(old)) or old == 0:
        return math.nan
    return new / old - 1.0


def tightens(new: float, old: float, tol: float = 1e-12) -> bool:
    """A reading tightens when its ruled-out level (r95 or IR95) falls."""
    return math.isfinite(new) and math.isfinite(old) and new < old - tol


def drop_out(pairs: Sequence[tuple[str, str]]) -> list[tuple[str, str]]:
    return [(a, b) for a, b in pairs if a not in to.OUT and b not in to.OUT]


# ------------------------------------------------------------------ trace (needs the cache)

# gate set -> (design loader key, [(cache folder, glob)])
DRAWS: dict[str, list[tuple[str, str]]] = {
    "W56, W59 (rebuilt)": [
        (to.LANE, "q2-W5[69]-J-[0-9][0-9][0-9].npz"),
        (to.LANE, "q2-W5[69]-J3-[0-9][0-9][0-9].npz"),
    ],
    "W38": [
        ("tally-1", "W38-PS-[0-9][0-9][0-9].npz"),
        ("tally-joint-1", "W38-J3-[0-9][0-9][0-9].npz"),
        ("tally-5", "A-W38.npz"),
    ],
    "W39": [
        ("panel-power-1", "W39-PS-[0-9][0-9][0-9].npz"),
        ("tally-joint-1", "W39-J3-[0-9][0-9][0-9].npz"),
        ("tally-5", "A-W39.npz"),
    ],
    "W57": [("tally-1", "W57-PS-[0-9][0-9][0-9].npz"), ("tally-5", "A-W57.npz")],
    "W41": [("tally-6", "W41-PS-[0-9][0-9][0-9].npz"), ("tally-5", "A-W41.npz")],
    "W41n": [
        ("tally-6", "W41n-PS-[0-9][0-9][0-9].npz"),
        ("tally-6", "W41n-J3-[0-9][0-9][0-9].npz"),
        ("tally-5", "A-W41n.npz"),
    ],
    "W115": [
        ("tally-calendar-adapters", "W115-[0-9][0-9][0-9].npz"),
        ("tally-calendar-adapters", "A-W115.npz"),
    ],
    "W115 (k = 0 draws, decomposition only)": [
        ("tally-7", "W115-[0-9][0-9][0-9].npz"),
        ("tally-7", "A-W115.npz"),
    ],
    "R106b": [("tally-7", "R106b-[0-9][0-9][0-9].npz"), ("tally-7", "A-R106b.npz")],
    "R106": [
        ("tally-8", "R106-[0-9][0-9][0-9].npz"),
        ("tally-8", "A-R106.npz"),
        ("tally-8", "dose-R106.json"),
    ],
    "R111": [
        ("tally-8", "R111-[0-9][0-9][0-9].npz"),
        ("tally-8", "A-R111.npz"),
        ("tally-8", "dose-R111.json"),
    ],
    "R117": [
        ("tally-calendar-adapters", "R117-[0-9][0-9][0-9].npz"),
        ("tally-calendar-adapters", "A-R117.npz"),
        ("tally-8", "dose-R117.json"),
    ],
    "R117 (k = 0 draws, decomposition only)": [
        ("tally-8", "R117-[0-9][0-9][0-9].npz"),
        ("tally-8", "A-R117.npz"),
    ],
    "R114": [
        ("tally-r114", "R114-[0-9][0-9][0-9].npz"),
        ("tally-r114", "A-R114.npz"),
        ("tally-8", "dose-R114.json"),
    ],
    "W121": [
        ("tally-8", "W121-[0-9][0-9][0-9].npz"),
        ("tally-8", "A-W121.npz"),
        ("tally-8", "dose-W121.json"),
    ],
    "W125": [
        ("tally-9", "W125-[0-9][0-9][0-9].npz"),
        ("tally-9", "A-W125.npz"),
        ("tally-9", "dose-W125.json"),
    ],
    "R53": [("tally-5", "R53-[0-9][0-9][0-9].npz"), ("tally-5", "A-R53.npz")],
    "W64": [("tally-5", "W64-[0-9][0-9][0-9].npz"), ("tally-5", "A-W64.npz")],
    "R64": [("tally-5", "R64-[0-9][0-9][0-9].npz"), ("tally-5", "A-R64.npz")],
    "shared": [
        ("tally-8", "check-ok.json"),
        ("tally-5", "check-ok.json"),
        ("tally-9", "hmap.json"),
    ],
}
BUILDER: dict[str, str] = {
    "W56, W59 (rebuilt)": "tally11open.open_designs (houseval1, wide34, hhcredit1.load_rets)",
    "W38": "tally1.load (dksmallt1, panelsnull2)",
    "W39": "panelpower1.load (dksmallt1, panelsnull2)",
    "W57": "tally1.load -> paneldksize1.load_gate W57 branch (wide33, patentgate1.load_rets)",
    "W41": "tally3.load (panelsnull2)",
    "W41n": "tally3.load (panelsnull2)",
    "W115": "tallycaladapt.build_w115 (lendstd1)",
    "W115 (k = 0 draws, decomposition only)": "tally7.load_w115 (lendstd1)",
    "R106b": "tally7.load_r106b",
    "R106": "tally8.load_new R106",
    "R111": "tally8.load_new R111",
    "R117": "tallycaladapt.build_r117 (ecindustryrep1, sentimenteu1)",
    "R117 (k = 0 draws, decomposition only)": "tally8.load_new R117",
    "R114": "tallyr114.build",
    "W121": "tally8.load_new W121",
    "W125": "tally9.load_w125 (investratexc1)",
    "R53": "tally5.src_r53",
    "W64": "tally5.src_w64",
    "R64": "tally5.src_r64",
}


def _loader(key: str) -> Callable[[], Any]:  # pragma: no cover - needs the cache
    import panelpower1 as pp
    import tally1 as t1
    import tally3 as t3
    import tally5 as t5
    import tally7 as t7
    import tally8 as t8
    import tallycaladapt as tca
    import tallyr114 as tr

    table: dict[str, Callable[[], Any]] = {
        "W115 (k = 0 draws, decomposition only)": t7.load_w115,
        "R117 (k = 0 draws, decomposition only)": lambda: t8.load_new("R117"),
        "R114": tr.build,
        "W56, W59 (rebuilt)": to.open_designs, "W38": lambda: t1.load("W38"),
        "W39": lambda: pp.load("W39"), "W57": lambda: t1.load("W57"),
        "W41": lambda: t3.load("W41"), "W41n": lambda: t3.load("W41n"),
        "W115": tca.build_w115, "R106b": t7.load_r106b,
        "R106": lambda: t8.load_new("R106"), "R111": lambda: t8.load_new("R111"),
        "R117": tca.build_r117, "W121": lambda: t8.load_new("W121"),
        "W125": t9.load_w125, "R53": t5.src_r53, "W64": t5.src_w64, "R64": t5.src_r64,
    }  # fmt: skip
    return table[key]


def trace1(key: str) -> None:  # pragma: no cover - needs the cache
    """One gate's design loader under the audit hook (fresh process): prints the input folders
    it opened under the cache root as JSON."""
    to.guard()
    try:
        _loader(key)()
        err = None
    except to.P8AuditError as e:
        err = str(e)
    folders = sorted({"/".join(Path(p).parts[:2]) for p in to.OPENED
                      if not Path(p).parts[0].startswith(("tally-", to.LANE))})  # fmt: skip
    print("TRACE1 " + json.dumps({"key": key, "inputs": folders, "refused": err}))


def trace() -> None:  # pragma: no cover - needs the cache
    """The trace table (card Part B): per gate set the draw files, their sha256 and the input
    folders its design loader opened (each in a fresh process under the hook)."""
    import hhcredit1 as hc

    to.guard()
    root = Path(os.path.expanduser(str(hc.cache())))
    res: dict[str, Any] = {}
    manifest: dict[str, str] = {}
    env = {k: v for k, v in os.environ.items() if k != "GRIMSTRADE_P8_REPRODUCE"}
    for key, globs in DRAWS.items():
        files: list[Path] = []
        for folder, pat in globs:
            files += sorted((root / folder).glob(pat))
        hs = []
        for f in files:
            h = to.sha256_file(f)
            manifest[f.relative_to(root).as_posix()] = h
            hs.append(h)
        ent: dict[str, Any] = {"globs": [f"{a}/{b}" for a, b in globs], "files": len(files),
                               "set_sha256": to.set_hash(hs)}  # fmt: skip
        if key in BUILDER:
            out = subprocess.run(
                [sys.executable, "-I", str(Path(__file__).resolve().parent / "tally11open.py"),
                 "trace1", key], capture_output=True, text=True, env=env, check=False,
            )  # fmt: skip
            line = [x for x in out.stdout.splitlines() if x.startswith("TRACE1 ")]
            got = json.loads(line[-1][7:]) if line else {"inputs": [], "refused": out.stderr[-400:]}
            ent.update({"builder": BUILDER[key], "inputs": got["inputs"],
                        "refused": got["refused"]})  # fmt: skip
        res[key] = ent
        print(key, ent["files"], ent.get("refused"), flush=True)
    (to.cache_dir() / "trace.json").write_text(json.dumps(res, indent=1))
    with open(to.cache_dir() / "manifest-read.jsonl", "w") as fh:
        for k, v in manifest.items():
            fh.write(json.dumps({"file": k, "sha256": v}) + "\n")
    print(render_trace(res))


def render_trace(res: Mapping[str, Any]) -> str:
    L2 = ["## Trace of every draw set read (before any rate)", "",
          "| Gate set | draw files (cache folder / glob) | files | sha256 of the sorted per-file "
          "sha256 list | design built by | input folders its loader opened (cache root) | "
          "P8 path refused? |", "|---|---|---:|---|---|---|---|"]  # fmt: skip
    for k, v in res.items():
        L2.append(f"| {k} | {'; '.join(v['globs'])} | {v['files']} | `{v['set_sha256'][:16]}...` "
                  f"| {v.get('builder', '-')} | {', '.join(v.get('inputs', [])) or '-'} | "
                  f"{'none' if not v.get('refused') else 'YES: ' + v['refused']} |")  # fmt: skip
    return "\n".join(L2) + "\n"


# ------------------------------------------------------------------ check E on open doses


def all_doses() -> dict[str, dict[str, dict[int, float]]]:  # pragma: no cover - needs the cache
    """tally-9's `all_doses` without W50 and the five; the pair from the open loader."""
    import tally3 as t3
    import tally7 as t7
    import tally8 as t8
    import tally9_report as r9

    out: dict[str, dict[str, dict[int, float]]] = {}
    out.update(t8.old_doses())
    for n in (*MONTHLY_X, "R106"):
        out[n] = r9.monthly_iso(n)
    w = json.loads((t9.cache_dir() / "dose-W125.json").read_text())
    out["W125"] = {c: {int(k) + 1: float(v) for k, v in s.items()} for c, s in w.items()}
    out["W57"] = t8.by_iso3(t7.jst_dose("W57"))
    t7.set_quarter_offset()
    ds, _ = to.open_designs()
    for n in PAIR:
        d = ds[n]
        out[n] = {t7.iso3(c): {t7.to_qi(int(d.p.q0 + i)): v for i, v in s.items()}
                  for c, s in t7._cols(d).items()}  # fmt: skip
    out["W115"] = t8.by_iso3(t7.load_w115().extra["dose"])
    _ = t3
    return out


def checkE() -> None:  # pragma: no cover - needs the cache
    import tally3 as t3

    to.guard()
    ds = all_doses()
    res: dict[str, Any] = {}

    def add(a: str, b: str, da: Any, db: Any, kind: str, sens: Sequence[Any] = ()) -> None:
        rho, n = t3.dict_corr(da, db)
        sv = [t3.dict_corr(x, y) for x, y in sens]
        res[f"{a}~{b}"] = {"rho": rho, "n": n, "how": t9.combine_e(rho, n), "kind": kind,
                           "sens": [[r, k] for r, k in sv],
                           "sens_bound": [t9.combine_e(r, k) for r, k in sv]}  # fmt: skip

    for o in PAIR:
        add("W115", o, ds["W115"], ds[o], "same calendar (quarterly; tally-7's fixed factor)")
    for o in W125_SAME:
        add("W125", o, ds["W125"], ds[o], "same calendar (annual)")

    def agg(name: str, months: int) -> tuple[Any, list[Any]]:
        need = 3 if months == 3 else 9
        main = t9.to_period(ds[name], months, need)
        sens = [t9.to_period(ds[name], months, need, last_only=True),
                t9.to_period(ds[name], months, need, move=1),
                t9.to_period(ds[name], months, need, move=-1)]  # fmt: skip
        return main, sens

    for o in R114_SAME:
        add("R114", o, ds["R114"], ds[o], "same calendar (monthly)")
    for mname in MONTHLY_X:
        mq, sq = agg(mname, 3)
        for o in QUARTERLY:
            add(mname, o, mq, ds[o], "monthly -> quarterly", [(s, ds[o]) for s in sq])
        my, sy = agg(mname, 12)
        for o in ANNUAL:
            add(mname, o, my, ds[o], "monthly -> annual", [(s, ds[o]) for s in sy])
    wy, swy = agg("W41", 12)
    add("W125", "W41", ds["W125"], wy, "monthly -> annual", [(ds["W125"], s) for s in swy])
    # tally-9's recorded values for the same pairs (a check of the open doses)
    rec9 = json.loads((t9.RESULTS / "tally-9.json").read_text())["check_E"]
    for k, v in res.items():
        r = rec9.get(k) or REC114.get(k)
        v["tally9_rho"] = r["rho"] if r else None
        v["tally9_n"] = r["n"] if r else None
    (to.cache_dir() / "check-E-open.json").write_text(json.dumps(res, default=float, indent=1))
    print(render_checkE(res))


def render_checkE(res: Mapping[str, Any]) -> str:
    L2 = ["## Check E on open doses (abs(rho) >= 0.20 on >= 30 cells binds)", "",
          "| Gate | with | kind | rho | cells | combination | recorded (tally-7 / tally-9) | "
          "sensitivities rho (cells) |", "|---|---|---|---:|---:|---|---|---|"]  # fmt: skip
    for k, v in res.items():
        a, b = k.split("~")
        sens = "; ".join(f"{r:+.2f} ({n})" if math.isfinite(r) else f"- ({n})"
                         for r, n in v["sens"]) or "-"  # fmt: skip
        rho = f"{v['rho']:+.3f}" if math.isfinite(v["rho"]) else "-"
        how = v["how"] + (" (a sensitivity binds)" if "bound" in v["sens_bound"]
                          and v["how"] != "bound" else "")  # fmt: skip
        rec = (f"{v['tally9_rho']:+.3f} ({v['tally9_n']})" if v.get("tally9_rho") is not None
               and math.isfinite(v["tally9_rho"]) else REC7.get(k, "-"))  # fmt: skip
        L2.append(f"| {a} | {b} | {v['kind']} | {rho} | {v['n']} | {how} | {rec} | {sens} |")
    return "\n".join(L2) + "\n"


# tally-7's recorded check E of W115 with the pair (results/tally-7-check.md)
REC7 = {"W115~W56": "+0.201 (232)", "W115~W59": "-0.137 (232)"}
# tally-r114's recorded check E (research/tally-r114.md)
REC114 = {
    "R114~R117": {"rho": 0.574, "n": 5534},
    "R114~R111": {"rho": -0.313, "n": 272},
    "R114~W39": {"rho": 0.377, "n": 34},
    "R114~R53": {"rho": -0.285, "n": 36},
}


# ------------------------------------------------------------------ report (needs the cache)


def pair_curves() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """F2 (J draws), its independent product, the J3-draw marginals, J3 curves (pair x JST
    cluster x W57), and the pair's rule (d) booleans for MC and IR."""
    import tally6 as t6
    import tallyjoint1 as tj

    zj = to.load_pair("J")
    zj3 = to.load_pair("J3")
    pj = {n: t2.rule_d(zj[n], 2) for n in PAIR}
    pj3 = {n: t2.rule_d(zj3[n], 2) for n in PAIR}
    jst = {n: tj.load_joint(n, "J3") for n in ("W38", "W39")}
    jst["W41n"] = t6.load_npz(t6.NEW, "W41n-J3")
    nj = min(v["t"].shape[1] for v in jst.values())
    pjst = {n: t2.rule_d({k: (x[:, :nj] if x.ndim > 1 else x) for k, x in jst[n].items()},
                         tj.need(n)) for n in ("W38", "W39")}  # fmt: skip
    w57 = t2.rule_d(tj.load_own("W57")[0], tj.need("W57"))
    return {"zj": zj, "zj3": zj3, "pj": pj, "pj3": pj3, "pjst": pjst, "w57": w57, "n_jst": nj}


def q_pair(pj: Mapping[str, np.ndarray], pj3: Mapping[str, np.ndarray],
           pjst: Mapping[str, np.ndarray], w57: np.ndarray) -> dict[str, np.ndarray]:  # fmt: skip
    """Fine-grid fail curves: F2, CAL (F2 calibrated to the J3 own-span marginals), J3, J3S1."""
    import tallyjoint1 as tj

    f2 = t2.on_fine(tj.all_fail(pj, PAIR), R2)
    f2i = t2.on_fine(np.prod([1 - pj[n].mean(axis=1) for n in PAIR], axis=0), R2)
    marg = [t2.on_fine(pj3[n].mean(axis=1), R2) for n in PAIR]
    cal = t2.calibrate(f2, f2i, marg)
    f2j3 = t2.on_fine(tj.all_fail(pj3, PAIR), R2)
    fj = t2.on_fine(tj.all_fail(pjst, ("W38", "W39")), R2)
    q57 = 1 - t2.on_fine(w57.mean(axis=1), t2.R1)
    return {"F2": f2, "F2_ind": f2i, "CAL": cal, "J3": f2j3 * fj * q57,
            "J3S1": np.minimum(f2j3, q57) * fj, "F2_J3": f2j3}  # fmt: skip


def report() -> None:  # pragma: no cover - needs the cache
    import tally3 as t3
    import tally4 as t4
    import tally5 as t5
    import tally6 as t6
    import tally7_report as r7
    import tally8_report as r8
    import tally9_report as r9
    import tallycaladapt as tca
    import tallyr114_report as rr

    to.guard()
    t6.use(t6.NEW)
    js9 = json.loads((t3.RESULTS / "tally-9.json").read_text())
    before = {r["name"]: r["horizon-matched"] for r in js9["readings"]}
    before_ord = {r["name"]: r["+ W125, cross-calendar E"] for r in js9["readings"]}
    before_nc = {r["name"]: r["HM + W125, tally-8 E"] for r in js9["readings"]}
    ce = json.loads((to.cache_dir() / "check-E-open.json").read_text())
    trace = json.loads((to.cache_dir() / "trace.json").read_text())
    if any(v.get("refused") for v in trace.values()):
        raise SystemExit("trace: a loader touched a refused path; see trace.json")
    hj = json.loads((t9.cache_dir() / "hmap.json").read_text())
    ce8 = json.loads((t8_cache() / "check-ok.json").read_text())["check_E"]
    b8_all = r9.bound_of(ce8)
    b8 = drop_out(b8_all)
    if b8 != b8_all:
        raise SystemExit("tally-8's check E holds a pair with W50 / W53-W55 (card: stop)")
    w115_bound = any(ce[f"W115~{n}"]["how"] == "bound" for n in PAIR)
    b_same = r9.bound_of({k: v for k, v in ce.items() if v["kind"].startswith("same calendar (a")
                          or v["kind"].startswith("same calendar (m")})  # fmt: skip
    b_cross = r9.bound_of({k: v for k, v in ce.items() if not v["kind"].startswith("same")})
    bd = b8 + b_same + b_cross
    bd_nc = b8 + b_same  # cross-calendar links ignored (tally-9's lower end, post hoc)
    js: dict[str, Any] = {
        "bound_tally8": b8,
        "bound_same": b_same,
        "bound_cross": b_cross,
        "w115_bound": w115_bound,
        "out": list(to.OUT),
        "pair": list(PAIR),
    }
    # ---- fail curves and IR mixes shared by both sets
    pc = pair_curves()
    qp = q_pair(pc["pj"], pc["pj3"], pc["pjst"], pc["w57"])
    po = {n: 1 - t2.on_fine(t2.rule_d(t2.load_outside(n), t2.need(n)).mean(axis=1), t2.R1)
          for n in t2.OUTSIDE}  # fmt: skip
    qe = {n: 1 - t2.on_fine(t2.rule_d(t3.load_draws(f"{n}-PS"), t3.need(n)).mean(axis=1), R2)
          for n in ("W41", "W41n")}  # fmt: skip
    newp7_k0 = r7.new_passes()  # W115, R106b (tally-7, k = 0 adapter)
    newp8_k0 = r8.new_passes8()  # R106, R111, R117 (k = 0 adapter), W121
    w125 = r9.w125_passes()
    sets = {
        # main (card amendment): one yardstick, R114 in
        "open": ({**newp7_k0, "W115": tca.passes("W115")},
                 {**newp8_k0, "R117": tca.passes("R117"), "W125": w125, "R114": rr.r114_passes()},
                 list(NEW_ALL)),
        # decomposition: the custody drop alone (tally-9's draws for R117 / W115, no R114)
        "custody only": (newp7_k0, {**newp8_k0, "W125": w125}, list(NEW9)),
    }  # fmt: skip
    hm = r9.hm_objects(hj)
    t4js = json.loads((t3.RESULTS / "tally-4.json").read_text())
    okb = json.loads((t5.cache_dir() / "check-ok.json").read_text())
    added = [n for n in t5.ADDED if okb.get(n)]
    add_eq = [n for n in t5.ADD_EQ if n in added]
    mix0: dict[str, np.ndarray] = {}
    for n in (*t2.OUTSIDE, "W41", "W41n", *add_eq):
        g = t5.load_tg(n, t4js)
        nc = g.t.shape[1]
        dl = t5.delta_scaled(g.t[:, :nc], g.rho["T4"][:nc])
        mix0[n] = t4.mixed(g.passes[:, :nc], t4.ir_map(dl, g.grid, g.years))
    yrs = pair_years()
    for n in PAIR:
        t = pc["zj"][n]["t"]
        mix0[n] = t4.mixed(pc["pj"][n], t4.ir_map(t5.delta_scaled(t, np.ones(t.shape[1])), R2,
                                                   yrs[n]["years"]))  # fmt: skip
    js["pair_years"] = yrs

    def mix_of(newp: Mapping[str, Any]) -> dict[str, np.ndarray]:
        out = dict(mix0)
        for n, v in newp.items():
            t = v["z"]["t"]
            out[n] = t4.mixed(v["passes"], t4.ir_map(t5.delta_scaled(t, np.ones(t.shape[1])),
                                                      R2, v["years"]))  # fmt: skip
        return out

    def ir_q(mx: Mapping[str, np.ndarray], drop: str | None = None) -> dict[str, np.ndarray]:
        q = {n: 1 - v.mean(axis=1) for n, v in mx.items()}
        keep = [n for n in PAIR if n != drop]
        q["F2"] = t4.fail_joint([mx[n] for n in keep]).mean(axis=1)
        if drop is not None and drop not in PAIR:
            q[drop] = np.ones_like(q["F2"])
        return q

    def q_of(newp7: Mapping[str, Any], newp: Mapping[str, Any],
             qpp: Mapping[str, np.ndarray] = qp) -> dict[str, np.ndarray]:  # fmt: skip
        qf: dict[str, np.ndarray] = {**po, **qe, **{k: qpp[k] for k in ("F2", "CAL", "J3", "J3S1")}}
        qf.update({n: r8.fine_q(v) for n, v in newp7.items()})
        qf.update({n: r8.fine_q(v) for n, v in newp.items()})
        return qf

    jb = j3_bases()
    res_sets: dict[str, dict[str, tuple[float, float]]] = {}
    keep: dict[str, Any] = {}
    for tag, (newp7, newp, new) in sets.items():
        one = [n for n in new if n in t9.ONE_YEAR]
        qf = q_of(newp7, newp)
        qa = r9.carried(qf, hm)
        cb = common_bases(new, w115_bound)
        for k, b in {**cb, **jb}.items():
            if leaves(t9.build(b, [n for n in ORDER if n in new], bd, GROUPS)) & set(to.OUT):
                raise SystemExit(f"{k}: a W50 / W53-W55 leaf")
        vals: dict[str, tuple[float, float]] = {}
        ca, co = curves(cb, qa, new, bd), curves(cb, qf, new, bd)
        for k in cb:
            for lv in ("r95", "r90"):
                vals[f"{k} / {lv}"] = (r7.r_of(ca[k])[lv], r7.r_of(co[k])[lv])
        nn = [n for n in new if n != "R111"]
        xb = {"x": common_bases(nn, w115_bound)["without W41"]}
        xa, xo = curves(xb, qa, nn, bd)["x"], curves(xb, qf, nn, bd)["x"]
        for lv in ("r95", "r90"):
            vals[f"without W41, new gates without R111 (post hoc) / {lv}"] = (
                r7.r_of(xa)[lv],
                r7.r_of(xo)[lv],
            )
        jc = curves(jb, qf, one, bd)
        for k in jb:
            for lv in ("r95", "r90"):
                v = r7.r_of(jc[k])[lv]
                vals[f"{k} / {lv}"] = (v, v)
        cn, jn = curves(cb, qa, new, bd_nc), curves(jb, qf, one, bd_nc)
        nc_vals = {f"{k} / {lv}": r7.r_of(c[k])[lv] for c, ks in ((cn, cb), (jn, jb))
                   for k in ks for lv in ("r95", "r90")}  # fmt: skip
        keep.setdefault("nocross", {})[tag] = nc_vals
        mix = mix_of({**newp7, **newp})
        ib = ir_bases(add_eq, new, w115_bound)
        ic = curves(ib, ir_q(mix), new, bd)
        for k in ib:
            for lv in ("IR95", "IR90"):
                v = r7.ir_of(ic[k])[lv]
                vals[f"{k} / {lv}"] = (v, v)
        res_sets[tag] = vals
        keep[tag] = {"qf": qf, "qa": qa, "mix": mix, "new": new, "one": one, "ca": ca,
                     "ic": ic, "ib": ib, "newp": newp, "newp7": newp7}  # fmt: skip
    rows: list[dict[str, Any]] = []
    for name, (aft, ordv) in res_sets["open"].items():
        ir = "/ IR" in name
        fam = ("equity IR" if ir else "J3 / tally-2 set" if name.startswith(("J3", "tally-2"))
               else "equity common r")  # fmt: skip
        cu = res_sets["custody only"][name]
        rows.append({"fam": fam, "name": name, "tally9": before.get(name, math.nan),
                     "tally9_ordinary": before_ord.get(name, math.nan), "after": aft,
                     "after_ordinary": ordv, "custody_only": cu[0], "ir": ir,
                     "tally9_nocross": before_nc.get(name, math.nan),
                     "after_nocross": keep["nocross"]["open"].get(name, math.nan),
                     "change": change(aft, before.get(name, math.nan)),
                     "change_custody": change(cu[0], before.get(name, math.nan)),
                     "tightens": tightens(aft, before.get(name, math.nan)),
                     "tightens_custody": tightens(cu[0], before.get(name, math.nan))})  # fmt: skip
    js["readings"] = rows
    js["tightened"] = [r["name"] for r in rows if r["tightens"]]
    js["tightened_custody"] = [r["name"] for r in rows if r["tightens_custody"]]
    js["pair"] = {n: {"J": [float(x) for x in pc["pj"][n].mean(axis=1)],
                      "J3": [float(x) for x in pc["pj3"][n].mean(axis=1)],
                      "draws_J": int(pc["pj"][n].shape[1]),
                      "draws_J3": int(pc["pj3"][n].shape[1])} for n in PAIR}  # fmt: skip
    js["F2"] = {k: [float(np.interp(r, t2.R_FINE, qp[k])) for r in R2] for k in
                ("F2", "F2_ind", "CAL", "F2_J3")}  # fmt: skip
    # ---- Monte Carlo error and leave one out (main set)
    m = keep["open"]
    new, one, mix, ib = m["new"], m["one"], m["mix"], m["ib"]
    resampled = {**m["newp"], "W115": m["newp7"]["W115"]}
    rng = np.random.default_rng([t9.SEED, 11, 99])
    mc: dict[str, list[float]] = {
        "HM common r without W41": [],
        "common r without W41": [],
        "J3 main": [],
        "IR with additions": [],
        "IR eleven": [],
    }
    cbw = common_bases(new, w115_bound)["without W41"]
    nj = pc["pj"][PAIR[0]].shape[1]
    nj3 = pc["pj3"][PAIR[0]].shape[1]
    for _ in range(N_MC):
        m2 = dict(mix)
        ij, ij3 = rng.integers(0, nj, nj), rng.integers(0, nj3, nj3)
        qb = q_pair(
            {n: v[:, ij] for n, v in pc["pj"].items()},
            {n: v[:, ij3] for n, v in pc["pj3"].items()},
            pc["pjst"],
            pc["w57"],
        )
        qq = dict(m["qf"])
        for k in ("F2", "CAL", "J3", "J3S1"):
            qq[k] = qb[k]
        for n in PAIR:
            m2[n] = mix[n][:, ij]
        for n, vv in resampled.items():
            idx = rng.integers(0, vv["passes"].shape[1], vv["passes"].shape[1])
            qq[n] = 1 - t2.on_fine(vv["passes"][:, idx].mean(axis=1), R2)
            m2[n] = mix[n][:, idx]
        qqa = r9.carried(qq, hm)
        mc["HM common r without W41"].append(r7.r_of(curves({"x": cbw}, qqa, new, bd)["x"])["r95"])
        mc["common r without W41"].append(r7.r_of(curves({"x": cbw}, qq, new, bd)["x"])["r95"])
        mc["J3 main"].append(r7.r_of(curves({"x": jb["J3 main"]}, qq, one, bd)["x"])["r95"])
        icv = curves({k: ib[k] for k in ("equity main (eleven)", "equity with additions")},
                     ir_q(m2), new, bd)  # fmt: skip
        mc["IR with additions"].append(r7.ir_of(icv["equity with additions"])["IR95"])
        mc["IR eleven"].append(r7.ir_of(icv["equity main (eleven)"])["IR95"])
    js["mc"] = {k: [float(np.quantile(x, a)) for a in (0.05, 0.5, 0.95)] for k, x in mc.items()}
    js["mc_resampled"] = [*PAIR, *resampled]
    js["mc_tally9"] = js9["mc"]
    loo: dict[str, dict[str, float]] = {}
    qa = m["qa"]
    base_hm = r7.r_of(m["ca"]["without W41"])["r95"]
    d1 = {}
    for g in ["F2", "W115", "W38", "W39", "W57", "W41n", "R106b", *new]:
        qd = dict(qa)
        qd[g] = np.ones_like(qa["F2"])
        d1[g] = r7.r_of(curves({"x": cbw}, qd, new, bd)["x"])["r95"]
    loo["HM common r without W41"] = d1
    for tag in ("equity main (eleven)", "equity with additions"):
        dd = {}
        gl = [*PAIR, "W38", "W39", "W57", "W41", "W41n",
              *(add_eq if "additions" in tag else []), "W115", "R106b", *new]  # fmt: skip
        for g in gl:
            icv = curves({tag: ib[tag]}, ir_q(mix, g), new, bd)
            dd[g] = r7.ir_of(icv[tag])["IR95"]
        loo[tag] = dd
    bases_loo = {
        "HM common r without W41": base_hm,
        **{
            t: r7.ir_of(m["ic"][t])["IR95"]
            for t in ("equity main (eleven)", "equity with additions")
        },
    }
    js["loo"], js["loo_base"] = loo, bases_loo
    js["carried"] = {t: [g for g, x in d.items() if x > (1 + LOO) * bases_loo[t]]
                     for t, d in loo.items()}  # fmt: skip
    js["loo_tally9"] = {"base": js9["loo_base"], "carried": js9["carried"]}
    js["trace"] = trace
    js["checkE"] = ce
    js["opened_folders"] = sorted({Path(p).parts[0] for p in to.OPENED})
    (t3.RESULTS / f"{to.LANE}.json").write_text(json.dumps(js, default=float, indent=1))
    txt = render(js)
    (t3.RESULTS / f"{to.LANE}.md").write_text(txt)
    print(txt)


def t8_cache() -> Path:  # pragma: no cover - needs the cache
    import tally8 as t8

    return t8.cache_dir()


def pair_years() -> dict[str, dict[str, float]]:  # pragma: no cover - needs the cache
    """Years of each rebuilt gate on tally-4's map: distinct decision quarters of the k = 0 rows
    / 4, against tally-4's recorded value."""
    import gatenull5 as g5
    import tally3 as t3

    ds, _ = to.open_designs()
    t4js = json.loads((t3.RESULTS / "tally-4.json").read_text())
    out = {}
    for n in PAIR:
        d = ds[n]
        s = g5.sub(d.p, 0)
        yrs = float(len(np.unique(d.p.d[s.keep]))) / 4
        out[n] = {"years": yrs, "tally4": float(t4js["per_gate"][n]["years"])}
    return out


def fmt(x: float, ir: bool) -> str:
    if not math.isfinite(x):
        return "not reached" if ir else ("> 4%" if math.isinf(x) else "-")
    return f"{x:.3f}" if ir else f"{100 * x:.2f}%"


def fchg(x: float) -> str:
    return "-" if not math.isfinite(x) else f"{100 * x:+.0f}%"


def render(js: Mapping[str, Any]) -> str:  # pragma: no cover - formatting only
    L2 = [f"# tally-11-open: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
          "Card `research/cards/tally-11-open.md`; checks and trace "
          "`results/tally-11-open-check.md`. Post hoc re-reading forced by a data-custody rule, "
          "not a new test. Out (bound, custody): W50, W53, W54, W55. The pair W56, W59 on rebuilt "
          "open draws (1,000 J and 1,000 J3 draws each); R117 and W115 on their per-calendar "
          "draws (#546), R114 in on its own; every other gate on its stored draws.", "",
          f"Bindings: tally-8 {js['bound_tally8']}; same calendar (W125, R114) "
          f"{js['bound_same'] or 'none'};"
          f" cross-calendar {js['bound_cross'] or 'none'}; W115 with the pair: "
          f"{'bound (min(F2, W115) kept)' if js['w115_bound'] else 'independent'}.", "",
          "## Before / after (tally-9 recorded, provisional, against this re-tally)", "",
          "Common r readings horizon-matched (tally-9's headline column); J3 and IR need no map. "
          "**TIGHTENS** = the ruled-out level falls.", "",
          "| Family | Reading | tally-9 | **this re-tally** | change | tightens? | custody drop "
          "alone (tally-9's R117 / W115 draws, no R114) | change | ordinary (no map): tally-9 / "
          "now | cross-calendar links ignored (post hoc): tally-9 / now |",
          "|---|---|---:|---:|---:|---|---:|---:|---|---|"]  # fmt: skip
    for r in js["readings"]:
        ir = r["ir"]
        L2.append(
            f"| {r['fam']} | {r['name']} | {fmt(r['tally9'], ir)} | "
            f"**{fmt(r['after'], ir)}** | {fchg(r['change'])} | "
            f"{'**TIGHTENS**' if r['tightens'] else 'no'} | "
            f"{fmt(r['custody_only'], ir)}{' (tightens)' if r['tightens_custody'] else ''} | "
            f"{fchg(r['change_custody'])} | "
            f"{fmt(r['tally9_ordinary'], ir)} / {fmt(r['after_ordinary'], ir)} | "
            f"{fmt(r['tally9_nocross'], ir)} / {fmt(r['after_nocross'], ir)} |"
        )
    L2 += [
        "",
        f"Tightened (main): {', '.join(js['tightened']) or 'none'}. Tightened (custody "
        f"drop alone): {', '.join(js['tightened_custody']) or 'none'}.",
        "",
    ]
    L2 += ["## The rebuilt pair (rule (d) pass rate, %, on r 0 / 0.25 / 0.5 / 0.75 / 1 / 1.25 / "
           "1.5 / 2 / 3 / 4%)", "", "| Gate | construction | draws | pass rates |",
           "|---|---|---:|---|"]  # fmt: skip
    for n, v in js["pair"].items():
        for c in ("J", "J3"):
            L2.append(
                f"| {n} | {c} | {v['draws_' + c]} | "
                + ", ".join(f"{100 * x:.1f}" for x in v[c])
                + " |"
            )
    L2 += ["", "Pair all-fail on the grid: " + "; ".join(
        f"{k} " + ", ".join(f"{x:.3f}" for x in v) for k, v in js["F2"].items()) + ".", "",
        "Years on tally-4's map: " + "; ".join(
            f"{n} {v['years']:.2f} (tally-4 {v['tally4']:.2f})" for n, v in
            js["pair_years"].items()) + ".", ""]  # fmt: skip
    L2 += [f"## Monte Carlo error (2,000 resamples of {', '.join(js['mc_resampled'])}, the rest "
           "fixed; 5% / median / 95%)", ""]  # fmt: skip
    for k, v in js["mc"].items():
        ir = k.startswith("IR")
        t9v = js["mc_tally9"].get(k)
        L2.append(
            f"- {k}: {' / '.join(fmt(x, ir) for x in v)} (tally-9: "
            + (" / ".join(fmt(x, ir) for x in t9v) if t9v else "-")
            + ")"
        )
    L2 += ["", "## Leave one out (25% line)", ""]
    for t, d in js["loo"].items():
        b = js["loo_base"][t]
        ir = not t.startswith("HM")
        L2.append(
            f"- {t} ({fmt(b, ir)}): "
            + "; ".join(f"{g} {fmt(x, ir)} ({fchg(change(x, b))})" for g, x in d.items())
            + f". **Carried by: {', '.join(js['carried'][t]) or 'no single gate'}** "
            f"(tally-9: {', '.join(js['loo_tally9']['carried'].get(t, [])) or 'none'})."
        )
    L2 += [
        "",
        "Cache folders opened in this run (audit hook; P8 paths refused): "
        + ", ".join(js["opened_folders"])
        + ".",
        "",
    ]
    return "\n".join(L2) + "\n"
