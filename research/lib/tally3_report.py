"""Lane tally-3: tables and readings from the cached draws (research/cards/tally-3.md).

uv run python -I research/lib/tally3.py report    # -> results/tally-3.md / .json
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

R2 = t3.R2
FINE = t3.R_FINE


def fmt_r(r: float) -> str:
    return "> 4%" if math.isinf(r) else f"{100 * r:.2f}%"


def at_show(vals: Sequence[float]) -> list[float]:
    return [float(vals[R2.index(r)]) for r in t3.SHOW]


def tally2_curves() -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    """tally-2's F8 curves on the fine grid, rebuilt from its stored F5 / F5_ind (J, the
    headline variant) and the outside gates' cached draws (as tally-2's report does)."""
    js = json.loads((t3.RESULTS / "tally-2.json").read_text())["J"]
    f5, f5i = np.array(js["F5"]), np.array(js["F5_ind"])
    po = {n: t2.rule_d(t2.load_outside(n), t2.need(n)) for n in t2.OUTSIDE}
    p_out = {k: t2.on_fine(v.mean(axis=1), t2.R1) for k, v in po.items()}
    f5f, f5if = t2.on_fine(f5, t2.R2), t2.on_fine(f5i, t2.R2)
    p_t1 = [t2.on_fine(t2.TALLY1_D[n], t2.R1) for n in t2.JOINT]
    cal = t2.calibrate(f5f, f5if, p_t1)
    return {
        "main": t2.combine(f5f, p_out, "main"),
        "S2": t2.combine(f5f, p_out, "S2"),
        "main, calibrated": t2.combine(cal, p_out, "main"),
        "S2, calibrated": t2.combine(cal, p_out, "S2"),
        "W38": 1 - p_out["W38"], "W39": 1 - p_out["W39"], "W57": 1 - p_out["W57"],
    }  # fmt: skip


def r_of(f: np.ndarray) -> dict[str, float]:
    return {f"r{int(100 * (1 - lv))}": t2.first_below(f, lv) for lv in t3.LEVELS}


def equity_readings(pe: Mapping[str, np.ndarray], c8: Mapping[str, np.ndarray]) -> dict[str, Any]:
    """pe: new equity gates' rule (d) booleans (len R2, n_i), independent draws."""
    q = {n: 1 - t2.on_fine(v.mean(axis=1), R2) for n, v in pe.items()}
    prod = np.prod(list(q.values()), axis=0)
    out: dict[str, Any] = {"curves": {}}

    def bounded(base: np.ndarray) -> np.ndarray:
        # E-S1 / E-S2: W41n bounded with W38 / W39 (and W41: same cabinet events), W50 with
        # W57; base already contains W38, W39, W57 as factors (main) or bounds (S2)
        jst = np.minimum.reduce([c8["W38"], c8["W39"], q["W41n"], q["W41"]])
        jst_old = c8["W38"] * c8["W39"]
        ann = np.minimum(c8["W57"], q["W50"])
        res: np.ndarray = base / np.where(jst_old > 0, jst_old, 1) / np.where(
            c8["W57"] > 0, c8["W57"], 1) * jst * ann  # fmt: skip
        return res

    curves = {
        "main (tally-2 J main x three new, independent)": c8["main"] * prod,
        "main on tally-2's calibrated curve (post hoc)": c8["main, calibrated"] * prod,
        "E-S1 bounds on tally-2's main": bounded(c8["main"]),
        "tally-2's eight alone (J main)": c8["main"],
        "three new alone, independent": prod,
    }
    # E-S2: tally-2's S2 (W57 bounded with the five, W38 / W39 bounded) with the new bounds
    m3839 = np.minimum(c8["W38"], c8["W39"])
    den = np.where(m3839 > 0, m3839, 1)
    jst = np.minimum.reduce([c8["W38"], c8["W39"], q["W41n"], q["W41"]])
    # W50 bounded with W57, which S2 already bounds with the five: min of the three
    curves["E-S2 bounds on tally-2's S2"] = np.minimum(c8["S2"] / den, q["W50"]) * jst
    s2c = c8["S2, calibrated"] / den
    curves["E-S2 on tally-2's calibrated S2 (post hoc)"] = np.minimum(s2c, q["W50"]) * jst
    # post hoc (after the rates): W41's sparse binary dose makes a given r a very large
    # per-event effect, so W41 alone carries the main reading; the set without it
    q2 = q["W41n"] * q["W50"]
    curves["post hoc: without W41 (tally-2 J main x W41n x W50)"] = c8["main"] * q2
    curves["post hoc: without W41, calibrated"] = c8["main, calibrated"] * q2
    curves["post hoc: without W41, E-S2 bounds"] = np.minimum(c8["S2"] / den, q["W50"]) * (
        np.minimum.reduce([c8["W38"], c8["W39"], q["W41n"]]))  # fmt: skip
    for k, f in curves.items():
        out["curves"][k] = f
        out[k] = r_of(f)
    return out


