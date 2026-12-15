"""Report of lane tally-7 (research/cards/tally-7.md): the equity family's tallies re-read with
W115 and R106b added, the passes sensitivity, and the bond family printed unchanged.

    uv run python -I research/lib/tally7.py report    # -> results/tally-7.md / .json

Every reading is computed twice by this lane's code on the stored draws: without the new gates
(baseline: must equal tally-6's current value, results/tally-6.json 'new') and with them.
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
from snaps import p8_guard  # P8-origin draws: reproduction only (p8-slip-2)

R2 = t2.R2
FINE = t2.R_FINE
SHOW = (0.0, 0.005, 0.01, 0.02, 0.04)
TOL_BASE = 1e-9


def r_of(f: np.ndarray) -> dict[str, float]:
    return {"r90": t2.first_below(f, 0.10), "r95": t2.first_below(f, 0.05)}


def ir_of(f: np.ndarray) -> dict[str, float]:
    return {"IR90": t4.first_below(f, 0.10), "IR95": t4.first_below(f, 0.05)}


def safe_ratio(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    out: np.ndarray = np.divide(a, b, out=np.zeros_like(a), where=b > 0)
    return out


def block_dist(block: Sequence[np.ndarray], kmax: int) -> np.ndarray:
    """(kmax + 1, G) P(count = k) of gates sharing draws (per-draw Poisson-binomial, mean)."""
    return t7.count_dist(block, [], kmax) if block else np.eye(kmax + 1, 1)


def convolve(dist: np.ndarray, indep: Sequence[np.ndarray]) -> np.ndarray:
    out = dist.copy()
    for p in indep:
        new = out * (1 - p)[None]
        new[1:] += out[:-1] * p[None]
        out = new
    return out


def fr(x: float) -> str:
    return "> 4%" if math.isinf(x) else ("-" if math.isnan(x) else f"{100 * x:.2f}%")


def fi(x: float) -> str:
    return "not reached" if math.isinf(x) else ("-" if math.isnan(x) else f"{x:.3f}")


def frel(new: float, old: float) -> str:
    r = t6.rel(new, old)
    if math.isnan(r):
        return "-"
    s = f"{100 * r:+.1f}%"
    return f"**{s}**" if abs(r) > t7.BIG else s


# ------------------------------------------------------------------ IR tallies (pure)


def tallies7(mix: Mapping[str, np.ndarray], add_t5: Sequence[str], new: Sequence[str],
             bound115: bool, loo_too: bool = True) -> dict[str, Any]:  # fmt: skip
    """tally-5's equity IR readings (T4 map) with the new gates appended. W115 enters by
    min(F_five, q_W115) if bound115 (check E), else as an independent factor; R106b is
    independent in the main readings and joins the JST bounded group in E-S2 (card)."""
    import tally5 as t5

    q = {n: 1 - m.mean(axis=1) for n, m in mix.items()}
    f5 = t4.fail_joint([mix[n] for n in t4.FIVE]).mean(axis=1)
    ind11 = (*t4.OUT3, *t4.NEW)
    add_eq = [n for n in t5.ADD_EQ if n in add_t5]
    jst_add = [n for n in ("W64", "R53") if n in add_eq]
    rest_add = [n for n in add_eq if n not in jst_add]
    has115, has106 = "W115" in new, "R106b" in new

    def five(f: np.ndarray) -> np.ndarray:
        if not has115:
            return f
        out: np.ndarray = np.minimum(f, q["W115"]) if bound115 else f * q["W115"]
        return out

    def eq(base: np.ndarray, gates: Sequence[str]) -> np.ndarray:
        out = base.copy()
        for n in gates:
            out = out * q[n]
        return out

    extra = ["R106b"] if has106 else []
    jst_min = np.minimum.reduce([q[n] for n in (*t5.JST, *jst_add, *extra)])
    s2_block = [f5, q["W57"], q["W50"], *([q["W115"]] if has115 else [])]
    cur = {
        "equity main (eleven)": eq(five(f5), (*ind11, *extra)),
        "equity without W41 (ten)": eq(five(f5), [n for n in (*ind11, *extra) if n != "W41"]),
        "equity with additions": eq(five(f5), (*ind11, *add_eq, *extra)),
        "equity with additions, E-S2": eq(np.minimum.reduce(s2_block) * jst_min, rest_add),
        "equity with additions, without W41": eq(five(f5), [n for n in (*ind11, *add_eq, *extra)
                                                             if n != "W41"]),
    }  # fmt: skip
    out: dict[str, Any] = {k: ir_of(f) for k, f in cur.items()}
    out["curves"] = cur
    if not loo_too:
        return out
    loo: dict[str, dict[str, float]] = {}
    for tag, gates in (("equity main (eleven)", ()), ("equity with additions", add_eq)):
        d = {}
        for n in (*t4.EQUITY, *gates, *new):
            if n in t4.FIVE:
                fl = t4.fail_joint([mix[m] for m in t4.FIVE if m != n]).mean(axis=1)
                d[n] = ir_of(eq(five(fl), (*ind11, *gates, *extra)))["IR95"]
            elif n == "W115":
                d[n] = ir_of(eq(f5, (*ind11, *gates, *extra)))["IR95"]
            else:
                d[n] = ir_of(eq(five(f5), [m for m in (*ind11, *gates, *extra) if m != n]))["IR95"]
        loo[tag] = d
    out["loo"] = loo
    out["carried"] = {k: [n for n, v in d.items() if v > (1 + t7.LOO_RULE) * out[k]["IR95"]]
                      for k, d in loo.items()}  # fmt: skip
    return out


# ------------------------------------------------------------------ loading (need the cache)


def new_passes() -> dict[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    out = {}
    for n in t7.NEW:
        z = t7.load_draws(n)
        a = np.load(p8_guard(t7.cache_dir() / f"A-{n}.npz"))
        out[n] = {"z": z, "passes": t2.rule_d(z, 2), "years": float(a["distinct"]) / t7.PER_YEAR[n],
                  "rows": int(a["rows"]), "A0": (float(a["gap0"]), float(a["gap1"]))}  # fmt: skip
    return out


def ir_mixes(
    newp: Mapping[str, Any],
) -> tuple[dict[str, np.ndarray], list[str]]:  # pragma: no cover
    """Per-gate mixed pass weights on tally-4's map (T4) for tally-5's gates (tally-6 side) and
    the new gates."""
    import tally5 as t5

    t6.use(t6.NEW)
    t4js = json.loads((t3.RESULTS / "tally-4.json").read_text())
    okb = json.loads((t5.cache_dir() / "check-ok.json").read_text())
    added = [n for n in t5.ADDED if okb.get(n)]
    gs = {n: t5.load_tg(n, t4js) for n in (*t5.EQ11, *t5.BOND6, *added)}
    n5 = min(gs[n].t.shape[1] for n in t4.FIVE)
    nb = min(gs[n].t.shape[1] for n in t5.BOND6)
    mix: dict[str, np.ndarray] = {}
    for n, g in gs.items():
        nc = n5 if n in t4.FIVE else nb if n in t5.BOND6 else g.t.shape[1]
        t = g.t[:, :nc]
        dl = t5.delta_scaled(t, g.rho["T4"][:nc])
        mix[n] = t4.mixed(g.passes[:, :nc], t4.ir_map(dl, g.grid, g.years))
    for n, v in newp.items():
        t = v["z"]["t"]
        dl = t5.delta_scaled(t, np.ones(t.shape[1]))
        mix[n] = t4.mixed(v["passes"], t4.ir_map(dl, R2, v["years"]))
    return mix, added


def current() -> dict[str, dict[str, float]]:  # pragma: no cover - needs the cache
    js = json.loads((t3.RESULTS / "tally-6.json").read_text())
    return {rec: {r["path"]: r["new"] for r in rows} for rec, rows in js["compare"].items()}


def j3_curves(extra_q: np.ndarray | None) -> dict[str, np.ndarray]:  # pragma: no cover
    """tally-joint-1's J3 curves on the corrected side (as tally-6 re-read them), times extra_q
    (R106b's fail curve) for the readings it joins."""
    import tallyjoint1 as tj

    lj, lo = tj.load_joint, tj.load_own
    tj.load_joint = lambda n, v: (t6.load_npz(t6.NEW, f"{n}-{v}") if n == "W41n"  # type: ignore[assignment]
                                  else lj(n, v))  # fmt: skip
    tj.load_own = lambda n: ((t6.load_npz(t6.NEW, f"{n}-PS"), t2.R2)  # type: ignore[assignment]
                             if n in ("W41n", "W50") else lo(n))  # fmt: skip
    try:
        cj = {n: tj.load_joint(n, "J3") for n in tj.ALL}
        nmin = {k: min(cj[n]["t"].shape[1] for n in (tj.QUART if k == "Q" else tj.JST))
                for k in "QJ"}  # fmt: skip
        cj = {n: {k: (v[:, : nmin[tj.cluster_of(n)]] if v.ndim > 1 else v) for k, v in c.items()}
              for n, c in cj.items()}  # fmt: skip
        p = {n: t2.rule_d(c, tj.need(n)) for n, c in cj.items()}
        po = {n: t2.rule_d(tj.load_own(n)[0], tj.need(n)) for n in ("W38", "W39", "W57", "W50")}
        cv = tj.curves({n: p[n] for n in tj.QUART}, {n: p[n] for n in tj.JST}, po)
    finally:
        tj.load_joint, tj.load_own = lj, lo  # type: ignore[assignment]
    if extra_q is None:
        return cv
    return {k: v * extra_q for k, v in cv.items()}


def common_r(
    newp: Mapping[str, Any], with_new: bool, bound115: bool
) -> dict[str, np.ndarray]:  # pragma: no cover
    """tally-3's equity common-r readings (corrected side), with W115 / R106b if with_new."""
    import tally3_report as r3

    t6.use(t6.NEW)
    c8 = r3.tally2_curves()
    pe = {n: t2.rule_d(t3.load_draws(f"{n}-PS"), t3.need(n)) for n in t3.EQUITY}
    base = r3.equity_readings(pe, c8)["curves"]
    keys = ("main (tally-2 J main x three new, independent)",
            "post hoc: without W41 (tally-2 J main x W41n x W50)",
            "post hoc: without W41, calibrated", "post hoc: without W41, E-S2 bounds")  # fmt: skip
    out = {k: base[k] for k in keys}
    if not with_new:
        return out
    js = json.loads((t3.RESULTS / "tally-2.json").read_text())["J"]
    f5 = t2.on_fine(np.array(js["F5"]), R2)
    f5i = t2.on_fine(np.array(js["F5_ind"]), R2)
    cal = t2.calibrate(f5, f5i, [t2.on_fine(t2.TALLY1_D[n], t2.R1) for n in t2.JOINT])
    q = {n: 1 - t2.on_fine(v["passes"].mean(axis=1), R2) for n, v in newp.items()}
    qe = {n: 1 - t2.on_fine(v.mean(axis=1), R2) for n, v in pe.items()}
    po = {n: 1 - t2.on_fine(t2.rule_d(t2.load_outside(n), t2.need(n)).mean(axis=1), t2.R1)
          for n in t2.OUTSIDE}  # fmt: skip

    def swap(f: np.ndarray) -> np.ndarray:  # the five's factor f -> with W115
        if bound115:
            return safe_ratio(np.minimum(f, q["W115"]), f)
        return q["W115"]

    q106 = q["R106b"]
    out[keys[0]] = base[keys[0]] * swap(f5) * q106
    out[keys[1]] = base[keys[1]] * swap(f5) * q106
    out[keys[2]] = base[keys[2]] * swap(cal) * q106
    blk = [f5, po["W57"], qe["W50"]] + ([q["W115"]] if bound115 else [])
    jst = np.minimum.reduce([po["W38"], po["W39"], qe["W41n"], q106])
    e2 = np.minimum.reduce(blk) * jst
    out[keys[3]] = e2 if bound115 else e2 * q["W115"]
    return out


def passes_sensitivity(
    newp: Mapping[str, Any], mix: Mapping[str, np.ndarray], add_t5: Sequence[str]
) -> dict[str, Any]:  # pragma: no cover
    """P(at most k passes), k = 0, 1, 2, every gate outside the joint five independent (W115
    too): common r without W41 + the two; IR with additions + the two."""
    import tally5 as t5

    out: dict[str, Any] = {}
    # common r: the five's J draws per draw (grid R2) -> fine; others marginal on fine
    pj = [t2.rule_d(t2.load_joint(n, "J"), t2.need(n)) for n in t2.JOINT]
    m = min(p.shape[1] for p in pj)
    bd = block_dist([p[:, :m].astype(float) for p in pj], 2)
    bdf = np.vstack([t2.on_fine(row, R2) for row in bd])
    t6.use(t6.NEW)
    ind = [t2.on_fine(t2.rule_d(t2.load_outside(n), t2.need(n)).mean(axis=1), t2.R1)
           for n in t2.OUTSIDE]  # fmt: skip
    ind += [t2.on_fine(t2.rule_d(t3.load_draws(f"{n}-PS"), t3.need(n)).mean(axis=1), R2)
            for n in ("W41n", "W50")]  # fmt: skip
    ind += [t2.on_fine(v["passes"].mean(axis=1), R2) for v in newp.values()]
    dist = convolve(bdf, ind)
    out["common r, without W41 + W115 + R106b (all outside the five independent)"] = {
        f"at most {k}": r_of(dist[: k + 1].sum(axis=0)) for k in range(3)}  # fmt: skip
    # IR with additions + the two
    add_eq = [n for n in t5.ADD_EQ if n in add_t5]
    bdi = block_dist([mix[n] for n in t4.FIVE], 2)
    indi = [mix[n].mean(axis=1) for n in (*t4.OUT3, *t4.NEW, *add_eq, *t7.NEW)]
    di = convolve(bdi, indi)
    out["IR, with additions + W115 + R106b (all outside the five independent)"] = {
        f"at most {k}": ir_of(di[: k + 1].sum(axis=0)) for k in range(3)}  # fmt: skip
    indi2 = [mix[n].mean(axis=1) for n in (*t4.OUT3, *t4.NEW, *t7.NEW)]
    di2 = convolve(bdi, indi2)
    out["IR, eleven + W115 + R106b (all outside the five independent)"] = {
        f"at most {k}": ir_of(di2[: k + 1].sum(axis=0)) for k in range(3)}  # fmt: skip
    return out


# ------------------------------------------------------------------ report


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    import tally5 as t5

    ck = json.loads((t7.cache_dir() / "check-ok.json").read_text())
    ce = ck["info"]["check_E"]
    bound115 = any(v["how"] == "bound" for k, v in ce.items() if k.startswith("W115-"))
    bound106 = any(v["how"] == "bound" for k, v in ce.items() if k.startswith("R106b-"))
    if bound106:
        raise SystemExit("R106b bound by check E: not implemented here (card: JST group min)")
    newp = new_passes()
    cur = current()
    js: dict[str, Any] = {"bound115": bound115, "check_E": ce, "per_gate": {}, "readings": {},
                          "family": {g: list(v) for g, v in t7.FAMILY.items()}}  # fmt: skip
    L = [f"# tally-7: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-7.md`; checks `results/tally-7-check.md`. Post hoc, "
         "descriptive. New gates W115 (rule (d)) and R106b (rule (d'), no shift condition: upper "
         "bound), 1,000 PS draws each, SEED 3627; every other gate on its stored draws (tally-6's "
         "corrected side). W115 combined with the joint five by "
         + ("min(F_five, q_W115) (check E: |rho| >= 0.20 with W53 / W54 / W56)" if bound115
            else "an independent factor") + "; R106b independent (check E).", ""]  # fmt: skip
    # per gate
    L += ["## The two new gates: rule (d) / (d') power, %", "",
          "| Gate | rule | rows | Y | mean t at r 0 | "
          + " | ".join(f"r {100 * r:g}%" for r in SHOW)
          + " | r50 | single-gate r95 | IR at r 1% | A0 gaps |",
          "|---|---|---:|---:|---:|" + "---:|" * len(SHOW) + "---:|---:|---:|---|"]  # fmt: skip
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
        L.append(
            f"| {n} | {t7.RULE[n]} | {v['rows']:,} | {v['years']:.1f} | {mt0:+.2f} | "
            + " | ".join(f"{100 * x:.1f}" for x in pw)
            + f" | {fr(r50)} | {fr(r95)} | {ir1:.3f} | {v['A0'][0]:.0e} / {v['A0'][1]:.0e} |"
        )
    L += ["", "mean t at r 0 on the fitter's side (negative = the predicted side).", ""]
    # common r
    rows: list[tuple[str, str, float, float, float, bool]] = []
    cb = common_r(newp, False, bound115)
    cn = common_r(newp, True, bound115)
    c3 = cur["tally-3"]
    for k in cb:
        for lv in ("r95", "r90"):
            base, new = r_of(cb[k])[lv], r_of(cn[k])[lv]
            stored = c3.get(f"equity_readings/{k}/{lv}", math.nan)
            rows.append(("tally-3 equity, common r", f"{k} / {lv}", stored, base, new, False))
    j3b = j3_curves(None)
    q106 = 1 - t2.on_fine(newp["R106b"]["passes"].mean(axis=1), R2)
    cj = cur["tally-joint-1"]
    for k in ("main", "S1: W57 bounded with the five"):
        for lv in ("r95", "r90"):
            base, new = r_of(j3b[k])[lv], r_of(j3b[k] * q106)[lv]
            stored = cj.get(f"J3/readings/{k}/{lv}", math.nan)
            if math.isnan(stored):
                stored = json.loads((t3.RESULTS / "tally-joint-1.json").read_text())["J3"][
                    "readings"][k][lv]  # fmt: skip
            rows.append(("tally-joint-1 J3 (tally-2's eight), common r", f"{k} x R106b / {lv}",
                         stored, base, new, False))  # fmt: skip
    # tally-2's calibrated eight (the upper end of SUMMARY's 0.84-0.91% range) x R106b
    import tally3_report as r3

    c8 = r3.tally2_curves()
    c2 = json.loads((t3.RESULTS / "tally-2.json").read_text())
    for lv in ("r95", "r90"):
        base, new = r_of(c8["main, calibrated"])[lv], r_of(c8["main, calibrated"] * q106)[lv]
        rows.append(("tally-2 (eight), common r", f"main, calibrated (post hoc) x R106b / {lv}",
                     math.nan, base, new, False))  # fmt: skip
    js["tally2_keys"] = list(c2.keys())
    # Monte Carlo error of the new readings: the new gates' draws resampled (others fixed)
    rng = np.random.default_rng([t7.SEED, 99])
    nb = 2000
    bs: dict[str, list[float]] = {"common r without W41": [], "J3 main x R106b": []}
    base_w41 = cb["post hoc: without W41 (tally-2 J main x W41n x W50)"]
    for _ in range(nb):
        qq = {}
        for n, v in newp.items():
            pz = v["passes"]
            qq[n] = 1 - t2.on_fine(
                pz[:, rng.integers(0, pz.shape[1], pz.shape[1])].mean(axis=1), R2
            )
        js5 = json.loads((t3.RESULTS / "tally-2.json").read_text())["J"]
        f5 = t2.on_fine(np.array(js5["F5"]), R2)
        sw = safe_ratio(np.minimum(f5, qq["W115"]), f5) if bound115 else qq["W115"]
        bs["common r without W41"].append(r_of(base_w41 * sw * qq["R106b"])["r95"])
        bs["J3 main x R106b"].append(r_of(j3b["main"] * qq["R106b"])["r95"])
    js["mc"] = {k: [float(np.quantile(v, x)) for x in (0.05, 0.5, 0.95)] for k, v in bs.items()}
    # IR
    mix, add_t5 = ir_mixes(newp)
    tb = t5.tallies(mix, add_t5)
    t7b = tallies7(mix, add_t5, (), bound115)
    t7n = tallies7(mix, add_t5, t7.NEW, bound115)
    c5, c4 = cur["tally-5"], cur["tally-4"]
    ref = {"equity main (eleven)": c4.get(
        "equity/main: eleven gates, W41 in (J five x six independent)/IR95", math.nan),
        "equity without W41 (ten)": c4.get("equity/without W41 (J five x five independent)/IR95",
                                           math.nan)}  # fmt: skip
    for k in (
        "equity main (eleven)",
        "equity without W41 (ten)",
        "equity with additions",
        "equity with additions, E-S2",
        "equity with additions, without W41",
    ):
        for lv in ("IR95", "IR90"):
            stored = c5.get(f"maps/T4/{k}/{lv}", math.nan)
            if lv == "IR95" and k in ref:
                stored = ref[k]
            if lv == "IR90" and k == "equity main (eleven)":
                stored = c4.get(
                    "equity/main: eleven gates, W41 in (J five x six independent)/IR90", math.nan
                )
            base = t7b[k][lv]
            rows.append(("tally-4 / tally-5 equity, IR", f"{k} / {lv}", stored, base,
                         t7n[k][lv], True))  # fmt: skip
            t5v = tb.get(k, {}).get(lv, math.nan)
            if math.isfinite(t5v) and abs(t5v - base) > TOL_BASE:
                raise SystemExit(f"baseline: tally7 tallies differ from tally-5's on {k} {lv}")
    # bond (unchanged)
    for k, p in (("bond J2 six, IR95", "maps/T4/bond J2 six/IR95"),
                 ("bond with W74, IR95", "maps/T4/bond with W74/IR95")):  # fmt: skip
        stored = c5.get(p, math.nan)
        v = tb[k.split(",")[0]]["IR95"]
        rows.append(("bond (no new gate)", k, stored, v, v, True))
    for k, p in (("bond J2 joint r95 (headline)", "bond_readings/J2/joint (counted)/r95"),
                 ("bond J2 joint r90", "bond_readings/J2/joint (counted)/r90")):  # fmt: skip
        stored = c3.get(p, math.nan)
        rows.append(("bond (no new gate)", k, stored, stored, stored, False))
    base_gap = max((abs(s - b) for _, _, s, b, _, _ in rows
                    if math.isfinite(s) and math.isfinite(b)), default=math.nan)  # fmt: skip
    # stored values are rounded in tally-6.json only where the record rounds; compare at grid
    base_ok = all((not math.isfinite(s)) or (not math.isfinite(b)) or abs(s - b) < 1e-6
                  for _, _, s, b, _, _ in rows)  # fmt: skip
    js["baseline_max_gap"] = base_gap
    js["baseline_ok"] = base_ok
    L += ["## Readings: current (tally-6) / this lane without the new gates (baseline) / with "
          "them", "",
          f"Baseline check (this lane's code without the new gates against the current value): "
          f"largest gap {base_gap:.2g}: **{'passes' if base_ok else 'FAILS'}**. Change = new / "
          "baseline - 1; **bold** = more than 10%.", "",
          "| Family / record | Reading | current | baseline | **with W115, R106b** | change |",
          "|---|---|---:|---:|---:|---:|"]  # fmt: skip
    for fam, k, s, b, nv, ir in rows:
        f = fi if ir else fr
        L.append(f"| {fam} | {k} | {f(s)} | {f(b)} | **{f(nv)}** | {frel(nv, b)} |")
        js["readings"][f"{fam} :: {k}"] = {"current": s, "baseline": b, "new": nv,
                                           "rel": t6.rel(nv, b)}  # fmt: skip
    rng2 = np.random.default_rng([t7.SEED, 98])
    bi: list[float] = []
    for _ in range(nb):
        m2 = dict(mix)
        for n in t7.NEW:
            m2[n] = mix[n][:, rng2.integers(0, mix[n].shape[1], mix[n].shape[1])]
        bi.append(tallies7(m2, add_t5, t7.NEW, bound115, False)["equity with additions"]["IR95"])
    js["mc"]["IR with additions + the two"] = [float(np.quantile(bi, x)) for x in (0.05, 0.5, 0.95)]
    L += [
        "",
        "Monte Carlo error of the new readings (2,000 resamples of the two new gates' "
        "draws, every other gate fixed; 5% / median / 95%): "
        + "; ".join(
            f"{k} " + " / ".join(fi(x) if k.startswith("IR") else fr(x) for x in v)
            for k, v in js["mc"].items()
        )
        + ".",
    ]
    # leave one out
    L += ["", "## Leave one out (25% line), IR95 with the new gates", ""]
    for k, d in t7n["loo"].items():
        b = t7n[k]["IR95"]
        L.append(
            f"- {k} + W115 + R106b (IR95 {fi(b)}): "
            + "; ".join(f"{n} {fi(v)} ({100 * (v / b - 1):+.0f}%)" for n, v in d.items())
            + f". **Carried by: {', '.join(t7n['carried'][k]) or 'no single gate'}.**"
        )
    js["loo"] = t7n["loo"]
    js["carried"] = t7n["carried"]
    # passes sensitivity
    ps = passes_sensitivity(newp, mix, add_t5)
    js["passes"] = ps
    L += ["", "## Sensitivity: W114 and W117 counted as passes (tally-1's S2 form)", "",
          "P(at most k passes) under a common effect; 'at most 0' is the all-fail reading with "
          "every gate outside the joint five independent (W115 too), for a like-for-like "
          "comparison. Two passes observed (W114, W117); the two are not independent (doses "
          "+0.65, same outcome panel), so 'at most 1' is shown beside 'at most 2'.", "",
          "| Reading | at most 0 | at most 1 | **at most 2** |",
          "|---|---:|---:|---:|"]  # fmt: skip
    for k, d in ps.items():
        ir = k.startswith("IR")
        lv = "IR95" if ir else "r95"
        f = fi if ir else fr
        L.append(f"| {k} (95%) | {f(d['at most 0'][lv])} | {f(d['at most 1'][lv])} | "
                 f"**{f(d['at most 2'][lv])}** |")  # fmt: skip
    # family table
    L += ["", "## Family assignment (card)", "", "| Gate | family | reason | state |",
          "|---|---|---|---|"]  # fmt: skip
    for g, (fam, why, pend) in t7.FAMILY.items():
        st = "pending (not merged): no headline" if pend else (
            "enters" if t7.enters(g) else ("pass: sensitivity only" if fam == "equity-pass"
                                           else "outside every family"))  # fmt: skip
        L.append(f"| {g} | {fam} | {why} | {st} |")
    return "\n".join(L) + "\n", js
