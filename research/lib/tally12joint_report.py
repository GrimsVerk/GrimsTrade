"""Report of lane tally-12-joint (research/cards/tally-12-joint.md): the trace, the checks, and
tally-11-open's equity readings with the linked gates drawn jointly (tally12joint.match) against
tally-11-open's Frechet chain. Every command installs the lane's audit hook first.

    uv run python -I research/lib/tally12joint.py trace    # -> cache trace.json
    uv run python -I research/lib/tally12joint.py report   # -> results/tally-12-joint*.md / .json
"""

from __future__ import annotations

import json
import math
import os
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
import tally2 as t2
import tally9 as t9
import tally11open as to
import tally11open_report as r11
import tally12joint as tj

R2 = t2.R2
NEW_ALL = r11.NEW_ALL  # R106 R111 R117 W121 W125 R114
BASE_WO = ("F2", "W115", "W38", "W39", "W57", "W41n", "R106b")
BASE_IR = ("F2", "W115", "W38", "W39", "W57", "W41", "W41n", "R106b")
ONE = ("R106", "R117", "W121", "W125", "R114")  # one-year gates in the J3 readings (tally-11-open)
COMP_B = (tj.ORDERS_B[0], tj.ORDERS_B[1])
N_MC = 2000
LOO = 0.25


def common_sets() -> dict[str, tuple[str, ...]]:
    wo = (*BASE_WO, *NEW_ALL)
    return {
        "without W41": wo,
        "main": (*wo, "W41"),
        "without W41, new gates without R111 (post hoc)": tuple(g for g in wo if g != "R111"),
    }


def ir_sets(add_eq: Sequence[str]) -> dict[str, tuple[str, ...]]:
    el = (*BASE_IR, *NEW_ALL)
    return {
        "equity main (eleven)": el,
        "equity without W41 (ten)": tuple(g for g in el if g != "W41"),
        "equity with additions": (*el, *add_eq),
        "equity with additions, without W41": tuple(g for g in (*el, *add_eq) if g != "W41"),
    }


J3_GATES = ("Q3", "JST3", "W57", "R106b", *ONE)


def node_edges(edges: Sequence[tuple[str, str]], part: Mapping[str, str]) -> list[tuple[str, str]]:
    return [(tj.node_of(a, part), tj.node_of(b, part)) for a, b in edges]


def reading(gates: Sequence[str], marg: Mapping[str, np.ndarray],
            per: Mapping[str, np.ndarray] | None, comps: Sequence[Sequence[str]],
            tups: Sequence[Mapping[str, np.ndarray]] | None,
            failed: Sequence[tuple[str, str]] = (), passed: Sequence[tuple[str, str]] = (),
            idx: Sequence[np.ndarray | None] | None = None,
            s1: bool = False) -> np.ndarray:  # fmt: skip
    """Each component's members present in `gates` form one factor (joint over the tuples;
    failed edges chained by Frechet in the post hoc variant); every other gate a marginal.
    per None: every gate independent (product of marginals). s1 (J3 S1): the factor holding Q3 is
    replaced by min(that factor, q_W57 x the product of its other members' marginals)."""
    out = np.ones_like(next(iter(marg.values())))
    rest = list(gates)
    if per is not None and tups is not None:
        for ci, comp in enumerate(comps):
            mem = [g for g in comp if g in gates]
            if not mem:
                continue
            rest = [g for g in rest if g not in mem]
            fe = [(a, b) for a, b in failed if a in mem and b in mem]
            pe = [(a, b) for a, b in passed if a in mem and b in mem]
            ii = None if idx is None else idx[ci]
            f = tj.component_curve(mem, per, tups[ci], fe, pe, ii)
            if s1 and "Q3" in mem:
                alt = marg["W57"].copy()
                for g in mem:
                    if g != "Q3":
                        alt = alt * marg[g]
                f = np.minimum(f, alt)
            out = out * f
    elif s1:
        mem = [g for g in ("Q3", "W121") if g in rest]
        rest = [g for g in rest if g not in mem]
        f = np.ones_like(out)
        for g in mem:
            f = f * marg[g]
        alt = marg["W57"].copy()
        for g in mem:
            if g != "Q3":
                alt = alt * marg[g]
        out = out * np.minimum(f, alt)
    for g in rest:
        if s1 and g == "W57":
            continue
        out = out * marg[g]
    return out


# ------------------------------------------------------------------ inputs (need the cache)


