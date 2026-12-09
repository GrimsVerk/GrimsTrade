"""Report of lane tally-9 (research/cards/tally-9.md): horizon-matched equity common r, W125
added by tally-7's entry rules, and check E across calendars; every reading built by one generic
Frechet tree (tally9.build), which with tally-8's bindings, no W125 and the identity map gives
tally-8's values (baseline).

    uv run python -I research/lib/tally9.py checkE    # -> cache tally-9/check-E.json
    uv run python -I research/lib/tally9.py hmap      # -> cache tally-9/hmap.json
    uv run python -I research/lib/tally9.py report    # -> results/tally-9.md / .json
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

import numpy as np
import tally2 as t2
import tally3 as t3
import tally4 as t4
import tally6 as t6
import tally7_report as r7
import tally8 as t8
import tally9 as t9

R2 = t2.R2
FIVE = t2.JOINT
GROUPS: dict[str, tuple[str, ...]] = {
    "F5": FIVE, "CAL": FIVE, "J3": (*FIVE, "W38", "W39", "W57"),
    "J3S1": (*FIVE, "W38", "W39", "W57"),
}  # fmt: skip
MONTHLY_NEW = ("R111", "R117", "W121")
QUARTERLY = (*FIVE, "W115")
ANNUAL = ("W38", "W39", "W57", "W41n", "W50", "R106b", "R106", "R53", "W64", "R64", "W125")
W125_SAME = ("W38", "W39", "W41n", "R53", "W64", "R64", "R106b", "R106")
L, P, M = t9.leaf, "prod", "min"


# ------------------------------------------------------------------ reading trees (pure)


def common_bases(new: Sequence[str]) -> dict[str, list[Any]]:
    """tally-8's common-r readings as lists of independent top-level factors, before the new
    gates are added (E-S2: its fixed groups with the new gates already placed)."""
    f5b = (M, [L("F5"), L("W115")])
    ind = [L("W38"), L("W39"), L("W57")]
    jst = [L(n) for n in ("W38", "W39", "W41n", "R106b", "R106", "W125") if n in
           ("W38", "W39", "W41n", "R106b") or n in new]  # fmt: skip
    mon = [L(n) for n in MONTHLY_NEW if n in new]
    es2: list[Any] = [(M, [L("F5"), L("W57"), L("W50"), L("W115")]), (M, jst)]
    if mon:
        es2.append((M, mon))
    return {
        "main": [f5b, *ind, L("W41"), L("W41n"), L("W50"), L("R106b")],
        "without W41": [f5b, *ind, L("W41n"), L("W50"), L("R106b")],
        "without W41, calibrated": [
            (M, [L("CAL"), L("W115")]),
            *ind,
            L("W41n"),
            L("W50"),
            L("R106b"),
        ],  # fmt: skip
        "without W41, E-S2": es2,
    }


def j3_bases() -> dict[str, list[Any]]:
    return {
        "J3 main": [L("J3"), L("R106b")],
        "J3 S1": [L("J3S1"), L("R106b")],
        "tally-2 calibrated eight": [L("CAL"), L("W38"), L("W39"), L("W57"), L("R106b")],
    }


def ir_bases(add_eq: Sequence[str], new: Sequence[str]) -> dict[str, list[Any]]:
    f5b = (M, [L("F5"), L("W115")])
    ind = [L(n) for n in ("W38", "W39", "W57", "W41", "W41n", "W50")]
    nw41 = [x for x in ind if x[1] != "W41"]
    adds = [L(n) for n in add_eq]
    jst_add = [n for n in ("W64", "R53") if n in add_eq]
    rest = [L(n) for n in add_eq if n not in jst_add]
    jst = [L(n) for n in ("W38", "W39", "W41n", "W41", *jst_add, "R106b")]
    jst += [L(n) for n in ("R106", "W125") if n in new]
    mon = [L(n) for n in MONTHLY_NEW if n in new]
    es2: list[Any] = [(M, [L("F5"), L("W57"), L("W50"), L("W115")]), (M, jst), *rest]
    if mon:
        es2.append((M, mon))
    return {
        "equity main (eleven)": [f5b, *ind, L("R106b")],
        "equity without W41 (ten)": [f5b, *nw41, L("R106b")],
        "equity with additions": [f5b, *ind, *adds, L("R106b")],
        "equity with additions, without W41": [f5b, *nw41, *adds, L("R106b")],
        "equity with additions, E-S2": es2,
    }


def curves(bases: Mapping[str, list[Any]], q: Mapping[str, np.ndarray], new: Sequence[str],
           bound: Sequence[tuple[str, str]], only: Sequence[str] | None = None
           ) -> dict[str, np.ndarray]:  # fmt: skip
    """Every reading: base factors + the new gates (order t9.ORDER, restricted to `only` if
    given) added by the generic Frechet rule."""
    out = {}
    for k, base in bases.items():
        nn = [n for n in t9.ORDER if n in new and (only is None or n in only)]
        out[k] = t9.evaluate(t9.build(base, nn, bound, GROUPS), q)
    return out


# ------------------------------------------------------------------ loading (need the cache)


def ce8() -> dict[str, Any]:  # pragma: no cover - needs the cache
    return dict(json.loads((t8.cache_dir() / "check-ok.json").read_text())["check_E"])


def bound_of(ce: Mapping[str, Any]) -> list[tuple[str, str]]:
    out = []
    for k, v in ce.items():
        if v["how"] == "bound":
            a, b = k.split("~")
            out.append((a, b))
    return out


def w125_passes() -> dict[str, Any]:  # pragma: no cover - needs the cache
    z = t9.load_draws()
    a = np.load(t9.cache_dir() / "A-W125.npz")
    return {"z": z, "passes": t2.rule_d(z, 2), "years": float(a["distinct"]),
            "rows": int(a["rows"]), "A0": (float(a["gap0"]), float(a["gap1"]))}  # fmt: skip


def monthly_iso(name: str) -> dict[str, dict[int, float]]:  # pragma: no cover - needs the cache
    d = json.loads((t8.cache_dir() / f"dose-{name}.json").read_text())
    return {c: {int(k): float(v) for k, v in s.items()} for c, s in d.items()}


def all_doses() -> dict[str, dict[str, dict[int, float]]]:  # pragma: no cover - needs the cache
    """Real doses by ISO3 market: monthly (month index), quarterly (lendstd1's quarter index),
    annual (JST cell = outcome year - 1)."""
    import tally7 as t7

    out: dict[str, dict[str, dict[int, float]]] = {}
    old = t8.old_doses()
    out.update(old)  # W38 W39 W41n R106b R53 W64 R64 (annual) and W41 (monthly)
    for n in MONTHLY_NEW + ("R106",):
        out[n] = monthly_iso(n)
    w = json.loads((t9.cache_dir() / "dose-W125.json").read_text())
    out["W125"] = {c: {int(k) + 1: float(v) for k, v in s.items()} for c, s in w.items()}
    out["W57"] = t8.by_iso3(t7.jst_dose("W57"))
    out["W50"] = t8.by_iso3(t7.grid_dict(t3.load("W50").design))
    t7.set_quarter_offset()
    out.update(t7.quarterly_doses())
    out["W115"] = t8.by_iso3(t7.load_w115().extra["dose"])
    return out


def check_e() -> str:  # pragma: no cover - needs the cache
    """W125 same-calendar and the cross-calendar pairs (card Part C) -> cache check-E.json."""
    ds = all_doses()
    res: dict[str, Any] = {}

    def add(a: str, b: str, da: t3.Dose, db: t3.Dose, kind: str,
            sens: Sequence[tuple[t3.Dose, t3.Dose]] = ()) -> None:  # fmt: skip
        rho, n = t3.dict_corr(da, db)
        sv = [t3.dict_corr(x, y) for x, y in sens]
        res[f"{a}~{b}"] = {"rho": rho, "n": n, "how": t9.combine_e(rho, n), "kind": kind,
                           "sens": [[r, k] for r, k in sv],
                           "sens_bound": [t9.combine_e(r, k) for r, k in sv]}  # fmt: skip

    for o in W125_SAME:
        add("W125", o, ds["W125"], ds[o], "same calendar (annual)")

    def agg(name: str, months: int) -> tuple[t3.Dose, list[t3.Dose]]:
        need = 3 if months == 3 else 9
        main = t9.to_period(ds[name], months, need)
        sens = [
            t9.to_period(ds[name], months, need, last_only=True),
            t9.to_period(ds[name], months, need, move=1),
            t9.to_period(ds[name], months, need, move=-1),
        ]
        return main, sens

    for mname in MONTHLY_NEW:
        mq, sq = agg(mname, 3)
        for o in QUARTERLY:
            add(mname, o, mq, ds[o], "monthly -> quarterly", [(s, ds[o]) for s in sq])
        my, sy = agg(mname, 12)
        for o in ANNUAL:
            add(mname, o, my, ds[o], "monthly -> annual", [(s, ds[o]) for s in sy])
    wy, swy = agg("W41", 12)
    add("W125", "W41", ds["W125"], wy, "monthly -> annual", [(ds["W125"], s) for s in swy])
    (t9.cache_dir() / "check-E.json").write_text(json.dumps(res, default=float))
    return check_md(res)


def check_md(res: Mapping[str, Any]) -> str:
    ck = json.loads((t9.cache_dir() / "check-ok.json").read_text())  # pragma: no cover
    L2 = ["# tally-9: W125 adapter check and check E (before any rate)", "",
          "| Gate | rows (record) | DK lags | controls | record t | gate's own fit t (its fitter) "
          "| adapter t (same orientation) | gap to own fit | shifted calendars: max gap (rows "
          "equal) | side check: adapter t on the fitter's side, expected | reproduces |",
          "|---|---|---:|---:|---:|---:|---:|---:|---|---|---|",
          *ck["info"]["W125"]["lines"], "",
          "## Check E (abs(rho) >= 0.20 on >= 30 cells binds); sensitivities: last month only, "
          "aggregate moved +1 / -1 period (shown, do not decide)", "",
          "| Gate | with | kind | rho | cells | combination | sensitivities rho (cells) |",
          "|---|---|---|---:|---:|---|---|"]  # fmt: skip
    for k, v in res.items():
        a, b = k.split("~")
        sens = "; ".join(f"{r:+.2f} ({n})" if math.isfinite(r) else f"- ({n})"
                         for r, n in v["sens"]) or "-"  # fmt: skip
        rho = f"{v['rho']:+.3f}" if math.isfinite(v["rho"]) else "-"
        how = v["how"] + (" (a sensitivity binds)" if "bound" in v["sens_bound"]
                          and v["how"] != "bound" else "")  # fmt: skip
        L2.append(f"| {a} | {b} | {v['kind']} | {rho} | {v['n']} | {how} | {sens} |")
    return "\n".join(L2) + "\n"


def residual(d: Any, x: np.ndarray) -> np.ndarray:  # pragma: no cover - needs the cache
    import gatenull5 as g5

    s = g5.sub(d.p, 0)
    q = s.q
    out: np.ndarray = x - q @ (q.T @ x)
    return out


def acf_set(v: np.ndarray, mk: np.ndarray, dd: np.ndarray, step: int, m: int) -> list[float]:
    return [t9.pooled_acf(v, mk, dd, b * step)[0] for b in range(1, m)]


def hmaps() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Horizon-map parameters of the mapped gates (real residualised dose and outcome; and the
    PS surrogates' first 50 draws) -> cache hmap.json."""
    import gatenull5 as g5
    import panelpower1 as pp
    import tally7 as t7

    loaders: dict[str, Callable[[], Any]] = {
        "R111": lambda: t8.load_r111().design, "W115": lambda: t7.load_w115().design,
        "W41": lambda: t3.load("W41").design,
    }  # fmt: skip
    out: dict[str, Any] = {}
    for n, (h, m) in t9.HORIZON.items():
        d = loaders[n]()
        s = g5.sub(d.p, 0)
        mk, dd = d.p.mk[s.keep], d.p.d[s.keep]
        x = g5.row_values(d.p, d.grid[:, :, None], 0)[:, 0]
        w = residual(d, x[:, None])[:, 0]
        e = residual(d, d.p.y[s.keep][:, None])[:, 0]
        rw, re = acf_set(w, mk, dd, h, m), acf_set(e, mk, dd, h, m)
        hm = t9.hmap_from_acf(rw, re, m)
        steps = sorted(set(np.diff(np.unique(dd)).tolist()))[:3]
        bs = pp.outer_batches(d, "PS", 50)
        sur = []
        for dz in bs:
            ws = residual(d, pp.row0(d, dz))
            for j in range(ws.shape[1]):
                sur.append(t9.hmap_from_acf(acf_set(ws[:, j], mk, dd, h, m), re, m))
        out[n] = {"H": h, "m": m, "rho_w": rw, "rho_e": re, "S": hm.S, "Q": hm.Q, "VR": hm.VR,
                  "factor_r1": float(hm.r_a(0.01)) / 0.01, "rows": int(len(s.keep)),
                  "period_steps": steps,
                  "sur_S": float(np.mean([x.S for x in sur])),
                  "sur_Q": float(np.mean([x.Q for x in sur])), "n_sur": len(sur)}  # fmt: skip
    (t9.cache_dir() / "hmap.json").write_text(json.dumps(out, default=float))
    return out


def hm_objects(hj: Mapping[str, Any], variant: str = "main") -> dict[str, t9.HMap]:
    out = {}
    for n, v in hj.items():
        if variant == "main":
            out[n] = t9.HMap(v["m"], v["S"], v["Q"], v["VR"])
        elif variant == "VR1":
            out[n] = t9.HMap(v["m"], v["S"], v["Q"], 1.0)
        elif variant == "surrogate":
            out[n] = t9.HMap(v["m"], v["sur_S"], v["sur_Q"], v["VR"])
        else:
            raise ValueError(variant)
    return out


def carried(q: Mapping[str, np.ndarray], hm: Mapping[str, t9.HMap]) -> dict[str, np.ndarray]:
    out = dict(q)
    for n, h in hm.items():
        if n in out:
            out[n] = t9.carry(np.asarray(out[n]), h)
    return out


# ------------------------------------------------------------------ report


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    import tally5 as t5
    import tally8_report as r8

    t6.use(t6.NEW)
    js8 = json.loads((t3.RESULTS / "tally-8.json").read_text())
    cur8 = {k: v["new"] for k, v in js8["readings"].items()}
    ce_new = json.loads((t9.cache_dir() / "check-E.json").read_text())
    hj = json.loads((t9.cache_dir() / "hmap.json").read_text())
    b8 = bound_of(ce8())
    b_w125 = bound_of({k: v for k, v in ce_new.items() if v["kind"].startswith("same")})
    b_cross = bound_of({k: v for k, v in ce_new.items() if not v["kind"].startswith("same")})
    newp7 = r7.new_passes()
    newp8 = r8.new_passes8()
    newp = {**newp8, "W125": w125_passes()}
    js: dict[str, Any] = {"check_E": ce_new, "bound_tally8": b8, "bound_W125": b_w125,
                          "bound_cross": b_cross, "hmap": hj, "per_gate": {}, "readings": {},
                          "family_W125": list(t9.FAMILY_W125)}  # fmt: skip
    # ---- fine-grid fail curves (common r)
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
    hm = hm_objects(hj)
    qa = carried(qf, hm)
    new8, new9 = list(t9.NEW8), [*t9.NEW8, "W125"]
    one8 = [n for n in new8 if n in t9.ONE_YEAR]
    one9 = [n for n in new9 if n in t9.ONE_YEAR]
    steps = {
        "baseline": (new8, b8, qf),
        "+ W125": (new9, b8 + b_w125, qf),
        "+ W125, cross-calendar E": (new9, b8 + b_w125 + b_cross, qf),
        "horizon-matched": (new9, b8 + b_w125 + b_cross, qa),
        # post hoc decomposition (after the first report): the horizon map alone
        "HM, tally-8 set": (new8, b8, qa),
        "HM + W125, tally-8 E": (new9, b8 + b_w125, qa),
    }
    rows: list[dict[str, Any]] = []

    def put(fam: str, key8: str | None, name: str, vals: Mapping[str, float], ir: bool) -> None:
        rows.append({"fam": fam, "name": name, "tally8": cur8.get(key8, math.nan) if key8 else
                     math.nan, **vals, "ir": ir})  # fmt: skip

    k8 = {
        "main": "tally-3 equity, common r :: main (tally-2 J main x three new, independent)",
        "without W41": "tally-3 equity, common r :: post hoc: without W41 (tally-2 J main x "
        "W41n x W50)",
        "without W41, calibrated": "tally-3 equity, common r :: post hoc: without W41, calibrated",
        "without W41, E-S2": "tally-3 equity, common r :: post hoc: without W41, E-S2 bounds",
    }
    cc: dict[str, dict[str, np.ndarray]] = {}
    for st, (nw, bd, q) in steps.items():
        cc[st] = curves(common_bases(nw), q, nw, bd)
    for k in common_bases(new9):
        for lv in ("r95", "r90"):
            put(
                "equity common r",
                f"{k8[k]} / {lv}",
                f"{k} / {lv}",
                {st: r7.r_of(cc[st][k])[lv] for st in steps},
                False,
            )
    # without R111 (post hoc), ordinary and horizon-matched
    k111 = f"{k8['without W41']}, new gates without R111 (post hoc) / "
    for lv in ("r95", "r90"):
        vals = {}
        for st, (nw, bd, q) in steps.items():
            nn = [n for n in nw if n != "R111"]
            vals[st] = r7.r_of(curves({"x": common_bases(nn)["without W41"]}, q, nn, bd)["x"])[lv]
        put("equity common r", k111 + lv, f"without W41, new gates without R111 (post hoc) / "
            f"{lv}", vals, False)  # fmt: skip
    # J3 and tally-2's calibrated eight (one-year gates only: horizon-matched = ordinary)
    kj = {"J3 main": "tally-joint-1 J3 (tally-2's eight), common r :: main x R106b x one-year new",
          "J3 S1": "tally-joint-1 J3 (tally-2's eight), common r :: S1: W57 bounded with the five "
          "x R106b x one-year new",
          "tally-2 calibrated eight": "tally-2 (eight), common r :: main, calibrated x R106b x "
          "one-year new"}  # fmt: skip
    for k in j3_bases():
        for lv in ("r95", "r90"):
            vals = {}
            for st, (nw, bd, q) in steps.items():
                one = one8 if nw is new8 else one9
                vals[st] = r7.r_of(curves({"x": j3_bases()[k]}, q, one, bd)["x"])[lv]
            put("J3 / tally-2 eight", f"{kj[k]} / {lv}", f"{k} / {lv}", vals, False)
    # sensitivities of the horizon-matched headline
    sens = {}
    bd_all = b8 + b_w125 + b_cross
    for var in ("VR1", "surrogate"):
        qv = carried(qf, hm_objects(hj, var))
        cv = curves(common_bases(new9), qv, new9, bd_all)
        sens[var] = {k: r7.r_of(v)["r95"] for k, v in cv.items()}
    js["hm_sensitivity"] = sens
    # ---- IR (no horizon map: already per year)
    allp = {**newp7, **newp}
    mix, add_t5 = r7.ir_mixes(allp)
    add_eq = [n for n in t5.ADD_EQ if n in add_t5]

    def ir_q(mx: Mapping[str, np.ndarray], drop: str | None = None) -> dict[str, np.ndarray]:
        q = {n: 1 - v.mean(axis=1) for n, v in mx.items()}
        five = [n for n in t4.FIVE if n != drop]
        q["F5"] = t4.fail_joint([mx[n] for n in five]).mean(axis=1)
        if drop is not None and drop not in t4.FIVE:
            q[drop] = np.ones_like(q["F5"])
        return q

    qi = ir_q(mix)
    ki = "tally-4 / tally-5 equity, IR :: "
    ic: dict[str, dict[str, np.ndarray]] = {}
    for st, (nw, bd, _) in list(steps.items())[:3]:
        ic[st] = curves(ir_bases(add_eq, nw), qi, nw, bd)
    for k in ir_bases(add_eq, new9):
        for lv in ("IR95", "IR90"):
            vals = {st: r7.ir_of(ic[st][k])[lv] for st in ic}
            vals["horizon-matched"] = vals["+ W125, cross-calendar E"]
            vals["HM, tally-8 set"] = vals["baseline"]
            vals["HM + W125, tally-8 E"] = vals["+ W125"]
            put("equity IR", f"{ki}{k} / {lv}", f"{k} / {lv}", vals, True)
    # IR baseline against tally-8's own code (curves)
    i8 = r8.ir_curves(mix, add_eq, new8)
    js["ir_baseline_curve_gap"] = max(float(np.max(np.abs(ic["baseline"][k] - i8[k]))) for k in i8)
    for k in ("bond J2 six, IR95", "bond with W74, IR95", "bond J2 joint r95 (headline)",
              "bond J2 joint r90"):  # fmt: skip
        s = cur8[f"bond (no new gate) :: {k}"]
        put("bond (no new gate)", f"bond (no new gate) :: {k}", k, dict.fromkeys(steps, s),
            "IR" in k)  # fmt: skip
    gaps = [abs(r["tally8"] - r["baseline"]) for r in rows
            if math.isfinite(r["tally8"]) and math.isfinite(r["baseline"])]  # fmt: skip
    js["baseline_max_gap"] = max(gaps)
    js["baseline_ok"] = js["baseline_max_gap"] < 1e-12 and js["ir_baseline_curve_gap"] < 1e-12
    js["readings"] = rows
    # ---- per gate: W125 power; horizon map
    v = newp["W125"]
    rates = list(v["passes"].mean(axis=1))
    show = (0.0, 0.005, 0.01, 0.02, 0.04)
    pw = [float(np.interp(math.sqrt(r), np.sqrt(R2), rates)) for r in show]
    dl = np.nanmean(v["z"]["t"][0][None, :] - v["z"]["t"], axis=1)
    js["per_gate"]["W125"] = {
        "rates": rates,
        "power": pw,
        "r50": t3.r_level(rates, 0.5),
        "r95": t3.r_level(rates, 0.95),
        "IR_r1": float(np.interp(0.1, np.sqrt(R2), dl) / math.sqrt(v["years"])),
        "years": v["years"],
        "rows": v["rows"],
        "A0": v["A0"],
        "mean_t0": float(np.nanmean(v["z"]["t"][0])),
        "draws": int(v["passes"].shape[1]),
    }
    r50 = {}
    for n in hm:
        r50[n] = {"r50": t2.first_below(qf[n], 0.5), "rA50": t2.first_below(qa[n], 0.5)}
    js["r50_both"] = r50
    # ---- Monte Carlo error (the five gates entering since tally-7)
    rng = np.random.default_rng([t9.SEED, 99])
    nb = 2000
    mc: dict[str, list[float]] = {
        "HM common r without W41": [],
        "common r without W41": [],
        "J3 main": [],
        "IR with additions": [],
        "IR eleven": [],
    }
    bdf = b8 + b_w125 + b_cross
    for _ in range(nb):
        qq, m2 = dict(qf), dict(mix)
        for n, vv in newp.items():
            idx = rng.integers(0, vv["passes"].shape[1], vv["passes"].shape[1])
            qq[n] = 1 - t2.on_fine(vv["passes"][:, idx].mean(axis=1), R2)
            m2[n] = mix[n][:, idx]
        qqa = carried(qq, hm)
        cb = common_bases(new9)
        mc["HM common r without W41"].append(r7.r_of(curves({"x": cb["without W41"]}, qqa, new9,
                                                            bdf)["x"])["r95"])  # fmt: skip
        mc["common r without W41"].append(r7.r_of(curves({"x": cb["without W41"]}, qq, new9,
                                                         bdf)["x"])["r95"])  # fmt: skip
        mc["J3 main"].append(r7.r_of(curves({"x": j3_bases()["J3 main"]}, qq, one9, bdf)["x"])
                             ["r95"])  # fmt: skip
        qim = ir_q(m2)
        ib = ir_bases(add_eq, new9)
        icv = curves({k: ib[k] for k in ("equity main (eleven)", "equity with additions")}, qim,
                     new9, bdf)  # fmt: skip
        mc["IR with additions"].append(r7.ir_of(icv["equity with additions"])["IR95"])
        mc["IR eleven"].append(r7.ir_of(icv["equity main (eleven)"])["IR95"])
    js["mc"] = {k: [float(np.quantile(x, a)) for a in (0.05, 0.5, 0.95)] for k, x in mc.items()}
    # ---- leave one out
    loo: dict[str, dict[str, float]] = {}
    base_hm = r7.r_of(cc["horizon-matched"]["without W41"])["r95"]
    d1 = {}
    hm_gates = ["F5", "W115", "W38", "W39", "W57", "W41n", "W50", "R106b", *new9]
    for g in hm_gates:
        qd = dict(qa)
        qd[g] = np.ones_like(qa["F5"])
        d1[g] = r7.r_of(curves({"x": common_bases(new9)["without W41"]}, qd, new9, bdf)["x"])["r95"]
    loo["HM common r without W41"] = d1
    for tag in ("equity main (eleven)", "equity with additions"):
        dd = {}
        gl = [*t4.EQUITY, *(add_eq if "additions" in tag else []), "W115", "R106b", *new9]
        for g in gl:
            icv = curves({tag: ir_bases(add_eq, new9)[tag]}, ir_q(mix, g), new9, bdf)
            dd[g] = r7.ir_of(icv[tag])["IR95"]
        loo[tag] = dd
    base_ir = {t: r7.ir_of(ic["+ W125, cross-calendar E"][t])["IR95"]
               for t in ("equity main (eleven)", "equity with additions")}  # fmt: skip
    bases_loo = {"HM common r without W41": base_hm, **base_ir}
    js["loo"] = loo
    js["loo_base"] = bases_loo
    js["carried"] = {t: [g for g, x in d.items() if x > (1 + LOO) * bases_loo[t]]
                     for t, d in loo.items()}  # fmt: skip
    return render(js), js


LOO = 0.25


def pct(new: float, old: float) -> str:
    return r7.frel(new, old)


def render(js: Mapping[str, Any]) -> str:  # pragma: no cover - formatting only
    hj = js["hmap"]
    L2 = [f"# tally-9: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
          "Card `research/cards/tally-9.md`; checks `results/tally-9-check.md`. Post hoc, "
          "descriptive. W125 enters the equity family (one-year outcome, joins J3); 1,000 PS "
          f"draws, SEED {t9.SEED}, gate index {t9.GI}. Every other gate on its stored draws.", "",
          f"Bindings: tally-8 {js['bound_tally8']}; W125 same calendar "
          f"{js['bound_W125'] or 'none'}; cross-calendar {js['bound_cross'] or 'none'}.",
          ""]  # fmt: skip
    pg = js["per_gate"]["W125"]
    L2 += ["## W125: rule (d) power, %", "",
           "| rows | Y | mean t at r 0 | r 0 | r 0.5% | r 1% | r 2% | r 4% | r50 | single-gate r95 "
           "| IR at r 1% | A0 gaps |",
           "|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
           f"| {pg['rows']:,} | {pg['years']:.0f} | {pg['mean_t0']:+.2f} | "
           + " | ".join(f"{100 * x:.1f}" for x in pg["power"])
           + f" | {r7.fr(pg['r50'])} | {r7.fr(pg['r95'])} | {pg['IR_r1']:.3f} | "
           f"{pg['A0'][0]:.0e} / {pg['A0'][1]:.0e} |", ""]  # fmt: skip
    L2 += ["## Horizon map (card Part B): r_A = s S^2 / (s Q + m VR)", "",
           "| Gate | outcome window H (periods) | m | rho_w at b = 1, 2, 3 windows | S | Q | VR | "
           "r_A / r at r 1% | r50 (r) | r_A50 | surrogate S / Q (draws) | period steps |",
           "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---|"]  # fmt: skip
    for n, v in hj.items():
        rb = js["r50_both"][n]
        L2.append(f"| {n} | {v['H']} | {v['m']} | "
                  + ", ".join(f"{x:+.2f}" for x in v["rho_w"][:3])
                  + f" | {v['S']:.2f} | {v['Q']:.2f} | {v['VR']:.2f} | {v['factor_r1']:.2f} | "
                  f"{r7.fr(rb['r50'])} | {r7.fr(rb['rA50'])} | {v['sur_S']:.2f} / "
                  f"{v['sur_Q']:.2f} ({v['n_sur']}) | {v['period_steps']} |")  # fmt: skip
    L2 += [
        "",
        "Every other gate in the equity readings has a one-year return outcome (identity).",
        "",
    ]
    st = (
        "baseline",
        "+ W125",
        "+ W125, cross-calendar E",
        "horizon-matched",
        "HM, tally-8 set",
        "HM + W125, tally-8 E",
    )
    L2 += ["## Change table", "",
           f"Baseline (this lane's code, no W125, tally-8's bindings, identity map) against "
           f"tally-8: largest gap {js['baseline_max_gap']:.2g}; IR curves against tally-8's code "
           f"{js['ir_baseline_curve_gap']:.1e}: **{'passes' if js['baseline_ok'] else 'FAILS'}**."
           " Change = horizon-matched (common r) or + W125, cross-calendar E (IR, J3) against "
           "tally-8; **bold** = more than 10%.", "",
           "| Family | Reading | tally-8 | baseline | + W125 | + W125, cross-cal E | "
           "**horizon-matched** | change | HM, tally-8's set and E (post hoc) | HM + W125, "
           "tally-8's E (post hoc) |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    for r in js["readings"]:
        f = r7.fi if r["ir"] else r7.fr
        L2.append(f"| {r['fam']} | {r['name']} | {f(r['tally8'])} | "
                  + " | ".join(f(r[s]) for s in st[:3])
                  + f" | **{f(r[st[3]])}** | {pct(r[st[3]], r['tally8'])} | {f(r[st[4]])} | "
                  f"{f(r[st[5]])} |")  # fmt: skip
    L2 += [
        "",
        "IR readings need no horizon map (they are per year already): the last column "
        "repeats + W125, cross-calendar E. J3 / tally-2's eight hold only one-year gates.",
        "",
    ]
    L2 += ["Horizon-matched r95 sensitivities: "
           + "; ".join(f"{var}: " + ", ".join(f"{k} {r7.fr(x)}" for k, x in d.items())
                       for var, d in js["hm_sensitivity"].items()) + ".", ""]  # fmt: skip
    L2 += ["Monte Carlo error (2,000 resamples of R106, R111, R117, W121, W125; 5% / median / "
           "95%): " + "; ".join(f"{k} " + " / ".join(r7.fi(x) if k.startswith("IR") else
                                                      r7.fr(x) for x in v)
                                 for k, v in js["mc"].items()) + ".", ""]  # fmt: skip
    L2 += ["## Leave one out (25% line)", ""]
    for t, d in js["loo"].items():
        b = js["loo_base"][t]
        f = r7.fr if t.startswith("HM") else r7.fi
        L2.append(
            f"- {t} ({f(b)}): "
            + "; ".join(f"{g} {f(x)} ({100 * (x / b - 1):+.0f}%)" for g, x in d.items())
            + f". **Carried by: {', '.join(js['carried'][t]) or 'no single gate'}.**"
        )
    return "\n".join(L2) + "\n"
