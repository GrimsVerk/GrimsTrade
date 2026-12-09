"""Report of lane tally-10-joint (research/cards/tally-10-joint.md): the linked gates' joint
fail rate from the constrained re-pairing of their own draws (tally10joint.match), against
tally-9's independent product and Frechet chain.

    uv run python -I research/lib/tally10joint.py report   # -> results/tally-10-joint.md / .json
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

import numpy as np
import tally2 as t2
import tally3 as t3
import tally4 as t4
import tally6 as t6
import tally7_report as r7
import tally9 as t9
import tally9_report as r9
import tally10joint as tj

R2 = t2.R2
NEW9 = (*t9.NEW8, "W125")
COMP = ("F5", "W115", "W121", "R111", "R117", "R106", "W39", "R106b", "W64")
PAIR = ("W125", "R53")
BASE_COMMON = ("F5", "W115", "W38", "W39", "W57", "W41n", "W50", "R106b")
BASE_IR = ("F5", "W115", "W38", "W39", "W57", "W41", "W41n", "W50", "R106b")


def common_sets() -> dict[str, tuple[str, ...]]:
    """Gates (nodes) of tally-9's common-r readings re-read here (with all new gates)."""
    wo = (*BASE_COMMON, *NEW9)
    return {
        "without W41": wo,
        "main": (*wo, "W41"),
        "without W41, new gates without R111 (post hoc)": tuple(g for g in wo if g != "R111"),
    }


def ir_sets(add_eq: Sequence[str]) -> dict[str, tuple[str, ...]]:
    el = (*BASE_IR, *NEW9)
    return {
        "equity main (eleven)": el,
        "equity without W41 (ten)": tuple(g for g in el if g != "W41"),
        "equity with additions": (*el, *add_eq),
        "equity with additions, without W41": tuple(g for g in (*el, *add_eq) if g != "W41"),
    }


def joint_curve(members: Sequence[str], per: Mapping[str, np.ndarray],
                tup: Mapping[str, np.ndarray], idx: np.ndarray | None = None
                ) -> np.ndarray:  # fmt: skip
    """Mean over tuples of the product of the members' per-draw curves (grid x draws)."""
    if not members:
        return np.ones(next(iter(per.values())).shape[0])
    n = len(next(iter(tup.values())))
    ix = np.arange(n) if idx is None else idx
    prod = None
    for m in members:
        v = per[m][:, np.asarray(tup[m])[ix]]
        prod = v if prod is None else prod * v
    assert prod is not None
    out: np.ndarray = prod.mean(axis=1)
    return out


R106_GROUP = ("W39", "R106b", "W64")  # R106's tally-8 partners (check A failed on all three)


def reading(gates: Sequence[str], marg: Mapping[str, np.ndarray],
            per: Mapping[str, np.ndarray] | None, tup: Mapping[str, np.ndarray] | None,
            idx: Mapping[str, np.ndarray] | None = None, bound_failed: bool = False,
            comps: Sequence[Sequence[str]] = (COMP, PAIR)) -> np.ndarray:  # fmt: skip
    """Joint component(s) from the tuples (per is None: every gate independent), the rest a
    product of marginals. bound_failed (post hoc, after check A): the edges whose matched
    correlation fell short (R106 with W39 / R106b / W64; W125 with R53) get the Frechet bound
    instead: P(all) <= min(P(rest with R106), P(rest without R106) x P(group)), and
    min(q_W125, q_R53)."""
    out = np.ones_like(next(iter(marg.values())))
    rest = list(gates)
    if per is not None and tup is not None:
        for comp in comps:
            mem = [g for g in comp if g in gates]
            rest = [g for g in rest if g not in mem]
            ii = None if idx is None else idx[comp[0]]
            grp = [g for g in R106_GROUP if g in mem]
            if bound_failed and comp is PAIR and len(mem) == 2:
                out = out * np.minimum(marg[mem[0]], marg[mem[1]])
            elif bound_failed and comp is COMP and "R106" in mem and grp:
                core = [g for g in mem if g not in grp]
                j1 = joint_curve(core, per, tup, ii)
                j2 = joint_curve([g for g in core if g != "R106"], per, tup, ii)
                for g in grp:
                    j2 = j2 * marg[g]
                out = out * np.minimum(j1, j2)
            else:
                out = out * joint_curve(mem, per, tup, ii)
    for g in rest:
        out = out * marg[g]
    return out