def fail_inputs() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """tally-11-open's marginal curves and IR mixes (its 'open' set, same code paths), plus the
    per-draw curves of the linked nodes on the draws the tuples index."""
    import tally3 as t3
    import tally4 as t4
    import tally5 as t5
    import tally6 as t6
    import tally7_report as r7
    import tally8_report as r8
    import tally9_report as r9
    import tallycaladapt as tca
    import tallyjoint1 as tjo
    import tallyr114_report as rr

    t6.use(t6.NEW)
    pc = r11.pair_curves()
    qp = r11.q_pair(pc["pj"], pc["pj3"], pc["pjst"], pc["w57"])
    po = {n: 1 - t2.on_fine(t2.rule_d(t2.load_outside(n), t2.need(n)).mean(axis=1), t2.R1)
          for n in t2.OUTSIDE}  # fmt: skip
    qe = {n: 1 - t2.on_fine(t2.rule_d(t3.load_draws(f"{n}-PS"), t3.need(n)).mean(axis=1), R2)
          for n in ("W41", "W41n")}  # fmt: skip
    newp7 = {**r7.new_passes(), "W115": tca.passes("W115")}
    newp = {**r8.new_passes8(), "R117": tca.passes("R117"), "W125": r9.w125_passes(),
            "R114": rr.r114_passes()}  # fmt: skip
    hj = json.loads((t9.cache_dir() / "hmap.json").read_text())
    hm = r9.hm_objects(hj)
    qf: dict[str, np.ndarray] = {**po, **qe, **{k: qp[k] for k in ("F2", "CAL", "J3", "J3S1")}}
    qf.update({n: r8.fine_q(v) for n, v in newp7.items()})
    qf.update({n: r8.fine_q(v) for n, v in newp.items()})
    qa = r9.carried(qf, hm)
    # IR mixes (tally-11-open's mix_of on its open set)
    t4js = json.loads((t3.RESULTS / "tally-4.json").read_text())
    okb = json.loads((t5.cache_dir() / "check-ok.json").read_text())
    add_eq = [n for n in t5.ADD_EQ if n in [x for x in t5.ADDED if okb.get(x)]]
    mix: dict[str, np.ndarray] = {}
    tg_t: dict[str, np.ndarray] = {}
    for n in (*t2.OUTSIDE, "W41", "W41n", *add_eq):
        g = t5.load_tg(n, t4js)
        nc = g.t.shape[1]
        dl = t5.delta_scaled(g.t[:, :nc], g.rho["T4"][:nc])
        mix[n] = t4.mixed(g.passes[:, :nc], t4.ir_map(dl, g.grid, g.years))
        tg_t[n] = g.t[:, :nc]
    yrs = r11.pair_years()
    for n in to.PAIR:
        t = pc["zj"][n]["t"]
        mix[n] = t4.mixed(pc["pj"][n], t4.ir_map(t5.delta_scaled(t, np.ones(t.shape[1])), R2,
                                                  yrs[n]["years"]))  # fmt: skip
    for n, v in {**newp7, **newp}.items():
        t = v["z"]["t"]
        mix[n] = t4.mixed(v["passes"], t4.ir_map(t5.delta_scaled(t, np.ones(t.shape[1])), R2,
                                                  v["years"]))  # fmt: skip
    qi = {n: 1 - v.mean(axis=1) for n, v in mix.items()}
    qi["F2"] = t4.fail_joint([mix[n] for n in to.PAIR]).mean(axis=1)
    # ---- per-draw curves of the linked nodes
    passes: dict[str, tuple[np.ndarray, tuple[float, ...]]] = {}
    allf = np.ones_like(pc["pj"]["W56"])
    for v in pc["pj"].values():
        allf &= ~v
    passes["F2"] = (~allf, tuple(R2))
    allf3 = np.ones_like(pc["pj3"]["W56"])
    for v in pc["pj3"].values():
        allf3 &= ~v
    passes["Q3"] = (~allf3, tuple(R2))
    allj = np.ones_like(pc["pjst"]["W38"])
    for v in pc["pjst"].values():
        allj &= ~v
    passes["JST3"] = (~allj, tuple(R2))
    zw39 = t2.load_outside("W39")
    passes["W39"] = (t2.rule_d(zw39, t2.need("W39")), tuple(t2.R1))
    for n, v in {**newp7, **newp}.items():
        passes[n] = (v["passes"], tuple(R2))
    zadd = {n: t5.t3_like_draws(n) for n in ("R53", "W64")}
    for n in ("R53", "W64"):
        passes[n] = (t2.rule_d(zadd[n], 2), tuple(R2))
    nodes = sorted({*tj.ORDER_A, *(x for o in tj.ORDERS_B for x in o)})
    per = {n: tj.fine_curves(*passes[n]) for n in nodes}
    per_a = dict(per)
    for n, h in hm.items():
        if n in per_a:
            per_a[n] = tj.carry_draws(per[n], h)
    qf["Q3"] = qp["F2_J3"]
    qf["JST3"] = t2.on_fine(tjo.all_fail(pc["pjst"], ("W38", "W39")), R2)
    qf["W57_J3"] = 1 - t2.on_fine(pc["w57"].mean(axis=1), t2.R1)
    for n in ("R53", "W64"):
        qf[n] = 1 - t2.on_fine(passes[n][0].mean(axis=1), R2)
    fi = {n: 1 - v for n, v in mix.items()}
    fi["F2"] = t4.fail_joint([mix[n] for n in to.PAIR])
    # draws of the IR mixes must be the stored draws the tuples index (same order)
    align = {"W39": float(np.nanmax(np.abs(tg_t["W39"] - zw39["t"][:, : tg_t["W39"].shape[1]])))}
    for n in ("R53", "W64"):
        if n in tg_t:
            align[n] = float(np.nanmax(np.abs(tg_t[n] - zadd[n]["t"][:, : tg_t[n].shape[1]])))
    # t at r 0 per gate, for the matched t correlations
    tz: dict[str, np.ndarray] = {n: v["z"]["t"][0] for n, v in {**newp7, **newp}.items()}
    tz.update({f"{n}@A": pc["zj"][n]["t"][0] for n in to.PAIR})
    tz.update({f"{n}@B": pc["zj3"][n]["t"][0] for n in to.PAIR})
    tz["W39@A"] = zw39["t"][0]
    for n in ("W38", "W39"):
        tz[f"{n}@B"] = tjo.load_joint(n, "J3")["t"][0]
    for n in ("R53", "W64"):
        tz[n] = zadd[n]["t"][0]
    return {"qf": qf, "qa": qa, "qi": qi, "per": per, "per_a": per_a, "fi": fi, "mix": mix,
            "add_eq": add_eq, "align": align, "tz": tz, "new": list(NEW_ALL),
            "one": [n for n in NEW_ALL if n in t9.ONE_YEAR]}  # fmt: skip


