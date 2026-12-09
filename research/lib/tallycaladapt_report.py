"""Report of lane tally-calendar-adapters (research/cards/tally-calendar-adapters.md): tally-9's
equity readings, R114 in as tally-r114's reading B, with R117 and W115 swapped for their draws
on the per-calendar adapter.

    uv run python -I research/lib/tallycaladapt.py report   # -> results/tally-calendar-adapters.*

Baselines: the stored draws without R114 must give results/tally-9.json, with R114
results/tally-r114.json (reading B "new"), both with gap 0.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from contextlib import AbstractContextManager, nullcontext
from datetime import UTC, datetime
from typing import Any

import numpy as np
import tally2 as t2
import tally3 as t3
import tally4 as t4
import tally6 as t6
import tally7_report as r7
import tally8_report as r8
import tally9 as t9
import tally9_report as r9
import tallycaladapt as tc
import tallyr114_report as rr

R2 = t2.R2
SHOW = (0.0, 0.005, 0.01, 0.02, 0.04)
R114 = "R114"
HEAD = {
    "common r horizon-matched :: without W41 / r95": ("HM common r without W41 (headline)", 2),
    "J3 :: J3 main / r95": ("J3 main", 2),
    "IR :: equity main (eleven) / IR95": ("IR95 eleven", 3),
    "IR :: equity with additions / IR95": ("IR95 with additions", 3),
    "common r horizon-matched :: without W41, E-S2 / r95": ("E-S2 common r (HM)", 2),
    "IR :: equity with additions, E-S2 / IR95": ("E-S2 IR95 with additions", 3),
}


def mix_one(v: Mapping[str, Any]) -> np.ndarray:  # pragma: no cover - needs the cache
    """tally7_report.ir_mixes's new-gate step for one gate (tally-4's map, own years)."""
    import tally5 as t5

    t = v["z"]["t"]
    dl = t5.delta_scaled(t, np.ones(t.shape[1]))
    out: np.ndarray = t4.mixed(v["passes"], t4.ir_map(dl, R2, v["years"]))
    return out


def ir_q(mx: Mapping[str, np.ndarray], drop: str | None = None) -> dict[str, np.ndarray]:
    """tally-9's IR fail curves (the five's joint fail), `drop` left out (fail curve 1)."""
    q = {n: 1 - v.mean(axis=1) for n, v in mx.items()}
    five = [n for n in t4.FIVE if n != drop]
    q["F5"] = t4.fail_joint([mx[n] for n in five]).mean(axis=1)
    if drop is not None and drop not in t4.FIVE:
        q[drop] = np.ones_like(q["F5"])
    return q


P8_GATES = ("W50", "W53", "W54", "W55", "W56")


def p8_pairs(ce: Sequence[tuple[str, Mapping[str, Any]]], new: Sequence[str],
             bound: Sequence[tuple[str, str]]) -> list[tuple[str, str]]:  # fmt: skip
    """(new gate, W50 / W53-W56) for every check E pair of a new gate with one of them that is
    not already bound (p8-exit-1's conservative default: bound)."""
    have = {tuple(sorted(x)) for x in bound}
    out: list[tuple[str, str]] = []
    for k, _ in ce:
        a, b = k.split("~")
        g, o = (a, b) if a in new else (b, a)
        if g in new and o in P8_GATES and tuple(sorted((g, o))) not in have:
            out.append((g, o))
            have.add(tuple(sorted((g, o))))
    return out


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


class World:  # pragma: no cover - needs the cache
    """Every fail curve and IR mix of tally-9's readings, R114 included; gates swappable."""

    def __init__(self) -> None:
        import tally5 as t5

        t6.use(t6.NEW)
        ce_new = json.loads((t9.cache_dir() / "check-E.json").read_text())
        self.hj = json.loads((t9.cache_dir() / "hmap.json").read_text())
        self.bd9 = (
            r9.bound_of(r9.ce8())
            + r9.bound_of({k: v for k, v in ce_new.items() if v["kind"].startswith("same")})
            + r9.bound_of({k: v for k, v in ce_new.items() if not v["kind"].startswith("same")})
        )
        ck114 = rr.check_ok()
        cx = json.loads((rr.tr.cache_dir() / "check-E-cross.json").read_text())
        partners = rr.bound_partners(ck114["check_E"])
        self.b114 = [(R114, p) for p in partners] + [
            (R114, k.split("~")[1]) for k, v in cx.items() if v["how"] == "bound"
        ]
        # p8-exit-1 (coordinator, 2026-12-09): check E pairs with W50 or W53-W56 rest on
        # P8-origin doses; conservative default: bound (a sensitivity, marked as such)
        self.p8 = p8_pairs([*ce_new.items(), *cx.items()], [*t9.NEW8, "W125", R114],
                           [*self.bd9, *self.b114])  # fmt: skip
        self.newp7 = r7.new_passes()
        self.p114 = rr.r114_passes()
        self.newp = {**r8.new_passes8(), "W125": r9.w125_passes(), R114: self.p114}
        js2 = json.loads((t3.RESULTS / "tally-2.json").read_text())["J"]
        f5 = t2.on_fine(np.array(js2["F5"]), R2)
        f5i = t2.on_fine(np.array(js2["F5_ind"]), R2)
        cal = t2.calibrate(f5, f5i, [t2.on_fine(t2.TALLY1_D[n], t2.R1) for n in t2.JOINT])
        po = {n: 1 - t2.on_fine(t2.rule_d(t2.load_outside(n), t2.need(n)).mean(axis=1), t2.R1)
              for n in t2.OUTSIDE}  # fmt: skip
        qe = {n: 1 - t2.on_fine(t2.rule_d(t3.load_draws(f"{n}-PS"), t3.need(n)).mean(axis=1), R2)
              for n in t3.EQUITY}  # fmt: skip
        j3 = r7.j3_curves(None)
        qf: dict[str, np.ndarray] = {**po, **qe, "F5": f5, "CAL": cal, "J3": j3["main"],
                                     "J3S1": j3["S1: W57 bounded with the five"]}  # fmt: skip
        qf.update({n: r8.fine_q(v) for n, v in self.newp7.items()})
        qf.update({n: r8.fine_q(v) for n, v in self.newp.items()})
        self.qf = qf
        self.hm = r9.hm_objects(self.hj)
        self.mix, add_t5 = r7.ir_mixes({**self.newp7, **self.newp})
        self.add_eq = [n for n in t5.ADD_EQ if n in add_t5]
        self.new9 = [*t9.NEW8, "W125"]
        self.new10 = [*self.new9, R114]
        self.stored = {**self.newp7, **self.newp}

    def swapped(self, sub: Mapping[str, Mapping[str, Any]]
                ) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:  # fmt: skip
        qf, mix = dict(self.qf), dict(self.mix)
        for n, v in sub.items():
            qf[n] = r8.fine_q(v)
            mix[n] = mix_one(v)
        return qf, mix

    def readings(self, qc: Mapping[str, np.ndarray], mix: Mapping[str, np.ndarray],
                 with114: bool, p8: bool = False) -> dict[str, float]:  # fmt: skip
        """tally-r114's all_readings (tally-9's pieces), R114 added last when with114; with
        every check E pair with W50 / W53-W56 bound when p8."""
        nw = self.new10 if with114 else self.new9
        bd = [*self.bd9, *self.b114] if with114 else list(self.bd9)
        if p8:
            bd += [x for x in self.p8 if x[0] in nw]
        hmq = r9.carried(qc, self.hm)
        qir = ir_q(mix)
        out: dict[str, float] = {}
        with order(with114):
            one = [n for n in nw if n in t9.ONE_YEAR]
            for tag, q in (("ordinary", qc), ("horizon-matched", hmq)):
                cc = r9.curves(r9.common_bases(nw), q, nw, bd)
                for k, v in cc.items():
                    out[f"common r {tag} :: {k} / r95"] = r7.r_of(v)["r95"]
                nn = [n for n in nw if n != "R111"]
                v = r9.curves({"x": r9.common_bases(nn)["without W41"]}, q, nn, bd)["x"]
                out[f"common r {tag} :: without W41, new gates without R111 (post hoc) / r95"] = (
                    r7.r_of(v)["r95"]
                )
            for k, base in r9.j3_bases().items():
                out[f"J3 :: {k} / r95"] = r7.r_of(r9.curves({"x": base}, qc, one, bd)["x"])["r95"]
            ic = r9.curves(r9.ir_bases(self.add_eq, nw), qir, nw, bd)
            for k, v in ic.items():
                out[f"IR :: {k} / IR95"] = r7.ir_of(v)["IR95"]
        return out

    def three(self, qc: Mapping[str, np.ndarray], mix: Mapping[str, np.ndarray],
              drop: str | None = None) -> dict[str, float]:  # fmt: skip
        """MC / leave-one-out pieces (R114 in): HM common r without W41, J3 main, IR eleven,
        IR with additions; `drop` left out (fail curve 1)."""
        nw, bd = self.new10, [*self.bd9, *self.b114]
        qa = r9.carried(qc, self.hm)
        if drop is not None:
            qa = {**qa, drop: np.ones_like(qa["F5"])}
        with order(True):
            one = [n for n in nw if n in t9.ONE_YEAR]
            hm = r9.curves({"x": r9.common_bases(nw)["without W41"]}, qa, nw, bd)["x"]
            j3 = r9.curves({"x": r9.j3_bases()["J3 main"]}, qc, one, bd)["x"]
            ib = r9.ir_bases(self.add_eq, nw)
            icv = r9.curves({k: ib[k] for k in ("equity main (eleven)", "equity with additions")},
                            ir_q(mix, drop), nw, bd)  # fmt: skip
        return {"HM common r without W41": r7.r_of(hm)["r95"], "J3 main": r7.r_of(j3)["r95"],
                "IR eleven": r7.ir_of(icv["equity main (eleven)"])["IR95"],
                "IR with additions": r7.ir_of(icv["equity with additions"])["IR95"]}  # fmt: skip


def order(on: bool) -> AbstractContextManager[None]:
    """tallyr114_report.order_with(R114, monthly=True) when on, else nothing."""
    return rr.order_with(R114, monthly=True) if on else nullcontext()


def stored9() -> dict[str, float]:  # pragma: no cover - needs the cache
    """tally-9's stored values keyed as the readings (tallyr114_report.reading_b's map)."""
    js9 = json.loads((t3.RESULTS / "tally-9.json").read_text())
    out: dict[str, float] = {}
    for r in js9["readings"]:
        nm = r["name"]
        if r["fam"] == "equity common r" and nm.endswith("/ r95"):
            out[f"common r ordinary :: {nm}"] = r["+ W125, cross-calendar E"]
            out[f"common r horizon-matched :: {nm}"] = r["horizon-matched"]
        elif r["fam"] == "J3 / tally-2 eight" and nm.endswith("/ r95"):
            out[f"J3 :: {nm}"] = r["+ W125, cross-calendar E"]
        elif r["fam"] == "equity IR" and nm.endswith("/ IR95"):
            out[f"IR :: {nm}"] = r["+ W125, cross-calendar E"]
    return out


def gap(a: Mapping[str, float], b: Mapping[str, float]) -> tuple[float, list[str]]:
    miss = [k for k in a if k not in b]
    gs = [abs(a[k] - b[k]) for k in a if k in b and math.isfinite(a[k]) and math.isfinite(b[k])]
    gs += [0.0 if a[k] == b[k] else math.inf for k in a if k in b
           and not (math.isfinite(a[k]) and math.isfinite(b[k]))]  # fmt: skip
    return (max(gs) if gs else math.nan), miss


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    ck = json.loads((tc.cache_dir() / "check-ok.json").read_text())
    ok = [n for n in tc.GATES if ck[n]["ok"]]
    w = World()
    newp = {n: tc.passes(n) for n in ok}
    old = {n: w.stored[n] for n in ok}
    js: dict[str, Any] = {"check": ck, "adapted": ok, "bound9": w.bd9, "bound114": w.b114}
    # ---- per gate
    js["per_gate"] = {n: {"old": per_gate(old[n]), "new": per_gate(newp[n])} for n in ok}
    js["per_gate"][R114] = per_gate(w.p114)
    if "R117" in ok:
        a = np.array(js["per_gate"][R114]["rates"])
        b_new = np.array(js["per_gate"]["R117"]["new"]["rates"])
        b_old = np.array(js["per_gate"]["R117"]["old"]["rates"])
        js["R114_vs_R117"] = {"r": list(R2), "R114_minus_R117new": list(a - b_new),
                              "R114_minus_R117old": list(a - b_old),
                              "R114_above_new_at": [float(r) for r, x in zip(R2, a - b_new,
                                                                             strict=True)
                                                    if x > 0]}  # fmt: skip
    # ---- baselines
    q0, m0 = w.swapped({})
    base9 = w.readings(q0, m0, False)
    base10 = w.readings(q0, m0, True)
    g9, miss9 = gap(base9, stored9())
    js114 = json.loads((t3.RESULTS / "tally-r114.json").read_text())["B"]["new"]
    g10, miss10 = gap(base10, js114)
    js["baseline"] = {"tally9_gap": g9, "tally9_missing": miss9, "r114_gap": g10,
                      "r114_missing": miss10,
                      "ok": g9 == 0.0 and g10 == 0.0 and not miss9 and not miss10}  # fmt: skip
    if not js["baseline"]["ok"]:
        raise SystemExit(f"baseline gap: tally-9 {g9} {miss9}; tally-r114 {g10} {miss10}")
    # ---- steps
    steps: dict[str, dict[str, float]] = {"baseline (tally-9 + R114)": base10}
    for lab, sub, with114 in ((f"{n} adapted", [n], True) for n in ok):
        qs, ms = w.swapped({n: newp[n] for n in sub})
        steps[lab] = w.readings(qs, ms, with114)
    qb, mb = w.swapped(newp)
    steps["both adapted (headline)"] = w.readings(qb, mb, True)
    steps["both adapted, without R114 (tally-9's set)"] = w.readings(qb, mb, False)
    steps["p8-exit-1 bound: baseline"] = w.readings(q0, m0, True, p8=True)
    steps["p8-exit-1 bound: both adapted"] = w.readings(qb, mb, True, p8=True)
    js["p8_pairs"] = w.p8
    js["max_abs_change"] = {
        lab: max(abs(steps[lab][k] - ref[k]) for k in ref)
        for lab, ref in ((s_, base10) for s_ in steps if not s_.startswith("p8"))
    }
    pb = steps["p8-exit-1 bound: baseline"]
    js["max_abs_change"]["p8-exit-1 bound: both adapted vs p8 baseline"] = max(
        abs(steps["p8-exit-1 bound: both adapted"][k] - pb[k]) for k in pb
    )
    js["tally9_without_R114"] = base9
    js["steps"] = steps
    head = "both adapted (headline)"
    js["moves"] = {k: tc.moves(steps[head][k], base10[k], d) for k, (_, d) in HEAD.items()}
    # ---- Monte Carlo error: the adapted gates' draws resampled, the rest fixed
    rng = np.random.default_rng([tc.SEED["R117"], 99, 7])
    mc: dict[str, list[float]] = {k: [] for k in ("HM common r without W41", "J3 main",
                                                  "IR eleven", "IR with additions")}  # fmt: skip
    mixn = {n: mix_one(newp[n]) for n in ok}
    for _ in range(2000):
        qq, m2 = dict(qb), dict(mb)
        for n in ok:
            pz = newp[n]["passes"]
            idx = rng.integers(0, pz.shape[1], pz.shape[1])
            qq[n] = 1 - t2.on_fine(pz[:, idx].mean(axis=1), R2)
            m2[n] = mixn[n][:, idx]
        for k, v in w.three(qq, m2).items():
            mc[k].append(v)
    js["mc"] = {k: [float(np.quantile(v, a)) for a in (0.05, 0.5, 0.95)] for k, v in mc.items()}
    # ---- leave one out (25% line), headline state
    full = w.three(qb, mb)
    lists = {  # tally-9's lists, R114 added
        "HM common r without W41": ["F5", "W115", "W38", "W39", "W57", "W41n", "W50", "R106b",
                                    *w.new10],
        "IR eleven": [*t4.EQUITY, "W115", "R106b", *w.new10],
        "IR with additions": [*t4.EQUITY, *w.add_eq, "W115", "R106b", *w.new10],
    }  # fmt: skip
    allg = sorted({g for v in lists.values() for g in v})
    every = {g: w.three(qb, mb, drop=g) for g in allg}
    js["loo_base"] = full
    js["loo"] = {k: {g: every[g][k] for g in gl} for k, gl in lists.items()}
    js["carried"] = {k: [g for g, v in d.items() if v > 1.25 * full[k]]
                     for k, d in js["loo"].items()}  # fmt: skip
    return render(js), js


def render(js: Mapping[str, Any]) -> str:  # pragma: no cover - formatting only
    fr, fi, frel = r7.fr, r7.fi, r7.frel
    st = js["steps"]
    b = st["baseline (tally-9 + R114)"]
    pb8 = st["p8-exit-1 bound: baseline"]
    L = [f"# tally-calendar-adapters: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-calendar-adapters.md`; checks "
         "`results/tally-calendar-adapters-check.md`. Post hoc, descriptive. Adapted gates "
         f"(per-calendar adapter, 1,000 PS draws on each gate's earlier seeds): {js['adapted']}. "
         "Every other gate on its stored draws; R114 in as tally-r114's reading B.", "",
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
    bl = js["baseline"]
    L += ["", "## Baselines", "",
          f"Stored draws, no R114, against results/tally-9.json: largest gap {bl['tally9_gap']:.2g}"
          f"; with R114 against results/tally-r114.json (B): {bl['r114_gap']:.2g}: "
          f"**{'passes' if bl['ok'] else 'FAILS'}**.", "",
          "## Change table (95%)", "",
          "| Reading | " + " | ".join(st) + " | change (headline) |",
          "|---|" + "---:|" * (len(st) + 1)]  # fmt: skip
    for k in b:
        f = fi if k.startswith("IR") else fr
        L.append(f"| {k} | " + " | ".join(f(st[s][k]) for s in st) + " | "
                 + frel(st["both adapted (headline)"][k], b[k]) + " |")  # fmt: skip
    L += ["", "Largest absolute change against the baseline (headline columns against "
          "'baseline (tally-9 + R114)'; the p8 adapted column against the p8 baseline): "
          + "; ".join(f"{k} {v:.3g}" for k, v in js["max_abs_change"].items()) + ".", "",
          "p8-exit-1 columns (sensitivity, not the lane's yardstick change): every check E pair "
          "of a new gate with W50 or W53-W56 set to bound (excluded under p8-exit-1: those "
          f"doses are P8-origin), pairs added {js['p8_pairs']}. Change of the p8 baseline "
          "against tally-9 + R114: " + "; ".join(
              f"{HEAD[k][0]} {frel(pb8[k], b[k])}" for k in HEAD) + "."]  # fmt: skip
    L += ["", "Headline moves (more than 10% or a change in the quoted rounding): "
          + "; ".join(f"{HEAD[k][0]} {'MOVES' if v else 'no'}" for k, v in js["moves"].items())
          + ".", "",
          "Monte Carlo error (2,000 resamples of the adapted gates' draws, the rest fixed; 5% / "
          "median / 95%): " + "; ".join(f"{k} " + " / ".join(fi(x) if k.startswith("IR")
                                                             else fr(x) for x in v)
                                        for k, v in js["mc"].items()) + ".", "",
          "## Leave one out (25% line), headline state", ""]  # fmt: skip
    for k in ("HM common r without W41", "IR eleven", "IR with additions"):
        f = fi if k.startswith("IR") else fr
        base = js["loo_base"][k]
        L.append(f"- {k} ({f(base)}): " + "; ".join(
            f"{g} {f(v)} ({frel(v, base)})" for g, v in js["loo"][k].items())
            + f". **Carried by: {', '.join(js['carried'][k]) or 'no single gate'}.**")  # fmt: skip
    return "\n".join(L) + "\n"
