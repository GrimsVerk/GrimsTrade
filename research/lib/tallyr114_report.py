"""Report of lane tally-r114 (research/cards/tally-r114.md): R114 added to the equity readings.

    uv run python -I research/lib/tallyr114.py checkx    # R114's cross-calendar check E (B)
    uv run python -I research/lib/tallyr114.py report    # -> results/tally-r114.md / .json

A (main): tally-8's readings, computed by tally-8's own report code twice: unchanged (baseline,
must equal results/tally-8.json) and with R114 among the new gates, its check-E group merged into
tally-8's new-gate groups. B (secondary): tally-9's readings by tally-9's own pieces (generic
Frechet tree, horizon map), baseline must equal results/tally-9.json, then R114 added last.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from datetime import UTC, datetime
from typing import Any

import numpy as np
import tally2 as t2
import tally3 as t3
import tally4 as t4
import tally6 as t6
import tally7_report as r7
import tally8 as t8
import tally8_report as r8
import tally9 as t9
import tally9_report as r9
import tallyr114 as tr

R2 = t2.R2
NAME = tr.NAME
SHOW = (0.0, 0.005, 0.01, 0.02, 0.04)
BIG = 0.10


# ------------------------------------------------------------------ pure pieces


def merged_groups(old: Sequence[Sequence[str]], name: str,
                  partners: Sequence[str]) -> tuple[tuple[str, ...], ...]:  # fmt: skip
    """tally-8's new-gate groups with `name` joined to every group holding one of its bound
    partners (union of bound pairs); unbound, it is its own group of one (independent)."""
    hit = [g for g in old if set(g) & set(partners)]
    rest = [tuple(g) for g in old if not set(g) & set(partners)]
    merged: list[str] = []
    for g in hit:
        merged += [x for x in g if x not in merged]
    loose = [p for p in partners if not any(p in g for g in old) and p not in merged]
    return (*rest, (*merged, *loose, name))


@contextmanager
def patched(groups: Sequence[Sequence[str]], extra: Mapping[str, Any]) -> Iterator[None]:
    """tally-8's report code with R114 among the new gates (its passes added to
    new_passes8) and the new-gate groups replaced."""
    d0 = r8.new_factor.__defaults__
    g0 = r8.NEW_GROUPS
    np0 = r8.new_passes8
    r8.new_factor.__defaults__ = (r8.LINKS, tuple(tuple(g) for g in groups))
    r8.NEW_GROUPS = tuple(tuple(g) for g in groups)
    r8.new_passes8 = lambda: {**np0(), **extra}  # type: ignore[assignment]
    try:
        yield
    finally:
        r8.new_factor.__defaults__ = d0
        r8.NEW_GROUPS = g0
        r8.new_passes8 = np0  # type: ignore[assignment]


@contextmanager
def order_with(name: str, monthly: bool) -> Iterator[None]:
    """tally-9's generic Frechet order with `name` added last; in E-S2's fixed monthly group
    if `monthly` (tally-8's card: the monthly new gates one bounded group)."""
    o0, m0, y0 = t9.ORDER, r9.MONTHLY_NEW, t9.ONE_YEAR
    t9.ORDER = (*o0, name)
    if monthly:
        r9.MONTHLY_NEW = (*m0, name)
    t9.ONE_YEAR = (*y0, name)
    try:
        yield
    finally:
        t9.ORDER, r9.MONTHLY_NEW, t9.ONE_YEAR = o0, m0, y0


# ------------------------------------------------------------------ loading (need the cache)


def r114_passes() -> dict[str, Any]:  # pragma: no cover - needs the cache
    z = tr.load_draws()
    a = np.load(tr.cache_dir() / f"A-{NAME}.npz")
    return {"z": z, "passes": t2.rule_d(z, 2), "years": float(a["distinct"]) / 12,
            "rows": int(a["rows"]), "A0": (float(a["gap0"]), float(a["gap1"]))}  # fmt: skip


def check_ok() -> dict[str, Any]:  # pragma: no cover - needs the cache
    return dict(json.loads((tr.cache_dir() / "check-ok.json").read_text()))


def check_x() -> str:  # pragma: no cover - needs the cache
    """R114's cross-calendar check E by tally-9's aggregation (monthly -> quarterly cells
    against the quarterly gates, monthly -> annual cells against the annual gates)."""
    ds = r9.all_doses()
    mine = r9.monthly_iso(NAME)
    res: dict[str, Any] = {}

    def agg(months: int) -> tuple[t3.Dose, list[t3.Dose]]:
        need = 3 if months == 3 else 9
        return t9.to_period(mine, months, need), [
            t9.to_period(mine, months, need, last_only=True),
            t9.to_period(mine, months, need, move=1),
            t9.to_period(mine, months, need, move=-1),
        ]

    for months, others, kind in ((3, r9.QUARTERLY, "monthly -> quarterly"),
                                 (12, r9.ANNUAL, "monthly -> annual")):  # fmt: skip
        main, sens = agg(months)
        for o in others:
            rho, n = t3.dict_corr(main, ds[o])
            sv = [t3.dict_corr(s, ds[o]) for s in sens]
            res[f"{NAME}~{o}"] = {"rho": rho, "n": n, "how": t9.combine_e(rho, n), "kind": kind,
                                  "sens": [[a, b] for a, b in sv],
                                  "sens_bound": [t9.combine_e(a, b) for a, b in sv]}  # fmt: skip
    (tr.cache_dir() / "check-E-cross.json").write_text(json.dumps(res, default=float))
    L = ["", "## Check E across calendars (for reading B; tally-9's aggregation, outcome-start "
         "aligned; sensitivities: last month only, moved +1 / -1 period, shown, do not decide)",
         "", "| Gate | with | kind | rho | cells | combination | sensitivities rho (cells) |",
         "|---|---|---|---:|---:|---|---|"]  # fmt: skip
    for k, v in res.items():
        a, b = k.split("~")
        rho = f"{v['rho']:+.3f}" if math.isfinite(v["rho"]) else "-"
        sens = "; ".join(f"{x:+.2f} ({n})" if math.isfinite(x) else f"- ({n})"
                         for x, n in v["sens"])  # fmt: skip
        L.append(f"| {a} | {b} | {v['kind']} | {rho} | {v['n']} | {v['how']} | {sens} |")
    return "\n".join(L) + "\n"


def bound_partners(ce: Mapping[str, Any]) -> list[str]:
    out = []
    for k, v in ce.items():
        if v["how"] == "bound":
            a, b = k.split("~")
            out.append(b if a == NAME else a)
    return out


# ------------------------------------------------------------------ reading A (tally-8's)


def reading_a(p114: Mapping[str, Any], partners: Sequence[str]) -> dict[str, Any]:
    """tally-8's report run unchanged (baseline) and with R114 (its check-E group merged)."""
    olds = [p for p in partners if p not in t8.NEW]
    if olds:
        raise SystemExit(f"R114 bound with old gate(s) {olds}: pattern not written (card)")
    groups = merged_groups(r8.NEW_GROUPS, NAME, partners)
    js8 = json.loads((t3.RESULTS / "tally-8.json").read_text())
    _, base = r8.report()
    with patched(groups, {NAME: p114}):
        _, new = r8.report()
    rows = []
    gap = 0.0
    for k, v in base["readings"].items():
        stored = js8["readings"][k]["new"]
        b = v["new"]
        if math.isfinite(stored) and math.isfinite(b):
            gap = max(gap, abs(stored - b))
        rows.append({"key": k, "tally8": stored, "baseline": b, "new": new["readings"][k]["new"],
                     "ir": "IR" in k})  # fmt: skip
    return {"groups": [list(g) for g in groups], "rows": rows, "baseline_gap": gap,
            "baseline_ok": gap < 1e-6 and base["ir_baseline_curve_gap"] < 1e-12,
            "loo": new["loo"], "carried": new["carried"],
            "per_gate_R114": new["per_gate"][NAME]}  # fmt: skip


def mc_a(p114: Mapping[str, Any], groups: Sequence[Sequence[str]],
         nb: int = 2000) -> dict[str, list[float]]:  # fmt: skip  # pragma: no cover
    """Monte Carlo error of reading A: R114's draws resampled, every other gate fixed (the
    pieces of tally8_report.report for the four headline readings)."""
    import tally3_report as r3  # noqa: F401
    import tally5 as t5

    newp = {**r8.new_passes8(), NAME: p114}
    new = list(newp)
    newp7 = r7.new_passes()
    t7js = json.loads((t3.RESULTS / "tally-7.json").read_text())
    old_c = r7.common_r(newp7, True, bool(t7js["bound115"]))
    t6.use(t6.NEW)
    js2 = json.loads((t3.RESULTS / "tally-2.json").read_text())["J"]
    po = {n: 1 - t2.on_fine(t2.rule_d(t2.load_outside(n), t2.need(n)).mean(axis=1), t2.R1)
          for n in t2.OUTSIDE}  # fmt: skip
    qe = {n: 1 - t2.on_fine(t2.rule_d(t3.load_draws(f"{n}-PS"), t3.need(n)).mean(axis=1), R2)
          for n in ("W41n", "W50")}  # fmt: skip
    qf: dict[str, np.ndarray] = {**po, **qe, "F5": t2.on_fine(np.array(js2["F5"]), R2)}
    qf.update({n: r8.fine_q(v) for n, v in newp7.items()})
    qf.update({n: r8.fine_q(v) for n, v in newp.items()})
    one = [n for n in new if n in t8.ONE_YEAR]
    j3 = r7.j3_curves(None)
    q106b = qf["R106b"]
    mix, add_t5 = r7.ir_mixes({**newp7, **newp})
    add_eq = [n for n in t5.ADD_EQ if n in add_t5]
    k_w41 = list(old_c)[1]
    rng = np.random.default_rng([tr.SEED, tr.GI, 99])
    out: dict[str, list[float]] = {"common r without W41": [], "J3 main x one-year": [],
                                   "IR with additions": [], "IR eleven": []}  # fmt: skip
    pz = p114["passes"]
    with patched(groups, {}):
        for _ in range(nb):
            idx = rng.integers(0, pz.shape[1], pz.shape[1])
            qq = dict(qf)
            qq[NAME] = 1 - t2.on_fine(pz[:, idx].mean(axis=1), R2)
            m2 = dict(mix)
            m2[NAME] = mix[NAME][:, idx]
            out["common r without W41"].append(
                r7.r_of(old_c[k_w41] * r8.new_factor(qq, ["W39", "R106b"], new))["r95"]
            )
            out["J3 main x one-year"].append(
                r7.r_of(r8.whole_bound(j3["main"] * q106b, qq, one, ["R106"]))["r95"]
            )
            ic = r8.ir_curves(m2, add_eq, new)
            out["IR with additions"].append(r7.ir_of(ic["equity with additions"])["IR95"])
            out["IR eleven"].append(r7.ir_of(ic["equity main (eleven)"])["IR95"])
    return {k: [float(np.quantile(v, a)) for a in (0.05, 0.5, 0.95)] for k, v in out.items()}


# ------------------------------------------------------------------ reading B (tally-9's)


def reading_b(p114: Mapping[str, Any], b114: Sequence[tuple[str, str]],
              nb: int = 2000) -> dict[str, Any]:  # fmt: skip  # pragma: no cover
    """tally-9's ordinary and horizon-matched readings (its bindings), then R114 added last."""
    import tally5 as t5

    t6.use(t6.NEW)
    js9 = json.loads((t3.RESULTS / "tally-9.json").read_text())
    ce_new = json.loads((t9.cache_dir() / "check-E.json").read_text())
    hj = json.loads((t9.cache_dir() / "hmap.json").read_text())
    bd9 = (
        r9.bound_of(r9.ce8())
        + r9.bound_of({k: v for k, v in ce_new.items() if v["kind"].startswith("same")})
        + r9.bound_of({k: v for k, v in ce_new.items() if not v["kind"].startswith("same")})
    )
    newp7 = r7.new_passes()
    newp = {**r8.new_passes8(), "W125": r9.w125_passes(), NAME: p114}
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
    qf.update({n: r8.fine_q(v) for n, v in newp7.items()})
    qf.update({n: r8.fine_q(v) for n, v in newp.items()})
    hm = r9.hm_objects(hj)
    qa = r9.carried(qf, hm)
    new9 = [*t9.NEW8, "W125"]
    new10 = [*new9, NAME]
    bd10 = [*bd9, *b114]
    mix, add_t5 = r7.ir_mixes({**newp7, **newp})
    add_eq = [n for n in t5.ADD_EQ if n in add_t5]

    def ir_q(mx: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:
        q = {n: 1 - v.mean(axis=1) for n, v in mx.items()}
        q["F5"] = t4.fail_joint([mx[n] for n in t4.FIVE]).mean(axis=1)
        return q

    qi = ir_q(mix)

    def all_readings(qc: Mapping[str, np.ndarray], qir: Mapping[str, np.ndarray],
                     nw: list[str], bd: list[tuple[str, str]], hmq: Mapping[str, np.ndarray]
                     ) -> dict[str, float]:  # fmt: skip
        out: dict[str, float] = {}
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
        ic = r9.curves(r9.ir_bases(add_eq, nw), qir, nw, bd)
        for k, v in ic.items():
            out[f"IR :: {k} / IR95"] = r7.ir_of(v)["IR95"]
        return out

    base = all_readings(qf, qi, new9, bd9, qa)
    with order_with(NAME, monthly=True):
        new = all_readings(qf, qi, new10, bd10, qa)
        # stored tally-9 values for the baseline check
        stored: dict[str, float] = {}
        for r in js9["readings"]:
            nm = r["name"]
            if r["fam"] == "equity common r" and nm.endswith("/ r95"):
                stored[f"common r ordinary :: {nm}"] = r["+ W125, cross-calendar E"]
                stored[f"common r horizon-matched :: {nm}"] = r["horizon-matched"]
            elif r["fam"] == "J3 / tally-2 eight" and nm.endswith("/ r95"):
                stored[f"J3 :: {nm}"] = r["+ W125, cross-calendar E"]
            elif r["fam"] == "equity IR" and nm.endswith("/ IR95"):
                stored[f"IR :: {nm}"] = r["+ W125, cross-calendar E"]
        gaps = [abs(stored[k] - base[k]) for k in base if k in stored
                and math.isfinite(stored[k]) and math.isfinite(base[k])]  # fmt: skip
        miss = [k for k in base if k not in stored]
        # Monte Carlo error: R114's draws resampled
        rng = np.random.default_rng([tr.SEED, tr.GI, 98])
        pz = p114["passes"]
        mc: dict[str, list[float]] = {"HM common r without W41": [], "J3 main": [],
                                      "IR with additions": [], "IR eleven": []}  # fmt: skip
        cb = r9.common_bases(new10)
        ib = r9.ir_bases(add_eq, new10)
        one10 = [n for n in new10 if n in t9.ONE_YEAR]
        for _ in range(nb):
            idx = rng.integers(0, pz.shape[1], pz.shape[1])
            qq = dict(qf)
            qq[NAME] = 1 - t2.on_fine(pz[:, idx].mean(axis=1), R2)
            qqa = r9.carried(qq, hm)
            m2 = dict(mix)
            m2[NAME] = mix[NAME][:, idx]
            qim = ir_q(m2)
            mc["HM common r without W41"].append(
                r7.r_of(r9.curves({"x": cb["without W41"]}, qqa, new10, bd10)["x"])["r95"]
            )
            mc["J3 main"].append(
                r7.r_of(r9.curves({"x": r9.j3_bases()["J3 main"]}, qq, one10, bd10)["x"])["r95"]
            )
            icv = r9.curves({k: ib[k] for k in ("equity main (eleven)", "equity with additions")},
                            qim, new10, bd10)  # fmt: skip
            mc["IR with additions"].append(r7.ir_of(icv["equity with additions"])["IR95"])
            mc["IR eleven"].append(r7.ir_of(icv["equity main (eleven)"])["IR95"])
    return {"bound9": bd9, "bound114": list(b114), "baseline": base, "new": new,
            "stored": stored, "baseline_gap": max(gaps) if gaps else math.nan,
            "baseline_missing": miss,
            "baseline_ok": bool(gaps) and max(gaps) < 1e-12 and not miss,
            "mc": {k: [float(np.quantile(v, a)) for a in (0.05, 0.5, 0.95)]
                   for k, v in mc.items()}}  # fmt: skip


# ------------------------------------------------------------------ report


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    ck = check_ok()
    if not ck["ok"]:
        raise SystemExit("R114 did not pass its checks")
    p114 = r114_passes()
    partners = bound_partners(ck["check_E"])
    ra = reading_a(p114, partners)
    ra["mc"] = mc_a(p114, [tuple(g) for g in ra["groups"]])
    cx = json.loads((tr.cache_dir() / "check-E-cross.json").read_text())
    b114 = [(NAME, p) for p in partners] + [(NAME, k.split("~")[1]) for k, v in cx.items()
                                             if v["how"] == "bound"]  # fmt: skip
    rb = reading_b(p114, b114)
    pg = ra["per_gate_R114"]
    js: dict[str, Any] = {"check": ck, "check_E_cross": cx, "A": ra, "B": rb, "per_gate": pg}
    L = [f"# tally-r114: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-r114.md`; checks `results/tally-r114-check.md`. Post hoc, "
         f"descriptive. R114 enters the equity family (rule (d), 1,000 PS draws, SEED {tr.SEED}, "
         f"gate index {tr.GI}; per-calendar adapter). Every other gate on its stored draws.", "",
         "## R114: rule (d) power, %", "",
         "| rows | Y | mean t at r 0 | " + " | ".join(f"r {100 * r:g}%" for r in SHOW)
         + " | r50 | single-gate r95 | IR at r 1% | A0 gaps |",
         "|---:|---:|---:|" + "---:|" * len(SHOW) + "---:|---:|---:|---|",
         f"| {pg['rows']:,} | {pg['years']:.1f} | {pg['mean_t0']:+.2f} | "
         + " | ".join(f"{100 * x:.1f}" for x in pg["power"])
         + f" | {r7.fr(pg['r50'])} | {r7.fr(pg['r95'])} | {pg['IR_r1']:.3f} | "
         f"{pg['A0'][0]:.0e} / {pg['A0'][1]:.0e} |", ""]  # fmt: skip
    L += ["## A: tally-8's readings with R114 (the card's headline)", "",
          f"New-gate groups (check E): {ra['groups']}. Baseline (tally-8's report code "
          f"unchanged) against results/tally-8.json: largest gap {ra['baseline_gap']:.2g}: "
          f"**{'passes' if ra['baseline_ok'] else 'FAILS'}**. **bold** change = more than 10%.",
          "", "| Reading | tally-8 | baseline | **with R114** | change |",
          "|---|---:|---:|---:|---:|"]  # fmt: skip
    for r in ra["rows"]:
        f = r7.fi if r["ir"] else r7.fr
        L.append(f"| {r['key']} | {f(r['tally8'])} | {f(r['baseline'])} | **{f(r['new'])}** | "
                 f"{r7.frel(r['new'], r['baseline'])} |")  # fmt: skip
    L += ["", "Monte Carlo error (2,000 resamples of R114's draws, the rest fixed; 5% / median / "
          "95%): " + "; ".join(f"{k} " + " / ".join(r7.fi(x) if k.startswith("IR") else r7.fr(x)
                                                     for x in v)
                                for k, v in ra["mc"].items()) + ".", ""]  # fmt: skip
    L += ["Leave one out (25% line), IR95 with R114:"]
    for tag, d in ra["loo"].items():
        L.append(
            f"- {tag}: "
            + "; ".join(f"{g} {r7.fi(v)}" for g, v in d.items())
            + f". Carried by: {', '.join(ra['carried'][tag]) or 'no single gate'}."
        )
    L += ["", "## B: tally-9's readings with R114 (secondary)", "",
          f"tally-9's bindings {rb['bound9']}; R114's {rb['bound114']}. Baseline (tally-9's "
          f"pieces, no R114) against results/tally-9.json: largest gap {rb['baseline_gap']:.2g}"
          f"{'; missing ' + str(rb['baseline_missing']) if rb['baseline_missing'] else ''}: "
          f"**{'passes' if rb['baseline_ok'] else 'FAILS'}**.", "",
          "| Reading | tally-9 (stored) | baseline | **with R114** | change |",
          "|---|---:|---:|---:|---:|"]  # fmt: skip
    for k, b in rb["baseline"].items():
        f = r7.fi if k.startswith("IR") else r7.fr
        nv = rb["new"][k]
        L.append(f"| {k} | {f(rb['stored'].get(k, math.nan))} | {f(b)} | **{f(nv)}** | "
                 f"{r7.frel(nv, b)} |")  # fmt: skip
    L += ["", "Monte Carlo error (R114 resampled; 5% / median / 95%): " + "; ".join(
        f"{k} " + " / ".join(r7.fi(x) if k.startswith("IR") else r7.fr(x) for x in v)
        for k, v in rb["mc"].items()) + "."]  # fmt: skip
    return "\n".join(L) + "\n", js