def baseline(
    fin: Mapping[str, Any], js11: Mapping[str, Any], bd: Sequence[tuple[str, str]]
) -> dict[str, Any]:  # pragma: no cover
    """tally-11-open's reading trees on this lane's inputs against its recorded values; also
    the same trees with the ISO3-corrected bindings (decomposition)."""
    import tally7_report as r7

    new, one = fin["new"], fin["one"]
    cb = r11.common_bases(new, True)
    jb = r11.j3_bases()
    ib = r11.ir_bases(fin["add_eq"], new, True)
    out: dict[str, float] = {}
    ca, co = r11.curves(cb, fin["qa"], new, bd), r11.curves(cb, fin["qf"], new, bd)
    for k in cb:
        for lv in ("r95", "r90"):
            out[f"{k} / {lv}"] = r7.r_of(ca[k])[lv]
            out[f"{k} / {lv} (ordinary)"] = r7.r_of(co[k])[lv]
    nn = [n for n in new if n != "R111"]
    xb = {"x": r11.common_bases(nn, True)["without W41"]}
    xa = r11.curves(xb, fin["qa"], nn, bd)["x"]
    for lv in ("r95", "r90"):
        out[f"without W41, new gates without R111 (post hoc) / {lv}"] = r7.r_of(xa)[lv]
    jc = r11.curves(jb, fin["qf"], one, bd)
    for k in jb:
        for lv in ("r95", "r90"):
            out[f"{k} / {lv}"] = r7.r_of(jc[k])[lv]
    ic = r11.curves(ib, ir_q(fin["mix"]), new, bd)
    for k in ib:
        for lv in ("IR95", "IR90"):
            out[f"{k} / {lv}"] = r7.ir_of(ic[k])[lv]
    return out