# ------------------------------------------------------------------ loading (need the cache)


def fail_inputs() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Marginal fine fail curves of every gate (tally-9's qf / qa), per-draw fine curves of the
    linked nodes (ordinary and horizon-matched), IR mixes."""
    import tally8_report as r8

    t6.use(t6.NEW)
    js2 = json.loads((t3.RESULTS / "tally-2.json").read_text())["J"]
    f5 = t2.on_fine(np.array(js2["F5"]), R2)
    po = {n: 1 - t2.on_fine(t2.rule_d(t2.load_outside(n), t2.need(n)).mean(axis=1), t2.R1)
          for n in t2.OUTSIDE}  # fmt: skip
    qe = {n: 1 - t2.on_fine(t2.rule_d(t3.load_draws(f"{n}-PS"), t3.need(n)).mean(axis=1), R2)
          for n in t3.EQUITY}  # fmt: skip
    newp7 = r7.new_passes()
    newp = {**r8.new_passes8(), "W125": r9.w125_passes()}
    qf: dict[str, np.ndarray] = {**po, **qe, "F5": f5}
    qf.update({n: r8.fine_q(v) for n, v in newp7.items()})
    qf.update({n: r8.fine_q(v) for n, v in newp.items()})
    hj = json.loads((t9.cache_dir() / "hmap.json").read_text())
    hm = r9.hm_objects(hj)
    qa = r9.carried(qf, hm)
    import tallyr114_report as rr

    p114 = rr.r114_passes()
    qf["R114"] = 1 - t2.on_fine(p114["passes"].mean(axis=1), R2)
    qa["R114"] = qf["R114"]  # one-year outcome (joins J3): identity map
    allp = {**newp7, **newp}
    mix, add_t5 = r7.ir_mixes({**allp, "R114": p114})
    add_eq = [n for n in ("R53", "W64", "R64") if n in add_t5]
    # per-draw fine curves of the linked nodes
    passes: dict[str, tuple[np.ndarray, tuple[float, ...]]] = {}
    jp = {g: t2.rule_d(t2.load_joint(g, "J"), t2.need(g)) for g in t2.JOINT}
    n5 = min(v.shape[1] for v in jp.values())
    allf = np.ones_like(jp["W53"][:, :n5])
    for v in jp.values():
        allf &= ~v[:, :n5]
    passes["F5"] = (~allf, tuple(R2))  # "pass" = not all five fail
    passes["W39"] = (t2.rule_d(t2.load_outside("W39"), t2.need("W39")), tuple(t2.R1))
    for n, v in allp.items():
        passes[n] = (v["passes"], tuple(R2))
    import tally5 as t5

    for n in ("R53", "W64"):
        passes[n] = (t2.rule_d(t5.t3_like_draws(n), 2), tuple(R2))
    passes["R114"] = (p114["passes"], tuple(R2))
    per = {n: tj.fine_curves(*passes[n]) for n in (*COMP, *PAIR, "R114")}
    per_a = dict(per)
    for n, h in hm.items():
        if n in per_a:
            per_a[n] = tj.carry_draws(per[n], h)
    for n in ("R53", "W64"):
        qf[n] = 1 - t2.on_fine(passes[n][0].mean(axis=1), R2)
        qa[n] = qf[n]
    # IR per-draw fail weights
    fi = {n: 1 - v for n, v in mix.items()}
    fi["F5"] = t4.fail_joint([mix[n] for n in t2.JOINT])
    qi = {n: v.mean(axis=1) for n, v in fi.items()}
    return {"qf": qf, "qa": qa, "per": per, "per_a": per_a, "fi": fi, "qi": qi, "add_eq": add_eq,
            "hm": {n: hj[n] for n in hm}}  # fmt: skip


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    js9 = json.loads((t3.RESULTS / "tally-9.json").read_text())
    rows9 = {(r["fam"], r["name"]): r for r in js9["readings"]}
    # ---- baseline: tally-9's own report through this lane's checkout
    _, b9 = r9.report()
    gaps = []
    for r in b9["readings"]:
        o = rows9[(r["fam"], r["name"])]
        for k in ("baseline", "+ W125", "+ W125, cross-calendar E", "horizon-matched",
                  "HM, tally-8 set", "HM + W125, tally-8 E"):  # fmt: skip
            a, b = r[k], o[k]
            if math.isfinite(a) or math.isfinite(b):
                gaps.append(abs(a - b) if math.isfinite(a) and math.isfinite(b) else math.inf)
    js: dict[str, Any] = {"baseline_gap": max(gaps), "baseline_ok": max(gaps) == 0.0}
    fin = fail_inputs()
    mt = {t: json.loads((tj.cache_dir() / f"match-{t}.json").read_text())
          for t in ("main", "spread")}  # fmt: skip
    n = mt["main"]["n"]
    js["n"] = n
    js["edges"] = {t: m["edges"] for t, m in mt.items()}
    js["record_rho"] = record_rho()
    js["prep"] = prep_info()
    js["check_E_iso3"] = check_e_iso3()
    tups = {t: {k: np.asarray(v) for k, v in m["tuples"].items()} for t, m in mt.items()}
    rng = np.random.default_rng([tj.SEED, 3])
    tups["random"] = {k: (np.arange(n) if k in ("F5", "W125") else rng.permutation(n))
                      for k in tups["main"]}  # fmt: skip
    # ---- check M: marginals from the tuples equal the stored curves
    gm = {}
    for k in (*COMP, *PAIR):
        a = fin["per"][k][:, tups["main"][k]].mean(axis=1)
        gm[k] = float(np.max(np.abs(a - fin["qf"][k])))
    js["check_M"] = gm
    # ---- t correlation at r 0 across matched pairs (per edge)
    js["t_corr"] = t_corr(tups["main"], n)
    # ---- readings
    out: list[dict[str, Any]] = []
    variants = ("main", "spread", "random")

    def r_line(fam: str, name: str, key9: str, gates: Sequence[str], q: Mapping[str, Any],
               per: Mapping[str, np.ndarray], ir: bool) -> None:  # fmt: skip
        f = r7.ir_of if ir else r7.r_of
        lv = "IR95" if ir else "r95"
        lv90 = "IR90" if ir else "r90"
        row: dict[str, Any] = {"fam": fam, "name": name, "ir": ir}
        for lvl in (lv, lv90):
            o = rows9.get((fam if fam != "equity common r (HM)" else "equity common r",
                           f"{key9} / {lvl}"))  # fmt: skip
            hm = fam.endswith("(HM)")
            row[f"t9_indep {lvl}"] = (o["HM + W125, tally-8 E"] if hm else o["+ W125"]) if o \
                else math.nan  # fmt: skip
            fr = "horizon-matched" if hm else "+ W125, cross-calendar E"
            row[f"t9_frechet {lvl}"] = o[fr] if o else math.nan
            row[f"product {lvl}"] = f(reading(gates, q, None, None))[lvl]
            for v in variants:
                row[f"{v} {lvl}"] = f(reading(gates, q, per, tups[v]))[lvl]
            row[f"bounded {lvl}"] = f(reading(gates, q, per, tups["main"], bound_failed=True))[lvl]
        out.append(row)

    for k, gs in common_sets().items():
        r_line("equity common r (HM)", k, k, gs, fin["qa"], fin["per_a"], False)
        r_line("equity common r", k, k, gs, fin["qf"], fin["per"], False)
    for k, gs in ir_sets(fin["add_eq"]).items():
        r_line("equity IR", k, k, gs, fin["qi"], fin["fi"], True)
    js["readings"] = out
    # ---- post hoc (after #528): R114 added, its four links re-paired (tuples "r114")
    t114 = {k: np.asarray(v) for k, v in json.loads(
        (tj.cache_dir() / "match-r114.json").read_text())["tuples"].items()}  # fmt: skip
    js["edges_r114"] = json.loads((tj.cache_dir() / "match-r114.json").read_text())["edges"]
    allc = ((*COMP, *PAIR, "R114"),)
    ph = {}
    for fam, k, gs, q, per, ir in (
        ("equity common r (HM)", "without W41", common_sets()["without W41"], fin["qa"],
         fin["per_a"], False),
        ("equity IR", "equity main (eleven)", ir_sets(fin["add_eq"])["equity main (eleven)"],
         fin["qi"], fin["fi"], True),
        ("equity IR", "equity with additions", ir_sets(fin["add_eq"])["equity with additions"],
         fin["qi"], fin["fi"], True),
    ):  # fmt: skip
        f = r7.ir_of if ir else r7.r_of
        lv = "IR95" if ir else "r95"
        g2 = (*gs, "R114")
        ph[f"{fam} :: {k}"] = {
            "without R114 (joint main)": f(reading(gs, q, per, tups["main"]))[lv],
            "with R114, joint (A failed on its edges)": f(reading(g2, q, per, t114,
                                                                  comps=allc))[lv],
            "with R114, product": f(reading(g2, q, None, None))[lv],
            "ir": ir,
        }  # fmt: skip
    js["post_hoc_r114"] = ph
    # ---- Monte Carlo error: bootstrap of whole tuples
    nb = 2000
    rb = np.random.default_rng([tj.SEED, 4])
    head = {
        "HM common r without W41": (common_sets()["without W41"], fin["qa"], fin["per_a"], False),
        "common r without W41": (common_sets()["without W41"], fin["qf"], fin["per"], False),
        "IR eleven": (ir_sets(fin["add_eq"])["equity main (eleven)"], fin["qi"], fin["fi"], True),
        "IR with additions": (ir_sets(fin["add_eq"])["equity with additions"], fin["qi"],
                              fin["fi"], True),
    }  # fmt: skip
    mc: dict[str, list[float]] = {k: [] for k in head}
    for _ in range(nb):
        idx = {"F5": rb.integers(0, n, n), "W125": rb.integers(0, n, n)}
        for k, (gs, q, per, ir) in head.items():
            f = reading(gs, q, per, tups["main"], idx)
            mc[k].append(r7.ir_of(f)["IR95"] if ir else r7.r_of(f)["r95"])
    for _ in range(nb):
        idx = {"F5": rb.integers(0, n, n), "W125": rb.integers(0, n, n)}
        for k, (gs, q, per, ir) in head.items():
            f = reading(gs, q, per, tups["main"], idx, bound_failed=True)
            mc.setdefault(k + ", A-failed edges bounded", []).append(
                r7.ir_of(f)["IR95"] if ir else r7.r_of(f)["r95"])  # fmt: skip
    js["mc"] = {k: [float(np.quantile(x, a)) for a in (0.05, 0.5, 0.95)] for k, x in mc.items()}
    # ---- leave one out on the joint headline
    gs, q, per, _ = head["HM common r without W41"]
    base = r7.r_of(reading(gs, q, per, tups["main"]))["r95"]
    loo = {}
    for g in gs:
        loo[g] = r7.r_of(reading([x for x in gs if x != g], q, per, tups["main"]))["r95"]
    loo["joint component (all linked)"] = r7.r_of(
        reading([x for x in gs if x not in COMP], q, per, tups["main"]))["r95"]  # fmt: skip
    js["loo"] = {"base": base, "drop": loo,
                 "carried": [g for g, x in loo.items() if x > 1.25 * base]}  # fmt: skip
    js["hm"] = fin["hm"]
    return render(js), js


def record_rho() -> dict[str, float]:  # pragma: no cover - needs the cache
    """The edges' rho as stored by tally-7 / tally-8 / tally-9 (their cells)."""
    out: dict[str, float] = {}
    for f in ("tally-7", "tally-8", "tally-9"):
        ce = json.loads((t3.RESULTS / f"{f}.json").read_text())["check_E"]
        for k, v in ce.items():
            a, b = k.replace("~", "-").split("-", 1)
            for x, y in ((a, b), (b, a)):
                out[f"{x}~{y}"] = float(v["rho"])
    return {f"{a}~{b}": out.get(f"{a}~{b}", math.nan) for a, b in tj.EDGES_CARD}


def check_e_iso3() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Found at the check (post hoc): tally-9's check E keyed the five's markets by ISO2 (only
    US / JP mapped), so monthly gates met the five on US / Japan cells only. The same pairs on
    every common market (ISO3), with tally-9's aggregation (main variant)."""
    ds = tj.real_dose_dicts()
    out: dict[str, Any] = {}
    for m in ("R111", "R117", "W121"):
        mq = t9.to_period(ds[m], 3, 3)
        for f in t2.JOINT:
            fx = {tj.ISO2_3.get(c, c): v for c, v in ds[f].items()}
            rho, nn = t3.dict_corr(mq, fx)
            r0, n0 = t3.dict_corr(mq, ds[f])
            out[f"{m}~{f}"] = {"rho": rho, "n": nn, "how": t9.combine_e(rho, nn), "rho_t9": r0,
                               "n_t9": n0, "how_t9": t9.combine_e(r0, n0)}  # fmt: skip
    return out


def prep_info() -> dict[str, tuple[int, float]]:  # pragma: no cover - needs the cache
    out = {}
    for nn in (*COMP, *PAIR):
        info = json.loads((tj.cache_dir() / f"prep-{nn}.json").read_text())
        for g in info["n"]:
            out[g] = (int(info["n"][g]), float(info["R"][g]))
    return out


def t_corr(tup: Mapping[str, np.ndarray], n: int) -> dict[str, float]:  # pragma: no cover
    """Correlation across joint tuples of the gates' t at r 0 (stored draws), per card edge."""
    import tally5 as t5
    import tally7 as t7
    import tally8 as t8

    tz: dict[str, np.ndarray] = {}
    for g in t2.JOINT:
        tz[g] = t2.load_joint(g, "J")["t"][0]
    tz["W39"] = t2.load_outside("W39")["t"][0]
    for g in ("W115", "R106b"):
        tz[g] = t7.load_draws(g)["t"][0]
    for g in t9.NEW8:
        tz[g] = t8.load_draws(g)["t"][0]
    tz["W125"] = t9.load_draws()["t"][0]
    for g in ("R53", "W64"):
        tz[g] = t5.t3_like_draws(g)["t"][0]
    out = {}
    for a, b in tj.EDGES_CARD:
        xa = tz[a][np.asarray(tup[tj.node(a)])]
        xb = tz[b][np.asarray(tup[tj.node(b)])]
        ok = np.isfinite(xa) & np.isfinite(xb)
        out[f"{a}~{b}"] = float(np.corrcoef(xa[ok], xb[ok])[0, 1])
    return out


def render(js: Mapping[str, Any]) -> str:  # pragma: no cover - formatting only
    L = [f"# tally-10-joint: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-10-joint.md`; checks `results/tally-10-joint-check.md`. "
         f"Post hoc, descriptive. {js['n']} joint tuples (constrained re-pairing of each gate's "
         "own stored draws).", "",
         f"Baseline (tally-9's report through this checkout against `results/tally-9.json`): "
         f"largest gap {js['baseline_gap']:.2g}: **{'passes' if js['baseline_ok'] else 'FAILS'}**.",
         "", "## Readings (95%; 90% in the json)", "",
         "| Family | Reading | tally-9 links ignored | product (this code) | random pairing | "
         "**joint (main)** | joint, spread kept | joint, A-failed edges bounded (post hoc) | "
         "tally-9 Frechet | joint vs Frechet |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for r in js["readings"]:
        f = r7.fi if r["ir"] else r7.fr
        lv = "IR95" if r["ir"] else "r95"
        L.append(f"| {r['fam']} | {r['name']} | {f(r['t9_indep ' + lv])} | "
                 f"{f(r['product ' + lv])} | {f(r['random ' + lv])} | **{f(r['main ' + lv])}** | "
                 f"{f(r['spread ' + lv])} | {f(r['bounded ' + lv])} | {f(r['t9_frechet ' + lv])} | "
                 f"{r7.frel(r['main ' + lv], r['t9_frechet ' + lv])} |")  # fmt: skip
    L += ["", "Monte Carlo error (2,000 bootstrap resamples of whole joint tuples; 5% / median / "
          "95%): " + "; ".join(f"{k} " + " / ".join(r7.fi(x) if k.startswith("IR") else
                                                     r7.fr(x) for x in v)
                                for k, v in js["mc"].items()) + ".", ""]  # fmt: skip
    L += ["## Post hoc: R114 added (after #528; the card's gate set was fixed before)", "",
          "R114's four links (R117 +0.57, R111 -0.31, W39 +0.38, R53 -0.29) re-paired on top of "
          "the main tuples; check A fails on all four (R114-R117 reaches "
          f"{js['edges_r114']['R114~R117']['mean']:+.2f}). Bounded instead, R114 changes "
          "nothing (its fail rate is above R117's at every r, tally-r114), i.e. the reading "
          "without R114.", "",
          "| Reading | joint main (without R114) | with R114, joint | with R114, product |",
          "|---|---:|---:|---:|"]  # fmt: skip
    for k, v in js["post_hoc_r114"].items():
        f = r7.fi if v["ir"] else r7.fr
        L.append(f"| {k} | {f(v['without R114 (joint main)'])} | "
                 f"{f(v['with R114, joint (A failed on its edges)'])} | "
                 f"{f(v['with R114, product'])} |")  # fmt: skip
    L.append("")
    lo = js["loo"]
    L += [f"Leave one out on the joint HM common r without W41 ({r7.fr(lo['base'])}): "
          + "; ".join(f"{g} {r7.fr(x)} ({100 * (x / lo['base'] - 1):+.0f}%)"
                      for g, x in lo["drop"].items())
          + f". **Carried by: {', '.join(lo['carried']) or 'no single factor'}.**", ""]  # fmt: skip
    return "\n".join(L) + "\n"


def check_md(js: Mapping[str, Any], prep: Mapping[str, Any]) -> str:  # pragma: no cover
    L = ["# tally-10-joint: checks (before any reading)", "",
         "## Check R: regenerated surrogate doses give the stored t at r 0 (max abs gap)", "",
         "| Gate | draws | gap | passes (< 1e-8) |", "|---|---:|---:|---|"]  # fmt: skip
    for g, (nn, gap) in prep.items():
        L.append(f"| {g} | {nn} | {gap:.1e} | {'yes' if gap < tj.TOL_R else 'NO'} |")
    L += ["", "## Check K and A: dose correlation per edge (ISO3 cells), real target and matched",
          "", "| Edge | cells | real rho (target) | record rho (tally-9 cells) | matched mean | "
          "5-95% | share within 0.10 | random pairs mean (sd) | A | spread kept: mean | "
          "t corr at r 0 (main) |",
          "|---|---:|---:|---:|---:|---|---:|---|---|---:|---:|"]  # fmt: skip
    for k, e in js["edges"]["main"].items():
        s = js["edges"]["spread"][k]
        rec = js.get("record_rho", {}).get(k, math.nan)
        L.append(f"| {k} | {e['cells']} | {e['rho']:+.3f} | {rec:+.3f} | {e['mean']:+.3f} | "
                 f"{e['q05']:+.2f} to {e['q95']:+.2f} | {e['share_band']:.2f} | "
                 f"{e['rand_mean']:+.3f} ({e['rand_sd']:.3f}) | {'yes' if e['A'] else 'NO'} | "
                 f"{s['mean']:+.3f} | {js['t_corr'][k]:+.3f} |")  # fmt: skip
    L += ["", "## Check M: marginal fail curve from the tuples against the stored curve (max abs "
          "gap)", "", ", ".join(f"{k} {v:.1e}" for k, v in js["check_M"].items()), ""]  # fmt: skip
    L += ["## Found at the check (post hoc): monthly gates against the five on every common "
          "market", "", "tally-9's check E keyed the five's markets by ISO2 (only US and JP "
          "mapped to ISO3), so a monthly gate met the five on US / Japan cells only.", "",
          "| Pair | rho (all markets) | cells | combination | tally-9 rho | cells | tally-9 "
          "combination |", "|---|---:|---:|---|---:|---:|---|"]  # fmt: skip
    for k, v in js["check_E_iso3"].items():
        L.append(f"| {k} | {v['rho']:+.3f} | {v['n']} | {v['how']} | {v['rho_t9']:+.3f} | "
                 f"{v['n_t9']} | {v['how_t9']} |")  # fmt: skip
    return "\n".join(L) + "\n"