def bond_readings(pb: Mapping[str, np.ndarray]) -> dict[str, Any]:
    fj = t3.all_fail(pb)
    fi = np.prod([1 - v.mean(axis=1) for v in pb.values()], axis=0)
    out: dict[str, Any] = {"F": fj, "F_ind": fi, "curves": {}}
    for k, f in (("joint (counted)", t2.on_fine(fj, R2)),
                 ("independent product of the same marginals", t2.on_fine(fi, R2))):  # fmt: skip
        out["curves"][k] = f
        out[k] = r_of(f)
    return out


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    ok = json.loads((t3.cache_dir() / "check-ok.json").read_text())
    eq = [n for n in t3.EQUITY if ok.get(n)]
    bd = [n for n in t3.BOND if ok.get(n)]
    js: dict[str, Any] = {"r2": list(R2), "equity": eq, "bond": bd}
    L = [f"# tally-3: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Post hoc, descriptive (card `cards/tally-3.md`). PS cell, rule (d), rates in % of "
         "draws; t on the fitter's side (negative = the gate's predicted side).", ""]  # fmt: skip
    cells = {n: t3.load_draws(f"{n}-PS") for n in eq}
    bj = {v: {n: t3.load_draws(f"{n}-{v}") for n in bd} for v in ("J2", "J")}
    pe = {n: t2.rule_d(c, t3.need(n)) for n, c in cells.items()}
    L += ["## Per panel (descriptive): rule (d) power", "",
          "| Gate | set | draws | " + " | ".join(f"r {100 * r:g}%" for r in t3.SHOW)
          + " | r50 | **r95 (single gate)** | mean t at r 1% |",
          "|---|---|---:|" + "---:|" * (len(t3.SHOW) + 3)]  # fmt: skip
    per: dict[str, Any] = {}

    def row(n: str, st: str, pas: np.ndarray, t: np.ndarray) -> None:
        rates = list(pas.mean(axis=1))
        r50, r95 = t3.r_level(rates, 0.5), t3.r_level(rates, 0.95)
        mt = float(np.nanmean(t[R2.index(0.01)]))
        per[n] = {"set": st, "draws": int(pas.shape[1]), "rates": rates, "r50": r50, "r95": r95,
                  "mean_t_1": mt}  # fmt: skip
        L.append(f"| {n} | {st} | {pas.shape[1]:,} | "
                 + " | ".join(f"{100 * v:.1f}" for v in at_show(rates))
                 + f" | {fmt_r(r50)} | **{fmt_r(r95)}** | {mt:+.2f} |")  # fmt: skip

    for n in eq:
        row(n, "equity", pe[n], cells[n]["t"])
    nb = {v: min((c["t"].shape[1] if c else 0) for c in bj[v].values()) for v in bj}
    pbv: dict[str, dict[str, np.ndarray]] = {}
    for v in ("J2", "J"):
        if not nb[v]:
            continue
        pbv[v] = {n: t2.rule_d({k: (x[:, : nb[v]] if x.ndim > 1 else x[: nb[v]])
                                for k, x in bj[v][n].items()}, t3.need(n)) for n in bd}  # fmt: skip
    for n in bd:
        row(n, "bond (J2 joint draws)", pbv["J2"][n], bj["J2"][n]["t"][:, : nb["J2"]])
    js["per_panel"] = per
    # equity combined
    c8 = tally2_curves()
    chk = r_of(c8["main"])["r95"], r_of(c8["main, calibrated"])["r95"]
    er = equity_readings(pe, c8)
    L += [
        "",
        "## Equity set: tally-2's eight plus W41, W41n, W50",
        "",
        f"tally-2's curves rebuilt from its stored F5 and the cached outside draws: main r95 "
        f"{fmt_r(chk[0])} (record 0.81%), calibrated {fmt_r(chk[1])} (record 0.89%).",
        "",
        "| Reading | F at r 0.5% | **1%** | 2% | r90 | **r95** |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    js["equity_readings"] = {}
    for k, f in er["curves"].items():
        v = [float(f[FINE.index(r)]) for r in (0.005, 0.01, 0.02)]
        js["equity_readings"][k] = {"F": v, **er[k]}
        L.append(f"| {k} | {v[0]:.3f} | **{v[1]:.4f}** | {v[2]:.5f} | {fmt_r(er[k]['r90'])} | "
                 f"**{fmt_r(er[k]['r95'])}** |")  # fmt: skip
    # bootstrap (equity): new gates' draws resampled, tally-2's curve fixed
    rng = np.random.default_rng([t3.SEED, 99])
    bs = []
    for _ in range(t3.N_BOOT):
        bp = {n: v[:, rng.integers(0, v.shape[1], v.shape[1])] for n, v in pe.items()}
        q = np.prod([1 - t2.on_fine(v.mean(axis=1), R2) for v in bp.values()], axis=0)
        bs.append(r_of(c8["main"] * q)["r95"])
    eb = [float(np.quantile(bs, x)) for x in (0.05, 0.5, 0.95)]
    js["equity_boot_r95"] = eb
    L += ["", f"S4 (equity main r95, 2,000 resamples of the new gates' draws, tally-2's curve "
          f"fixed): 5 / 50 / 95% {fmt_r(eb[0])} / {fmt_r(eb[1])} / {fmt_r(eb[2])}."]  # fmt: skip
    # bond combined
    L += ["", f"## Bond set: {', '.join(bd)} (one joint draw; W66 and W70 share their dose)", ""]
    js["bond_readings"] = {}  # the gate list stays in js["bond"] (tally-4 fix)
    for v, pb in pbv.items():
        br = bond_readings(pb)
        size0 = {n: float(x[0].mean()) for n, x in pb.items()}
        any0 = 1 - float(br["F"][0])
        L += [f"### {v}{' (main)' if v == 'J2' else ' (sensitivity, paired)'}: {nb[v]:,} joint "
              "draws", "", "| Reading | " + " | ".join(f"r {100 * r:g}%" for r in t3.SHOW)
              + " | r90 | **r95** |", "|---|" + "---:|" * (len(t3.SHOW) + 2)]  # fmt: skip
        for k in ("joint (counted)", "independent product of the same marginals"):
            f = br["curves"][k]
            L.append(f"| P(all fail), {k} | "
                     + " | ".join(f"{float(f[FINE.index(r)]):.3f}" for r in t3.SHOW)
                     + f" | {fmt_r(br[k]['r90'])} | **{fmt_r(br[k]['r95'])}** |")  # fmt: skip
        L += ["", "Size at r 0 (rule (d) %): " + ", ".join(f"{n} {100 * s:.1f}"
                                                         for n, s in size0.items())
              + f"; P(at least one passes | r 0) {100 * any0:.1f}%.", ""]  # fmt: skip
        tc: dict[str, list[float]] = {}
        for r in (0.0, 0.01):
            tt = np.vstack([bj[v][n]["t"][R2.index(r), : nb[v]] for n in bd])
            cm = np.corrcoef(tt)
            tc[f"{r}"] = [float(cm[i, j]) for i in range(len(bd)) for j in range(i + 1, len(bd))]
        pairs = [f"{bd[i]}-{bd[j]}" for i in range(len(bd)) for j in range(i + 1, len(bd))]
        L += ["Correlation of the gates' t across joint draws, r 0 / r 1%: " + "; ".join(
            f"{p} {a:+.2f} / {b:+.2f}" for p, a, b in zip(pairs, tc["0.0"], tc["0.01"],
                                                         strict=True)) + ".", ""]  # fmt: skip
        ent: dict[str, Any] = {"n": nb[v], "F": list(map(float, br["F"])),
                               "F_ind": list(map(float, br["F_ind"])), "size0": size0,
                               "any_pass_r0": any0, "t_corr": dict(zip(pairs, zip(tc["0.0"],
                               tc["0.01"], strict=True), strict=True))}  # fmt: skip
        for k in ("joint (counted)", "independent product of the same marginals"):
            ent[k] = br[k]
        if v == "J2":
            rngb = np.random.default_rng([t3.SEED, 98])
            n = nb[v]
            b95, b90 = [], []
            for _ in range(t3.N_BOOT):
                idx = rngb.integers(0, n, n)
                f = t2.on_fine(t3.all_fail({k: x[:, idx] for k, x in pb.items()}), R2)
                rr = r_of(f)
                b95.append(rr["r95"])
                b90.append(rr["r90"])
            ent["boot_r95"] = [float(np.quantile(b95, x)) for x in (0.05, 0.5, 0.95)]
            ent["boot_r90"] = [float(np.quantile(b90, x)) for x in (0.05, 0.5, 0.95)]
            L += ["S4 (2,000 resamples of whole joint draws): r95 5 / 50 / 95% "
                  + " / ".join(fmt_r(x) for x in ent["boot_r95"]) + "; r90 "
                  + " / ".join(fmt_r(x) for x in ent["boot_r90"]) + ".", ""]  # fmt: skip
        js["bond_readings"][v] = ent
    return "\n".join(L) + "\n", js
