"""Report of lane tally-8 (research/cards/tally-8.md): the equity family's tallies re-read with
the new gates that passed their checks (R106, R111, R117, W121; R114 dropped at the check),
bond printed unchanged.

    uv run python -I research/lib/tally8.py report    # -> results/tally-8.md / .json

Every reading is computed twice on the stored draws: without the new gates (baseline: must equal
tally-7's "new" value, results/tally-7.json) and with them. Dependence (check E): R106 is bound
with W39, W64 and R106b (old gates) and enters as min(product of the old factors present,
q_R106); where W39 sits inside tally-joint-1's joint JST cluster (J3, not separable) R106 enters
by the bound with the whole reading; R111 and R117 are bound with each other (min); W121 is
independent.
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
import tally7 as t7
import tally7_report as r7
import tally8 as t8
from snaps import p8_guard  # P8-origin draws: reproduction only (p8-slip-2)

R2 = t2.R2
SHOW = (0.0, 0.005, 0.01, 0.02, 0.04)
OLD_NEW = t7.NEW  # tally-7's gates: old here
LINKS: dict[str, tuple[str, ...]] = {"R106": ("W39", "W64", "R106b")}
NEW_GROUPS: tuple[tuple[str, ...], ...] = (("R111", "R117"),)


# ------------------------------------------------------------------ pure combination


def new_factor(q: Mapping[str, np.ndarray], old_present: Sequence[str], new: Sequence[str],
               links: Mapping[str, Sequence[str]] = LINKS,
               new_groups: Sequence[Sequence[str]] = NEW_GROUPS) -> np.ndarray:  # fmt: skip
    """Multiplier turning a reading's curve (old gates `old_present`, independent factors) into
    the curve with the new gates: a new gate linked to old gates present enters as min(product
    of those old factors, its own q) in place of that product; new gates bound with each other
    enter by their min; the rest as independent factors."""
    one = np.ones_like(next(iter(q.values())))
    out = one.copy()
    done: set[str] = set()
    for n, olds in links.items():
        if n not in new:
            continue
        pres = [o for o in olds if o in old_present]
        if pres:
            prod = np.prod([q[o] for o in pres], axis=0)
            out = out * r7.safe_ratio(np.minimum(prod, q[n]), prod)
        else:
            out = out * q[n]
        done.add(n)
    for grp in new_groups:
        mem = [g for g in grp if g in new and g not in done]
        if mem:
            out = out * np.minimum.reduce([q[m] for m in mem])
            done.update(mem)
    for n in new:
        if n not in done:
            out = out * q[n]
    return out


def whole_bound(f_old: np.ndarray, q: Mapping[str, np.ndarray], new: Sequence[str],
                linked: Sequence[str]) -> np.ndarray:  # fmt: skip
    """Bound with the whole reading for linked new gates whose old partner is not separable:
    min(F_old, q of each linked new gate) x the other new gates (independent, or by their
    group's min)."""
    lk = [n for n in new if n in linked]
    out = np.minimum.reduce([f_old, *[q[n] for n in lk]]) if lk else f_old.copy()
    rest = [n for n in new if n not in lk]
    if rest:
        out = out * new_factor(q, [], rest, {}, NEW_GROUPS)
    return out


def ir_curves(mix: Mapping[str, np.ndarray], add_eq: Sequence[str], new: Sequence[str],
              drop: str | None = None) -> dict[str, np.ndarray]:  # fmt: skip
    """tally-7's equity IR readings (W115 by min with the five, R106b independent) with the new
    gates; `drop` leaves one gate out (leave one out)."""
    q = {n: 1 - m.mean(axis=1) for n, m in mix.items()}
    five = [n for n in t4.FIVE if n != drop]
    f5 = t4.fail_joint([mix[n] for n in five]).mean(axis=1)
    f5b = np.minimum(f5, q["W115"]) if drop != "W115" else f5
    newd = [n for n in new if n != drop]
    ind11 = [n for n in (*t4.OUT3, *t4.NEW) if n != drop]
    adds = [n for n in add_eq if n != drop]
    r106b = [] if drop == "R106b" else ["R106b"]

    def eq(olds: Sequence[str]) -> np.ndarray:
        out = f5b.copy()
        for n in olds:
            out = out * q[n]
        return out * new_factor(q, olds, newd)

    cur = {
        "equity main (eleven)": eq([*ind11, *r106b]),
        "equity without W41 (ten)": eq([n for n in (*ind11, *r106b) if n != "W41"]),
        "equity with additions": eq([*ind11, *adds, *r106b]),
        "equity with additions, without W41": eq([n for n in (*ind11, *adds, *r106b)
                                                  if n != "W41"]),
    }  # fmt: skip
    if drop is None:
        import tally5 as t5

        jst_add = [n for n in ("W64", "R53") if n in add_eq]
        rest_add = [n for n in add_eq if n not in jst_add]
        jextra = ["R106"] if "R106" in new else []
        jst = np.minimum.reduce([q[n] for n in (*t5.JST, *jst_add, "R106b", *jextra)])
        s2 = np.minimum.reduce([f5, q["W57"], q["W50"], q["W115"]])
        e2 = s2 * jst
        for n in rest_add:
            e2 = e2 * q[n]
        mon = [n for n in t8.MONTHLY if n in new]
        if mon:
            e2 = e2 * np.minimum.reduce([q[n] for n in mon])
        cur["equity with additions, E-S2"] = e2
    return cur


# ------------------------------------------------------------------ loading (need the cache)


def new_passes8() -> dict[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    ok = json.loads((t8.cache_dir() / "check-ok.json").read_text())["ok"]
    out = {}
    for n in t8.NEW:
        if not ok.get(n):
            continue
        z = t8.load_draws(n)
        a = np.load(p8_guard(t8.cache_dir() / f"A-{n}.npz"))
        out[n] = {"z": z, "passes": t2.rule_d(z, 2), "years": float(a["distinct"]) / t8.PER_YEAR[n],
                  "rows": int(a["rows"]), "A0": (float(a["gap0"]), float(a["gap1"]))}  # fmt: skip
    return out


def fine_q(v: Mapping[str, Any]) -> np.ndarray:
    return 1 - t2.on_fine(v["passes"].mean(axis=1), R2)


def r_of(f: np.ndarray) -> dict[str, float]:
    return r7.r_of(f)


def ir_of(f: np.ndarray) -> dict[str, float]:
    return r7.ir_of(f)


def common_new(old: Mapping[str, np.ndarray], qf: Mapping[str, np.ndarray],
               new: Sequence[str]) -> dict[str, np.ndarray]:  # fmt: skip
    """tally-7's common-r readings (old) with the new gates. qf: fine-grid fail curves of the
    new gates and of W39 / R106b / W38 / W41n / W57 / W50 / W115 and 'F5' (the five)."""
    keys = list(old)
    out = {}
    for k in keys[:3]:  # main, without W41, calibrated: W39 and R106b are separable factors
        out[k] = old[k] * new_factor(qf, ["W39", "R106b"], new)
    k3 = keys[3]  # E-S2: R106 joins the JST min group; the monthly ones one bounded group
    blk = np.minimum.reduce([qf["F5"], qf["W57"], qf["W50"], qf["W115"]])
    jst = [qf[n] for n in ("W38", "W39", "W41n", "R106b", *(["R106"] if "R106" in new else []))]
    e2 = blk * np.minimum.reduce(jst)
    mon = [n for n in t8.MONTHLY if n in new]
    if mon:
        e2 = e2 * np.minimum.reduce([qf[n] for n in mon])
    out[k3] = e2
    return out


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    import tally3_report as r3
    import tally5 as t5

    ck = json.loads((t8.cache_dir() / "check-ok.json").read_text())
    ce = ck["check_E"]
    newp = new_passes8()
    new = list(newp)
    newp7 = r7.new_passes()
    t7js = json.loads((t3.RESULTS / "tally-7.json").read_text())
    cur7 = {k: v["new"] for k, v in t7js["readings"].items()}
    bound115 = bool(t7js["bound115"])
    js: dict[str, Any] = {"check_E": ce, "entering": new, "per_gate": {}, "readings": {},
                          "family": {g: list(v) for g, v in t8.FAMILY.items()},
                          "dropped": [n for n in t8.NEW if not ck["ok"].get(n)]}  # fmt: skip
    L = [f"# tally-8: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-8.md`; checks `results/tally-8-check.md`. Post hoc, "
         f"descriptive. New gates entering: {', '.join(new)} (rule (d), 1,000 PS draws each, "
         f"SEED {t8.SEED}); dropped at the check: {', '.join(js['dropped']) or 'none'}. Every "
         "other gate on its stored draws (tally-6's corrected side; tally-7's W115 and R106b). "
         "Check E: R106 bound with W39, W64, R106b (enters as min(product of those present, "
         "q_R106); with the whole reading in J3, where W39 is inside the joint JST cluster); "
         "R111 bound with R117 (min); W121 independent.", ""]  # fmt: skip
    # per gate
    L += ["## The new gates: rule (d) power, %", "",
          "| Gate | rows | Y | mean t at r 0 | " + " | ".join(f"r {100 * r:g}%" for r in SHOW)
          + " | r50 | single-gate r95 | IR at r 1% | A0 gaps |",
          "|---|---:|---:|---:|" + "---:|" * len(SHOW) + "---:|---:|---:|---|"]  # fmt: skip
    for n, v in newp.items():
        rates = list(v["passes"].mean(axis=1))
        pw = [float(np.interp(math.sqrt(r), np.sqrt(R2), rates)) for r in SHOW]
        dl = np.nanmean(v["z"]["t"][0][None, :] - v["z"]["t"], axis=1)
        ir1 = float(np.interp(0.1, np.sqrt(R2), dl) / math.sqrt(v["years"]))
        r50, r95 = t3.r_level(rates, 0.5), t3.r_level(rates, 0.95)
        mt0 = float(np.nanmean(v["z"]["t"][0]))
        js["per_gate"][n] = {"rates": rates, "power": pw, "r50": r50, "r95": r95, "IR_r1": ir1,
                             "years": v["years"], "rows": v["rows"], "mean_t0": mt0,
                             "draws": int(v["passes"].shape[1]), "A0": v["A0"]}  # fmt: skip
        L.append(f"| {n} | {v['rows']:,} | {v['years']:.1f} | {mt0:+.2f} | "
                 + " | ".join(f"{100 * x:.1f}" for x in pw)
                 + f" | {r7.fr(r50)} | {r7.fr(r95)} | {ir1:.3f} | {v['A0'][0]:.0e} / "
                 f"{v['A0'][1]:.0e} |")  # fmt: skip
    L += ["", "mean t at r 0 on the fitter's side (negative = the predicted side).", ""]
    rows: list[tuple[str, str, float, float, float, bool]] = []
    # ---- common r (tally-3 readings, fine grid)
    old_c = r7.common_r(newp7, True, bound115)
    t6.use(t6.NEW)
    js2 = json.loads((t3.RESULTS / "tally-2.json").read_text())["J"]
    po = {n: 1 - t2.on_fine(t2.rule_d(t2.load_outside(n), t2.need(n)).mean(axis=1), t2.R1)
          for n in t2.OUTSIDE}  # fmt: skip
    qe = {n: 1 - t2.on_fine(t2.rule_d(t3.load_draws(f"{n}-PS"), t3.need(n)).mean(axis=1), R2)
          for n in ("W41n", "W50")}  # fmt: skip
    qf: dict[str, np.ndarray] = {**po, **qe, "F5": t2.on_fine(np.array(js2["F5"]), R2)}
    qf.update({n: fine_q(v) for n, v in newp7.items()})
    qf.update({n: fine_q(v) for n, v in newp.items()})
    new_c = common_new(old_c, qf, new)
    for k in old_c:
        for lv in ("r95", "r90"):
            stored = cur7.get(f"tally-3 equity, common r :: {k} / {lv}", math.nan)
            rows.append(("tally-3 equity, common r", f"{k} / {lv}", stored, r_of(old_c[k])[lv],
                         r_of(new_c[k])[lv], False))  # fmt: skip
    # post hoc (after the rates): R111's outcome is one month, so its r is a far larger
    # yearly effect than a one-year gate's; the headline without it, for comparison
    no111 = [n for n in new if n != "R111"]
    k1 = list(old_c)[1]
    for lv in ("r95", "r90"):
        nv = r_of(old_c[k1] * new_factor(qf, ["W39", "R106b"], no111))[lv]
        rows.append(("tally-3 equity, common r", f"{k1}, new gates without R111 (post hoc) / {lv}",
                     math.nan, r_of(old_c[k1])[lv], nv, False))  # fmt: skip
    # ---- J3 and tally-2's calibrated eight (one-year new gates)
    one = [n for n in new if n in t8.ONE_YEAR]
    j3 = r7.j3_curves(None)
    q106b = qf["R106b"]
    j3n = {}
    for k in ("main", "S1: W57 bounded with the five"):
        old = j3[k] * q106b
        j3n[k] = whole_bound(old, qf, one, ["R106"])
        for lv in ("r95", "r90"):
            stored = cur7.get(f"tally-joint-1 J3 (tally-2's eight), common r :: {k} x R106b / {lv}",
                              math.nan)  # fmt: skip
            rows.append(("tally-joint-1 J3 (tally-2's eight), common r",
                         f"{k} x R106b x one-year new / {lv}", stored, r_of(old)[lv],
                         r_of(j3n[k])[lv], False))  # fmt: skip
    c8 = r3.tally2_curves()
    oldcal = c8["main, calibrated"] * q106b
    newcal = oldcal * new_factor(qf, ["W39", "R106b"], one)
    for lv in ("r95", "r90"):
        stored = cur7.get("tally-2 (eight), common r :: main, calibrated (post hoc) x R106b"
                          f" / {lv}",
                          math.nan)  # fmt: skip
        rows.append(("tally-2 (eight), common r", f"main, calibrated x R106b x one-year new / {lv}",
                     stored, r_of(oldcal)[lv], r_of(newcal)[lv], False))  # fmt: skip
    # ---- IR
    allp = {**newp7, **newp}
    mix, add_t5 = r7.ir_mixes(allp)
    add_eq = [n for n in t5.ADD_EQ if n in add_t5]
    ib = ir_curves(mix, add_eq, ())
    inew = ir_curves(mix, add_eq, new)
    t7c = r7.tallies7(mix, add_t5, OLD_NEW, bound115, loo_too=False)["curves"]
    gap_t7 = max(float(np.max(np.abs(ib[k] - t7c[k]))) for k in ib)
    js["ir_baseline_curve_gap"] = gap_t7
    for k in ("equity main (eleven)", "equity without W41 (ten)", "equity with additions",
              "equity with additions, E-S2", "equity with additions, without W41"):  # fmt: skip
        for lv in ("IR95", "IR90"):
            stored = cur7.get(f"tally-4 / tally-5 equity, IR :: {k} / {lv}", math.nan)
            rows.append(("tally-4 / tally-5 equity, IR", f"{k} / {lv}", stored, ir_of(ib[k])[lv],
                         ir_of(inew[k])[lv], True))  # fmt: skip
    # ---- bond (unchanged; printed from tally-7)
    for k in ("bond J2 six, IR95", "bond with W74, IR95"):
        s = cur7[f"bond (no new gate) :: {k}"]
        rows.append(("bond (no new gate)", k, s, s, s, True))
    for k in ("bond J2 joint r95 (headline)", "bond J2 joint r90"):
        s = cur7[f"bond (no new gate) :: {k}"]
        rows.append(("bond (no new gate)", k, s, s, s, False))
    base_ok = all((not math.isfinite(s)) or (not math.isfinite(b)) or abs(s - b) < 1e-6
                  for _, _, s, b, _, _ in rows)  # fmt: skip
    base_gap = max((abs(s - b) for _, _, s, b, _, _ in rows
                    if math.isfinite(s) and math.isfinite(b)), default=math.nan)  # fmt: skip
    js["baseline_ok"], js["baseline_max_gap"] = base_ok, base_gap
    L += ["## Readings: tally-7 (current) / this lane without the new gates (baseline) / with "
          "them", "",
          f"Baseline check (this lane's code without the new gates against tally-7's values): "
          f"largest gap {base_gap:.2g}; IR curves against tally-7's code {gap_t7:.1e}: "
          f"**{'passes' if base_ok and gap_t7 < 1e-12 else 'FAILS'}**. Change = new / baseline - "
          "1; **bold** = more than 10%.", "",
          f"| Family / record | Reading | tally-7 | baseline | **with {', '.join(new)}** | "
          "change |",
          "|---|---|---:|---:|---:|---:|"]  # fmt: skip
    for fam, k, s, b, nv, ir in rows:
        f = r7.fi if ir else r7.fr
        L.append(f"| {fam} | {k} | {f(s)} | {f(b)} | **{f(nv)}** | {r7.frel(nv, b)} |")
        js["readings"][f"{fam} :: {k}"] = {"current": s, "baseline": b, "new": nv,
                                           "rel": t6.rel(nv, b)}  # fmt: skip
    # ---- Monte Carlo error: the new gates' draws resampled, everything else fixed
    rng = np.random.default_rng([t8.SEED, 99])
    nb = 2000
    mc: dict[str, list[float]] = {"common r without W41": [], "J3 main x one-year": [],
                                  "IR with additions": [], "IR eleven": []}  # fmt: skip
    k_w41 = list(old_c)[1]
    for _ in range(nb):
        qq = dict(qf)
        m2 = dict(mix)
        for n, v in newp.items():
            idx = rng.integers(0, v["passes"].shape[1], v["passes"].shape[1])
            qq[n] = 1 - t2.on_fine(v["passes"][:, idx].mean(axis=1), R2)
            m2[n] = mix[n][:, idx]
        mc["common r without W41"].append(
            r_of(old_c[k_w41] * new_factor(qq, ["W39", "R106b"], new))["r95"]
        )
        mc["J3 main x one-year"].append(r_of(whole_bound(j3["main"] * q106b, qq, one,
                                                         ["R106"]))["r95"])  # fmt: skip
        ic = ir_curves(m2, add_eq, new)
        mc["IR with additions"].append(ir_of(ic["equity with additions"])["IR95"])
        mc["IR eleven"].append(ir_of(ic["equity main (eleven)"])["IR95"])
    js["mc"] = {k: [float(np.quantile(v, x)) for x in (0.05, 0.5, 0.95)] for k, v in mc.items()}
    L += ["", f"Monte Carlo error ({nb:,} resamples of the new gates' draws, every other gate "
          "fixed; 5% / median / 95%): " + "; ".join(
              f"{k} " + " / ".join(r7.fi(x) if k.startswith("IR") else r7.fr(x) for x in v)
              for k, v in js["mc"].items()) + "."]  # fmt: skip
    # ---- leave one out (25% line)
    L += ["", "## Leave one out (25% line), IR95 with the new gates", ""]
    loo: dict[str, dict[str, float]] = {}
    carried: dict[str, list[str]] = {}
    for tag, adds in (("equity main (eleven)", []), ("equity with additions", add_eq)):
        base = ir_of(inew[tag])["IR95"]
        d = {}
        for g in (*t4.EQUITY, *adds, *OLD_NEW, *new):
            d[g] = ir_of(ir_curves(mix, add_eq if adds else [], new, drop=g)[tag])["IR95"]
        loo[tag] = d
        carried[tag] = [g for g, v in d.items() if v > (1 + t8.LOO_RULE) * base]
        L.append(f"- {tag} + tally-7's two + the new (IR95 {r7.fi(base)}): "
                 + "; ".join(f"{g} {r7.fi(v)} ({100 * (v / base - 1):+.0f}%)" for g, v in d.items())
                 + f". **Carried by: {', '.join(carried[tag]) or 'no single gate'}.**")  # fmt: skip
    js["loo"], js["carried"] = loo, carried
    # ---- family table
    L += ["", "## Family assignment (card)", "", "| Gate | family | reason | state |",
          "|---|---|---|---|"]  # fmt: skip
    for g, (fam, why, pend) in t8.FAMILY.items():
        if pend:
            st = "pending (not merged): no headline"
        elif t8.enters(g):
            st = "enters" if g in new else "dropped at the check (card's rank-side rule)"
        else:
            st = "outside every reading"
        L.append(f"| {g} | {fam} | {why} | {st} |")
    return "\n".join(L) + "\n", js