def ir_q(mix: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:  # pragma: no cover
    import tally4 as t4

    q = {n: 1 - v.mean(axis=1) for n, v in mix.items()}
    q["F2"] = t4.fail_joint([mix[n] for n in to.PAIR]).mean(axis=1)
    return q


# ------------------------------------------------------------------ trace (needs the cache)

EXTRA_DRAWS: dict[str, list[tuple[str, str]]] = {
    "tally-11-open check E and checks": [
        (to.LANE, "check-E-open.json"), (to.LANE, "check-ok.json"),
    ],
}  # fmt: skip


def trace() -> None:  # pragma: no cover - needs the cache
    """Every draw / dose / curve file this lane reads, with its origin and sha256, against
    tally-11-open's manifest; the input folders each node's loader opened (from prep)."""
    import hhcredit1 as hc

    tj.guard()
    root = Path(os.path.expanduser(str(hc.cache())))
    man = {}
    with open(to.cache_dir() / "manifest-read.jsonl") as fh:
        for line in fh:
            e = json.loads(line)
            man[e["file"]] = e["sha256"]
    res: dict[str, Any] = {"sets": {}, "nodes": {}}
    files_all: dict[str, str] = {}
    for key, globs in {**r11.DRAWS, **EXTRA_DRAWS}.items():
        files: list[Path] = []
        for folder, pat in globs:
            files += sorted((root / folder).glob(pat))
        hs, mism, unl = [], [], 0
        for f in files:
            rel = f.relative_to(root).as_posix()
            h = to.sha256_file(f)
            files_all[rel] = h
            hs.append(h)
            if rel in man:
                if man[rel] != h:
                    mism.append(rel)
            else:
                unl += 1
        res["sets"][key] = {"globs": [f"{a}/{b}" for a, b in globs], "files": len(files),
                            "set_sha256": to.set_hash(hs), "mismatch": mism,
                            "not_in_t11_manifest": unl,
                            "builder": r11.BUILDER.get(key, "-")}  # fmt: skip
    for nd in (*tj.ORDER_A, "JST3", "Q3"):
        info = json.loads((tj.cache_dir() / f"prep-{nd}.json").read_text())
        res["nodes"][nd] = {"origin": info["origin"], "opened": info.get("opened", []),
                            "n": info["n"], "R": info["R"], "markets": info["markets"]}  # fmt: skip
    res["bad"] = sorted(k for k, v in res["sets"].items() if v["mismatch"])
    (tj.cache_dir() / "trace.json").write_text(json.dumps(res, indent=1))
    with open(tj.cache_dir() / "manifest-read.jsonl", "w") as fh:
        for k, v in files_all.items():
            fh.write(json.dumps({"file": k, "sha256": v}) + "\n")
    print(render_trace(res))
    if res["bad"]:
        raise SystemExit(f"sha256 mismatch against tally-11-open's manifest: {res['bad']}")


def input_folders(opened: Sequence[str]) -> list[str]:
    """Input (data) folders among the paths a node's run opened: computed tally caches and
    single files are left out (the draw files are in the table above)."""
    out = set()
    for x in opened:
        top = x.split("/")[0]
        if top.startswith("tally-") or top == "panel-power-1" or "." in x.split("/")[-1]:
            continue
        out.add(x)
    return sorted(out)


def render_trace(res: Mapping[str, Any]) -> str:
    L = ["## Trace of every draw, dose and curve file read (before any reading)", "",
         "| Gate set | files (cache folder / glob) | files | sha256 of the sorted per-file "
         "sha256 list | equal to tally-11-open's manifest | design built by |",
         "|---|---|---:|---|---|---|"]  # fmt: skip
    for k, v in res["sets"].items():
        eq = ("yes" if not v["mismatch"] else "**NO**: " + ", ".join(v["mismatch"])) + (
            f" ({v['not_in_t11_manifest']} not listed there)" if v["not_in_t11_manifest"] else ""
        )
        L.append(f"| {k} | {'; '.join(v['globs'])} | {v['files']} | `{v['set_sha256'][:16]}` | "
                 f"{eq} | {v['builder']} |")  # fmt: skip
    L += ["", "Regeneration (check R): each node's design loader, run under the audit hook "
          "(one process per group of nodes, so the input folders are those of the group's runs, "
          "the open real-dose loaders included).", "",
          "| Node | stored draws | n | check R (max abs t gap at r 0) | markets (ISO3) | input "
          "folders opened |", "|---|---|---|---|---|---|"]  # fmt: skip
    for nd, v in res["nodes"].items():
        L.append(
            f"| {nd} | {'; '.join(v['origin'].values())} | "
            f"{', '.join(f'{g} {n}' for g, n in v['n'].items())} | "
            f"{', '.join(f'{g} {x:.1e}' for g, x in v['R'].items())} | "
            f"{'; '.join(f'{g}: ' + ' '.join(sorted(set(m))) for g, m in v['markets'].items())}"
            f" | {', '.join(input_folders(v['opened'])) or '-'} |"
        )
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------ report (needs the cache)


def report() -> None:  # pragma: no cover - needs the cache
    import tally7_report as r7

    tj.guard()
    trc = json.loads((tj.cache_dir() / "trace.json").read_text())
    if trc["bad"]:
        raise SystemExit("trace mismatch")
    js11 = json.loads((tj.RESULTS / "tally-11-open.json").read_text())
    ce = json.loads((tj.cache_dir() / "check-E-iso3.json").read_text())
    bd = [tuple(x) for x in (*js11["bound_tally8"], *js11["bound_same"], *js11["bound_cross"])]
    corr = ce["check_E"]

    def still(a: str, b: str) -> bool:
        v = corr.get(f"{a}~{b}") or corr.get(f"{b}~{a}")
        return True if v is None else bool(v["bound"])

    bd_iso = [p for p in bd if still(*p)]
    fin = fail_inputs()
    js: dict[str, Any] = {"align": fin["align"], "bound_t11": bd, "bound_iso3": bd_iso,
                          "edges": ce["edges"], "check_E_iso3": corr}  # fmt: skip
    # ---- baseline: tally-11-open's trees on these inputs equal its record
    base = baseline(fin, js11, bd)
    rec = {r["name"]: r for r in js11["readings"]}
    gaps = {}
    for k, v in base.items():
        nm = k.replace(" (ordinary)", "")
        if nm not in rec:
            continue
        o = rec[nm]["after_ordinary" if k.endswith("(ordinary)") else "after"]
        gaps[k] = 0.0 if (v == o or (math.isinf(v) and math.isinf(o))) else abs(v - o)
    js["baseline_gap"] = max(gaps.values())
    js["baseline_ok"] = js["baseline_gap"] == 0.0
    if not js["baseline_ok"]:
        raise SystemExit(f"baseline differs from tally-11-open: {gaps}")
    js["chain_iso3"] = baseline(fin, js11, bd_iso)
    # ---- tuples, checks K / A / M / I
    mt = {t: json.loads((tj.cache_dir() / f"match-{t}.json").read_text())
          for t in ("A", "A-random", "B", "B-random")}  # fmt: skip
    tA = [{k: np.asarray(v) for k, v in mt["A"]["tuples"].items()}]
    tAr = [{k: np.asarray(v) for k, v in mt["A-random"]["tuples"].items()}]
    tB = [{k: np.asarray(v) for k, v in mt["B"]["tuples"].items()}] * 2
    tBr = [{k: np.asarray(v) for k, v in mt["B-random"]["tuples"].items()}] * 2
    js["n"] = {"A": mt["A"]["n"], "B": mt["B"]["n"]}
    js["match"] = {t: m["edges"] for t, m in mt.items() if "random" not in t}
    eA = node_edges([tuple(e) for e in ce["edges"]], tj.NODE_A)
    eB = node_edges([tuple(e) for e in ce["edges"]], tj.NODE_B)

    def split(tag: str, part: Mapping[str, str]) -> tuple[list[Any], list[Any]]:
        fl, ps = [], []
        for k, e in js["match"][tag].items():
            a, b = k.split("~")
            (ps if e["A"] else fl).append((tj.node_of(a, part), tj.node_of(b, part)))
        return fl, ps

    fA, pA = split("A", tj.NODE_A)
    fB, pB = split("B", tj.NODE_B)
    js["failed_A"], js["failed_B"] = fA, fB
    # review fix: failed edges inside a passed part are bounded too (tj.bound_inner)
    nB = [x for o in tj.ORDERS_B for x in o]
    js["chained_A"] = tj.bound_inner(list(tj.ORDER_A), fA, pA)[0]
    js["chained_B"] = tj.bound_inner(nB, fB, pB)[0]
    _ = (eA, eB)
    gm = {}
    for tag, tups in (("A", tA[0]), ("B", tB[0])):
        nn = js["n"][tag]
        for k, ix in tups.items():
            a = fin["per"][k][:, ix].mean(axis=1)
            b = fin["per"][k][:, :nn].mean(axis=1)
            gm[f"{tag} {k}"] = float(np.max(np.abs(a - b)))
            full = fin["per"][k].shape[1]
            if full != nn:
                gm[f"{tag} {k} (n {nn} of {full})"] = math.nan
    js["check_M"] = gm
    js["t_corr"] = t_corr(fin["tz"], mt)
    js["check_K"] = {k: {"target": e["rho"], "iso3_dict": (corr.get(k) or {}).get("rho"),
                         "t11": (corr.get(k) or {}).get("t11_rho")}
                     for k, e in js["match"]["A"].items()}  # fmt: skip
    # ---- readings
    qa, qf, qi = fin["qa"], fin["qf"], fin["qi"]
    per, per_a, fi = fin["per"], fin["per_a"], fin["fi"]
    cA = (tj.ORDER_A,)
    rows: list[dict[str, Any]] = []
    rec_nc = {r["name"]: r.get("after_nocross", math.nan) for r in js11["readings"]}

    def line(fam: str, name: str, key11: str, gates: Sequence[str], marg: Mapping[str, Any],
             pr: Mapping[str, np.ndarray], comps: Sequence[Sequence[str]],
             tu: Sequence[Any], tur: Sequence[Any], fl: Sequence[Any], ps: Sequence[Any],
             ir: bool, ord_key: bool = False, s1: bool = False) -> None:  # fmt: skip
        f = r7.ir_of if ir else r7.r_of
        row: dict[str, Any] = {"fam": fam, "name": name, "ir": ir}
        for lv in ("IR95", "IR90") if ir else ("r95", "r90"):
            k = f"{key11} / {lv}"
            o = rec.get(k)
            row[f"chain {lv}"] = (o["after_ordinary"] if ord_key else o["after"]) if o else math.nan
            row[f"nocross {lv}"] = math.nan if ord_key else rec_nc.get(k, math.nan)
            ck = k + (" (ordinary)" if ord_key else "")
            row[f"chain_iso3 {lv}"] = js["chain_iso3"].get(ck, math.nan)
            row[f"product {lv}"] = f(reading(gates, marg, None, comps, None, s1=s1))[lv]
            row[f"random {lv}"] = f(reading(gates, marg, pr, comps, tur, s1=s1))[lv]
            row[f"joint {lv}"] = f(reading(gates, marg, pr, comps, tu, s1=s1))[lv]
            row[f"bounded {lv}"] = f(reading(gates, marg, pr, comps, tu, fl, ps, s1=s1))[lv]
            row[f"change {lv}"] = r11.change(row[f"joint {lv}"], row[f"chain {lv}"])
            row[f"tightens {lv}"] = r11.tightens(row[f"joint {lv}"], row[f"chain {lv}"])
            row[f"tightens_bounded {lv}"] = r11.tightens(row[f"bounded {lv}"],
                                                         row[f"chain {lv}"])  # fmt: skip
        rows.append(row)

    for k, gs in common_sets().items():
        line("equity common r (HM)", k, k, gs, qa, per_a, cA, tA, tAr, fA, pA, False)
    line("equity common r (ordinary)", "without W41", "without W41", common_sets()["without W41"],
         qf, per, cA, tA, tAr, fA, pA, False, ord_key=True)  # fmt: skip
    qj = {**qf, "W57": qf["W57_J3"]}
    line("J3", "J3 main", "J3 main", J3_GATES, qj, per, COMP_B, tB, tBr, fB, pB, False)
    line("J3", "J3 S1", "J3 S1", J3_GATES, qj, per, COMP_B, tB, tBr, fB, pB, False, s1=True)
    for k, gs in ir_sets(fin["add_eq"]).items():
        line("equity IR", k, k, gs, qi, fi, cA, tA, tAr, fA, pA, True)
    js["readings"] = rows
    js["tightened"] = [f"{r['name']} ({r['fam']}) {lv}" for r in rows for lv in
                       (("IR95", "IR90") if r["ir"] else ("r95", "r90"))
                       if r[f"tightens {lv}"]]  # fmt: skip
    js["tightened_bounded"] = [f"{r['name']} ({r['fam']}) {lv}" for r in rows for lv in
                               (("IR95", "IR90") if r["ir"] else ("r95", "r90"))
                               if r[f"tightens_bounded {lv}"]]  # fmt: skip
    # review check: every minimal pair of passed part-A edges whose cut leaves no failed edge
    # inside a part (in place of bound_inner's end rule), three part-A headline readings
    import itertools

    cuts: dict[str, dict[str, float]] = {}
    for cut in itertools.combinations(pA, 2):
        p2 = [e for e in pA if e not in cut]
        f2 = [*fA, *cut]
        if tj.bound_inner(list(tj.ORDER_A), f2, p2)[1] != p2:
            continue
        if any(tj.bound_inner(list(tj.ORDER_A), [*fA, c], [e for e in pA if e != c])[1]
               == [e for e in pA if e != c] for c in cut):  # fmt: skip
            continue
        cuts[", ".join(f"{a}-{b}" for a, b in cut)] = {
            "HM common r without W41": r7.r_of(reading(common_sets()["without W41"], qa, per_a,
                                                       cA, tA, f2, p2))["r95"],
            "IR eleven": r7.ir_of(reading(ir_sets(fin["add_eq"])["equity main (eleven)"], qi,
                                          fi, cA, tA, f2, p2))["IR95"],
            "IR with additions": r7.ir_of(reading(ir_sets(fin["add_eq"])["equity with additions"],
                                                  qi, fi, cA, tA, f2, p2))["IR95"],
        }  # fmt: skip
    js["bounded_cuts_A"] = cuts
    js["not_reread"] = {r["name"]: r["after"] for r in js11["readings"] if r["name"].startswith(
        ("without W41, calibrated", "without W41, E-S2", "tally-2 calibrated",
         "equity with additions, E-S2"))}  # fmt: skip
    # ---- Monte Carlo error: bootstrap of whole tuples
    head = {
        "HM common r without W41": (common_sets()["without W41"], qa, per_a, cA, tA, fA, pA,
                                    False, False),
        "common r without W41": (common_sets()["without W41"], qf, per, cA, tA, fA, pA, False,
                                 False),
        "J3 main": (J3_GATES, qj, per, COMP_B, tB, fB, pB, False, False),
        "IR eleven": (ir_sets(fin["add_eq"])["equity main (eleven)"], qi, fi, cA, tA, fA, pA,
                      True, False),
        "IR with additions": (ir_sets(fin["add_eq"])["equity with additions"], qi, fi, cA, tA,
                              fA, pA, True, False),
    }  # fmt: skip
    rng = np.random.default_rng([tj.SEED, 5])
    mc: dict[str, list[float]] = {}
    for _ in range(N_MC):
        ia = [rng.integers(0, js["n"]["A"], js["n"]["A"])]
        ib = [rng.integers(0, js["n"]["B"], js["n"]["B"]) for _ in COMP_B]
        for k, (gs, mg, pr, cs, tu, fl, ps, ir, s1) in head.items():
            ii = ib if cs is COMP_B else ia
            for var, (f_, p_) in (("joint", ((), ())), ("bounded", (fl, ps))):
                f = reading(gs, mg, pr, cs, tu, f_, p_, ii, s1)
                mc.setdefault(f"{k} / {var}", []).append(
                    r7.ir_of(f)["IR95"] if ir else r7.r_of(f)["r95"])  # fmt: skip
    js["mc"] = {k: [float(np.quantile(x, a)) for a in (0.05, 0.5, 0.95)] for k, x in mc.items()}
    js["mc_t11"] = js11["mc"]
    # ---- leave one out on the joint headline
    gs = common_sets()["without W41"]
    b0 = r7.r_of(reading(gs, qa, per_a, cA, tA))["r95"]
    loo = {g: r7.r_of(reading([x for x in gs if x != g], qa, per_a, cA, tA))["r95"] for g in gs}
    loo["linked component (all)"] = r7.r_of(reading([x for x in gs if x not in tj.ORDER_A], qa,
                                                    per_a, cA, tA))["r95"]  # fmt: skip
    js["loo"] = {"base": b0, "drop": loo,
                 "carried": [g for g, x in loo.items() if x > (1 + LOO) * b0]}  # fmt: skip
    gi = ir_sets(fin["add_eq"])["equity main (eleven)"]
    b1 = r7.ir_of(reading(gi, qi, fi, cA, tA))["IR95"]
    l1 = {g: r7.ir_of(reading([x for x in gi if x != g], qi, fi, cA, tA))["IR95"] for g in gi}
    js["loo_ir"] = {"base": b1, "drop": l1,
                    "carried": [g for g, x in l1.items() if x > (1 + LOO) * b1]}  # fmt: skip
    js["loo_t11"] = {"base": js11["loo_base"], "carried": js11["carried"]}
    js["opened_folders"] = sorted({Path(p).parts[0] for p in tj.OPENED})
    js["trace"] = trc
    (tj.RESULTS / f"{tj.LANE}.json").write_text(json.dumps(js, default=float, indent=1))
    (tj.RESULTS / f"{tj.LANE}.md").write_text(render(js))
    (tj.RESULTS / f"{tj.LANE}-check.md").write_text(check_md(js))
    print(render(js))


def allfrechet() -> None:  # pragma: no cover - needs the cache
    """Post hoc (second review of #553, CoS ruling R2): every edge of each part bounded by
    tally-9's Frechet rule in the lane's placement order (no joint part), plus the two single-edge
    cuts in place of the end rule (part A only). Writes results/tally-12-joint-allfrechet.json."""
    import tally7_report as r7

    tj.guard()
    mt = {t: json.loads((tj.cache_dir() / f"match-{t}.json").read_text()) for t in ("A", "B")}
    tA = [{k: np.asarray(v) for k, v in mt["A"]["tuples"].items()}]
    tB = [{k: np.asarray(v) for k, v in mt["B"]["tuples"].items()}] * 2

    def split(tag: str, part: Mapping[str, str]) -> tuple[list[Any], list[Any]]:
        fl, ps = [], []
        for k, e in mt[tag]["edges"].items():
            a, b = k.split("~")
            (ps if e["A"] else fl).append((tj.node_of(a, part), tj.node_of(b, part)))
        return fl, ps

    fA, pA = split("A", tj.NODE_A)
    fB, pB = split("B", tj.NODE_B)
    fin = fail_inputs()
    qa, qf, qi = fin["qa"], fin["qf"], fin["qi"]
    per, per_a, fi = fin["per"], fin["per_a"], fin["fi"]
    qj = {**qf, "W57": qf["W57_J3"]}
    cA = (tj.ORDER_A,)
    cs, irs = common_sets(), ir_sets(fin["add_eq"])
    va: dict[str, tuple[list[Any], list[Any]]] = {
        "joint": ([], []),
        "bounded (end rule)": (fA, pA),
        "cut R111-R117": ([*fA, ("R111", "R117")], [e for e in pA if e != ("R111", "R117")]),
        "cut R114-R111": ([*fA, ("R114", "R111")], [e for e in pA if e != ("R114", "R111")]),
        "all edges Frechet": ([*fA, *pA], []),
    }
    vb: dict[str, tuple[list[Any], list[Any]]] = {
        "joint": ([], []),
        "bounded (end rule)": (fB, pB),
        "all edges Frechet": ([*fB, *pB], []),
    }
    reads: list[tuple[str, Any, Any, Any, Any, Any, bool, bool]] = [
        *((f"HM {k}", g, qa, per_a, cA, tA, False, False) for k, g in cs.items()),
        ("ordinary without W41", cs["without W41"], qf, per, cA, tA, False, False),
        ("J3 main", J3_GATES, qj, per, COMP_B, tB, False, False),
        ("J3 S1", J3_GATES, qj, per, COMP_B, tB, False, True),
        *((f"IR {k}", g, qi, fi, cA, tA, True, False) for k, g in irs.items()),
    ]
    out: dict[str, Any] = {"edges_A": [*fA, *pA], "edges_B": [*fB, *pB], "readings": {}}
    for name, gs, mg, pr, comps, tu, ir, s1 in reads:
        f = r7.ir_of if ir else r7.r_of
        lvs = ("IR95", "IR90") if ir else ("r95", "r90")
        row: dict[str, Any] = {}
        for vn, (fl, ps) in (vb if comps is COMP_B else va).items():
            got = f(reading(gs, mg, pr, comps, tu, fl, ps, s1=s1))
            row[vn] = {lv: got[lv] for lv in lvs}
        out["readings"][name] = row
        print(name, json.dumps(row, default=float), flush=True)
    (tj.RESULTS / f"{tj.LANE}-allfrechet.json").write_text(json.dumps(out, default=float, indent=1))


def t_corr(
    tz: Mapping[str, np.ndarray], mt: Mapping[str, Any]
) -> dict[str, Any]:  # pragma: no cover
    """Correlation across matched tuples of the two gates' t at r 0, per edge (main tuples)."""
    out: dict[str, Any] = {}
    for tag, part in (("A", tj.NODE_A), ("B", tj.NODE_B)):
        tu = {k: np.asarray(v) for k, v in mt[tag]["tuples"].items()}
        for k in mt[tag]["edges"]:
            a, b = k.split("~")

            def tv(g: str, part: Mapping[str, str] = part, tag: str = tag) -> np.ndarray:
                return tz.get(f"{g}@{tag}", tz.get(g))  # type: ignore[return-value]

            xa = tv(a)[tu[tj.node_of(a, part)]]
            xb = tv(b)[tu[tj.node_of(b, part)]]
            ok = np.isfinite(xa) & np.isfinite(xb)
            out[f"{tag} {k}"] = float(np.corrcoef(xa[ok], xb[ok])[0, 1])
    return out


# ------------------------------------------------------------------ rendering


def fmt(x: float, ir: bool) -> str:
    return r11.fmt(x, ir)


def nc(x: float, ir: bool) -> str:
    """A column tally-11-open did not fill (NaN) shows '-', not 'not reached'."""
    return "-" if isinstance(x, float) and math.isnan(x) else fmt(x, ir)


def render(js: Mapping[str, Any]) -> str:  # pragma: no cover - formatting only
    L = [f"# tally-12-joint: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-12-joint.md`; trace and checks "
         "`results/tally-12-joint-check.md`. **Post hoc, descriptive.** Gate set: tally-11-open's "
         "(W50, W53, W54, W55 out, bound by the P8 custody rule). Linked gates drawn jointly by "
         f"constrained re-pairing of their own stored draws ({js['n']['A']} tuples in part A, "
         f"{js['n']['B']} in part B (J3)).", "",
         f"Baseline: tally-11-open's reading trees on this lane's inputs reproduce its record, "
         f"largest gap {js['baseline_gap']:.2g}.", "",
         "Edges that fail check A: part A "
         + (", ".join(f"{a}-{b}" for a, b in js["failed_A"]) or "none") + "; part B "
         + (", ".join(f"{a}-{b}" for a, b in js["failed_B"]) or "none") + ". Edges chained by "
         "Frechet in the bounded variant (review fix: a failed edge inside a part of passed edges "
         "also chains the passed edges at its ends): part A "
         + (", ".join(f"{a}-{b}" for a, b in js["chained_A"]) or "none") + "; part B "
         + (", ".join(f"{a}-{b}" for a, b in js["chained_B"]) or "none") + ".", "",
         "## Readings (95%; 90% in the json)", "",
         "| Family | Reading | tally-11-open chain | links ignored (tally-11-open) | chain, ISO3 "
         "bindings (not carded, post hoc) | product | random pairing | **joint** | joint, "
         "A-failed edges bounded | joint vs chain | tightens? |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]  # fmt: skip
    for r in js["readings"]:
        ir = r["ir"]
        lv = "IR95" if ir else "r95"
        tt = "**TIGHTENS**" if r[f"tightens {lv}"] else "no"
        if r[f"tightens_bounded {lv}"] and not r[f"tightens {lv}"]:
            tt += " (bounded: tightens)"
        elif r[f"tightens {lv}"] and not r[f"tightens_bounded {lv}"]:
            tt += " (bounded: no)"
        L.append(f"| {r['fam']} | {r['name']} | {fmt(r['chain ' + lv], ir)} | "
                 f"{nc(r['nocross ' + lv], ir)} | {fmt(r['chain_iso3 ' + lv], ir)} | "
                 f"{fmt(r['product ' + lv], ir)} | {fmt(r['random ' + lv], ir)} | "
                 f"**{fmt(r['joint ' + lv], ir)}** | {fmt(r['bounded ' + lv], ir)} | "
                 f"{r11.fchg(r['change ' + lv])} | {tt} |")  # fmt: skip
    L += ["", "Tightened against tally-11-open (joint): "
          + (", ".join(js["tightened"]) or "none") + ". With A-failed edges bounded: "
          + (", ".join(js["tightened_bounded"]) or "none") + ".", "",
          "Not re-read (tally-11-open's values stand): "
          + "; ".join(f"{k} {fmt(v, 'IR' in k)}" for k, v in js["not_reread"].items()) + ".",
          "", "## Monte Carlo error (2,000 bootstrap resamples of whole joint tuples; 5% / "
          "median / 95%)", ""]  # fmt: skip
    for k, v in js["mc"].items():
        ir = k.startswith("IR")
        L.append(f"- {k}: {' / '.join(fmt(x, ir) for x in v)}")
    L += ["", "tally-11-open's (its resampling): "
          + "; ".join(f"{k} {' / '.join(fmt(x, k.startswith('IR')) for x in v)}"
                      for k, v in js["mc_t11"].items()) + ".", ""]  # fmt: skip
    L += [
        "Bounded variant, other cuts (review check): every minimal pair of passed part-A "
        "edges whose cut leaves no failed edge inside a part, in place of the end rule:",
        "",
    ]
    for k, v in js["bounded_cuts_A"].items():
        L.append(f"- cut {k}: " + "; ".join(f"{a} {fmt(x, a.startswith('IR'))}"
                                             for a, x in v.items()))  # fmt: skip
    if not js["bounded_cuts_A"]:
        L.append(
            "- none: no pair of passed part-A edges is such a minimal cut (a single edge, "
            "R111-R117 or R114-R111, already is one; read in allfrechet, see the record)."
        )
    L.append("")
    for key, lab, ir in (("loo", "HM common r without W41", False),
                         ("loo_ir", "IR eleven", True)):  # fmt: skip
        lo = js[key]
        L.append(
            f"Leave one out, joint {lab} ({fmt(lo['base'], ir)}): "
            + "; ".join(
                f"{g} {fmt(x, ir)} ({r11.fchg(r11.change(x, lo['base']))})"
                for g, x in lo["drop"].items()
            )
            + f". **Carried by: {', '.join(lo['carried']) or 'no single factor'}.**"
        )
        L.append("")
    L += [
        "Cache folders opened in the report run (audit hook): "
        + ", ".join(js["opened_folders"])
        + ".",
        "",
    ]
    return "\n".join(L) + "\n"


def check_md(js: Mapping[str, Any]) -> str:  # pragma: no cover - formatting only
    L = ["# tally-12-joint: trace and checks (before any reading)", ""]
    L.append(render_trace(js["trace"]))
    L += ["## Check E on ISO3-keyed open doses (abs(rho) >= 0.20 on >= 30 cells binds)", "",
          "| Pair | rho | cells | binds | tally-11-open rho (cells) | edge here |",
          "|---|---:|---:|---|---|---|"]  # fmt: skip
    edges = {f"{a}~{b}" for a, b in js["edges"]}
    for k, v in js["check_E_iso3"].items():
        r = f"{v['rho']:+.3f}" if v["rho"] is not None and math.isfinite(v["rho"]) else "-"
        t = (f"{v['t11_rho']:+.3f} ({v['t11_n']})" if v.get("t11_rho") is not None
             and math.isfinite(v["t11_rho"]) else "-")  # fmt: skip
        L.append(
            f"| {k} | {r} | {v['n']} | {'yes' if v['bound'] else 'no'} | {t} | "
            f"{'yes' if k in edges else 'no'} |"
        )
    L += ["", "## Checks K and A per edge (dose correlation on ISO3 cells)", "",
          "| Part | Edge | cells | target (real rho, cell code) | check-E rho (dict code) | "
          "matched mean | 5-95% | share within 0.10 | random pairs mean (sd) | most extreme "
          "pair reachable | A | t corr at r 0 |", "|---|---|---:|---:|---:|---:|---|---:|---|"
          "---:|---|---:|"]  # fmt: skip
    for tag in ("A", "B"):
        for k, e in js["match"][tag].items():
            ck = js["check_E_iso3"].get(k, {})
            cr = ck.get("rho")
            L.append(
                f"| {tag} | {k} | {e['cells']} | {e['rho']:+.3f} | "
                f"{'-' if cr is None else f'{cr:+.3f}'} | {e['mean']:+.3f} | "
                f"{e['q05']:+.2f} to {e['q95']:+.2f} | {e['share_band']:.2f} | "
                f"{e['rand_mean']:+.3f} ({e['rand_sd']:.3f}) | {e['max_reach']:+.2f} | "
                f"{'yes' if e['A'] else '**NO**'} | {js['t_corr'][f'{tag} {k}']:+.3f} |"
            )
    L += ["", "## Check M (marginal from the tuples against the node's own first-n curve, max "
          "abs gap)", "", ", ".join(f"{k} {v:.1e}" for k, v in js["check_M"].items()), "",
          "IR mixes on the stored draws the tuples index (max abs t gap): "
          + ", ".join(f"{k} {v:.1e}" for k, v in js["align"].items()) + ".", "",
          f"Baseline gap against tally-11-open's record: {js['baseline_gap']:.2g}.",
          ""]  # fmt: skip
    return "\n".join(L) + "\n"
