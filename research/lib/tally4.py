"""Lane tally-4: the failed-panel tally on one yardstick for sparse event doses and slow continuous
doses, the annual information ratio (IR) of each gate's implied position (research/cards/tally-4.md;
card pushed before this script's first run). Post hoc, descriptive.

IR_g(r) = delta_g(r) / sqrt(Y_g): delta_g(r) the mean planted shift of the gate's DK t on its
predicted side (paired within a draw), Y_g the years of DK periods in its k = 0 sample. Every
gate's r grid is mapped to IR, pass rates are read at the r that gives a common IR (linear in
sqrt(r)), and the tallies (tally-3's equity set with W41 back in; the bond set, secondary) are
re-read on IR. Only cached draws (tally-1, panel-power-1, tally-2, tally-3); no re-simulation.

Nothing re-scored, no verdict or count change. Cached files are untrusted downloads: run with
`python -I`.

    uv run python -I research/lib/tally4.py report    # -> results/tally-4.md / .json

Pure functions are tested offline in tests/test_tally4.py.
"""

from __future__ import annotations

import json
import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tally2 as t2  # noqa: E402
import tally3 as t3  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3624
IR = tuple(round(0.001 * i, 3) for i in range(3001))  # 0 .. 3 by 0.001
LEVELS = (0.10, 0.05)
N_BOOT = 2000
LOO_RULE = 0.25  # a gate whose removal raises the main IR95 by more than this carries it
KAPPA_GAP = 0.15
FIVE = t2.JOINT  # tally-2's joint five (J)
OUT3 = t2.OUTSIDE  # W38, W39, W57
NEW = t3.EQUITY  # W41, W41n, W50
EQUITY = (*FIVE, *OUT3, *NEW)
BOND = t3.BOND
PER_YEAR = {"W41": 12, **{n: 12 for n in BOND}, **{n: 4 for n in FIVE},
            "W38": 1, "W39": 1, "W41n": 1, "W50": 1, "W57": 1}  # fmt: skip
SHOW_R = (0.0025, 0.005, 0.01, 0.02, 0.04)
SHOW_IR = (0.1, 0.2, 0.3, 0.5)


# ------------------------------------------------------------------ pure pieces


def delta(t: np.ndarray) -> np.ndarray:
    """Mean over draws of t(0) - t(r) per grid r; t (R, N) on the fitter's (negative) side."""
    out: np.ndarray = np.nanmean(t[0][None, :] - t, axis=1)
    return out


def kappa(dl: Sequence[float], grid: Sequence[float]) -> tuple[float, float]:
    """Least-squares slope of delta on sqrt(r / (1 - r)) through the origin over r > 0, and the
    largest relative gap of delta from that line."""
    g = np.asarray(grid, dtype=float)
    d = np.asarray(dl, dtype=float)
    m = g > 0
    x = np.sqrt(g[m] / (1 - g[m]))
    k = float(x @ d[m] / (x @ x))
    gap = float(np.max(np.abs(d[m] - k * x) / (k * x)))
    return k, gap


@dataclass
class Map:
    """Per IR value: lower bracketing grid index, weight on the upper one, the r it maps to and
    whether the gate's grid top was passed (rate held at the top)."""

    lo: np.ndarray
    w: np.ndarray
    r: np.ndarray
    capped: np.ndarray


def ir_map(dl: Sequence[float], grid: Sequence[float], years: float,
           ir: Sequence[float] = IR) -> Map:  # fmt: skip
    """Invert delta (running max, delta(0) = 0) at delta* = IR sqrt(years), linear in sqrt(r)."""
    dm = np.maximum.accumulate(np.maximum(np.asarray(dl, dtype=float), 0.0))
    dm[0] = 0.0
    sg = np.sqrt(np.asarray(grid, dtype=float))
    target = np.asarray(ir, dtype=float) * math.sqrt(years)
    nr = len(dm)
    capped = target >= dm[-1]
    lo = np.clip(np.searchsorted(dm, target, side="right") - 1, 0, nr - 2)
    den = dm[lo + 1] - dm[lo]
    w = np.where(den > 0, (target - dm[lo]) / np.where(den > 0, den, 1.0), 1.0)
    w = np.where(capped, 1.0, np.clip(w, 0.0, 1.0))
    lo = np.where(capped, nr - 2, lo)
    r = (sg[lo] + w * (sg[lo + 1] - sg[lo])) ** 2
    return Map(lo, w, r, capped)


def mixed(passes: np.ndarray, mp: Map) -> np.ndarray:
    """(len IR, N) pass weight per draw: (1 - w) pass(lo) + w pass(lo + 1)."""
    p = passes.astype(float)
    out: np.ndarray = (1 - mp.w)[:, None] * p[mp.lo] + mp.w[:, None] * p[mp.lo + 1]
    return out


def fail_joint(mix: Sequence[np.ndarray]) -> np.ndarray:
    """Per (IR, draw) product of (1 - mixed pass) over gates sharing the same draws."""
    out = np.ones_like(mix[0])
    for m in mix:
        out *= 1 - m
    return out


def first_below(f: np.ndarray, level: float, ir: Sequence[float] = IR) -> float:
    idx = np.flatnonzero(f < level)
    return float(ir[idx[0]]) if len(idx) else math.inf


def first_at(p: np.ndarray, level: float, ir: Sequence[float] = IR) -> float:
    idx = np.flatnonzero(p >= level)
    return float(ir[idx[0]]) if len(idx) else math.inf


def interp_sqrt(r: np.ndarray, grid: Sequence[float], vals: Sequence[float]) -> np.ndarray:
    out: np.ndarray = np.interp(np.sqrt(r), np.sqrt(np.asarray(grid)), np.asarray(vals, float))
    return out


def calibrate(f5: np.ndarray, f5i: np.ndarray, base: np.ndarray) -> np.ndarray:
    """tally-2's post hoc calibration on any grid: base x f5 / f5i (f5 where f5i is 0), <= 1."""
    ratio = np.divide(f5, f5i, out=np.ones_like(f5), where=f5i > 0)
    out: np.ndarray = np.where(f5i > 0, np.minimum(base * ratio, 1.0), f5)
    return out


# ------------------------------------------------------------------ the gates (need the cache)


@dataclass
class G:
    name: str
    grid: tuple[float, ...]
    z: dict[str, np.ndarray]
    passes: np.ndarray  # (R, N)
    rows: int
    periods: int
    span: float
    years: float
    sd_y: float


def years_of(name: str) -> tuple[int, int, float, float, float]:  # pragma: no cover
    """(rows, distinct DK periods, span in years, Y, outcome residual SD) of the k = 0 sample."""
    import gatenull5 as g5
    import panelpower1 as pp

    if name in t3.EQUITY + t3.BOND:
        d = t3.load(name).design
    else:
        import tally1 as t1

        d = t1.load(name)
    s = g5.sub(d.p, 0)
    per = d.p.d[s.keep]
    n_p = len(np.unique(per))
    ppy = PER_YEAR[name]
    return len(s.keep), n_p, (per.max() - per.min() + 1) / ppy, n_p / ppy, pp.sd_y(d)


def load_gate(name: str) -> G:  # pragma: no cover - needs the cache
    if name in NEW:
        z, grid, nd = t3.load_draws(f"{name}-PS"), t3.R2, t3.need(name)
    elif name in BOND:
        z, grid, nd = t3.load_draws(f"{name}-J2"), t3.R2, t3.need(name)
    elif name in FIVE:
        z, grid, nd = t2.load_joint(name, "J"), t2.R2, t2.need(name)
    else:
        z, grid, nd = t2.load_outside(name), t2.R1, t2.need(name)
    rows, n_p, span, yrs, sdy = years_of(name)
    return G(name, tuple(grid), z, t2.rule_d(z, nd), rows, n_p, span, yrs, sdy)


# ------------------------------------------------------------------ report


def fr(r: float) -> str:
    return "> 4%" if math.isinf(r) else f"{100 * r:.2f}%"


def fi(x: float) -> str:
    return "not reached" if math.isinf(x) else f"{x:.3f}"


def r_levels(f: np.ndarray, ir: Sequence[float] = IR) -> dict[str, float]:
    return {f"IR{int(100 * (1 - lv))}": first_below(f, lv, ir) for lv in LEVELS}


def check_r(gs: Mapping[str, G]) -> tuple[list[str], dict[str, Any], bool]:  # pragma: no cover
    """Check R: the loaded draws, read on the r yardstick, reproduce the stored readings."""
    js3 = json.loads((RESULTS / "tally-3.json").read_text())
    js2 = json.loads((RESULTS / "tally-2.json").read_text())["J"]
    n5 = min(gs[n].passes.shape[1] for n in FIVE)
    f5 = t3.all_fail({n: gs[n].passes[:, :n5] for n in FIVE})
    f5_stored = np.array(js2["F5"])
    po = {n: t2.on_fine(gs[n].passes.mean(axis=1), t2.R1) for n in OUT3}
    c8 = t2.combine(t2.on_fine(f5, t2.R2), po, "main")
    q = {n: 1 - t2.on_fine(gs[n].passes.mean(axis=1), t3.R2) for n in NEW}
    allq = q["W41"] * q["W41n"] * q["W50"]
    nb = min(gs[n].passes.shape[1] for n in BOND)
    fb = t2.on_fine(t3.all_fail({n: gs[n].passes[:, :nb] for n in BOND}), t3.R2)
    er = js3["equity_readings"]
    got = {
        "tally-2 J main": (t2.first_below(c8, 0.05), 0.0081),
        "tally-3 equity main": (t2.first_below(c8 * allq, 0.05),
                                er["main (tally-2 J main x three new, independent)"]["r95"]),
        "tally-3 without W41": (t2.first_below(c8 * q["W41n"] * q["W50"], 0.05),
                                er["post hoc: without W41 (tally-2 J main x W41n x W50)"]["r95"]),
        "tally-3 bond J2": (t2.first_below(fb, 0.05),
                            js3["bond_readings"]["J2"]["joint (counted)"]["r95"]),
    }  # fmt: skip
    ok = bool(np.max(np.abs(f5 - f5_stored)) < 1e-12)
    L = ["## Check R: the cached draws on the r yardstick reproduce the stored readings", "",
         f"tally-2's F5 (J) recounted from the draws equals its stored F5: "
         f"**{'yes' if ok else 'NO'}** (largest gap {np.max(np.abs(f5 - f5_stored)):.1e}).", "",
         "| Reading | r95 recomputed | stored | within 0.01 pp |",
         "|---|---:|---:|---|"]  # fmt: skip
    out = {}
    for k, (a, b) in got.items():
        o = abs(a - b) <= 0.0001 + 1e-12
        ok &= o
        out[k] = [a, b]
        L.append(f"| {k} | {fr(a)} | {fr(b)} | {'yes' if o else 'NO'} |")
    L += ["", f"Check R passes: **{'yes' if ok else 'NO'}**.", ""]
    return L, out, ok


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    gs = {n: load_gate(n) for n in EQUITY + BOND}
    L = [f"# tally-4: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Post hoc, descriptive (card `cards/tally-4.md`). Yardstick: annual information ratio "
         "IR = delta_t / sqrt(years) of each gate's implied position; rule (d) pass rates from "
         "the cached draws, read at the r that gives a common IR.", ""]  # fmt: skip
    cl, cjs, ok = check_r(gs)
    L += cl
    js: dict[str, Any] = {"ir_grid": [IR[0], IR[-1], 0.001], "check_R": cjs, "check_R_ok": ok}
    if not ok:
        L.append("Check R failed: no IR tally is read (card).")
        return "\n".join(L) + "\n", js
    n5 = min(gs[n].passes.shape[1] for n in FIVE)
    nb = min(gs[n].passes.shape[1] for n in BOND)
    ncut = {n: (n5 if n in FIVE else nb if n in BOND else gs[n].passes.shape[1]) for n in gs}
    maps: dict[str, Map] = {}
    mix: dict[str, np.ndarray] = {}
    per: dict[str, Any] = {}
    L += ["## The map: each gate's r on the IR yardstick", "",
          "delta = mean planted shift of the DK t (paired, t(0) - t(r)); Y = distinct DK periods "
          "/ periods per year; kappa = slope of delta on sqrt(r / (1 - r)); IR = delta / sqrt(Y). "
          "Above 'grid top passed from IR' a gate's pass rate is held at its r 4% value, so a "
          "single-gate IR50 / IR95 'not reached' means not reached within the simulated grid.",
          "", "| Gate | set | draws | rows | Y (span) | mean t at r 0 | delta at r 1% | kappa "
          "(max gap) | " + " | ".join(f"IR at r {100 * r:g}%" for r in SHOW_R) + " | "
          + " | ".join(f"r at IR {x:g}" for x in SHOW_IR) + " | grid top passed from IR | "
          "single-gate IR50 | IR95 |", "|---|---|---:|---:|---|---:|---:|---|"
          + "---:|" * (len(SHOW_R) + len(SHOW_IR) + 3)]  # fmt: skip
    for n, g in gs.items():
        t = g.z["t"][:, : ncut[n]]
        dl = delta(t)
        k, gap = kappa(dl, g.grid)
        mp = ir_map(dl, g.grid, g.years)
        maps[n] = mp
        mix[n] = mixed(g.passes[:, : ncut[n]], mp)
        pm = mix[n].mean(axis=1)
        ir_at = [float(np.interp(math.sqrt(r), np.sqrt(g.grid), dl) / math.sqrt(g.years))
                 for r in SHOW_R]  # fmt: skip
        r_at = [float(mp.r[IR.index(x)]) if not mp.capped[IR.index(x)] else math.inf
                for x in SHOW_IR]  # fmt: skip
        cap0 = first_at(mp.capped.astype(float), 0.5)
        st = "bond" if n in BOND else "equity"
        mono = bool(np.all(np.diff(dl) > 0))
        per[n] = {"set": st, "draws": int(ncut[n]), "rows": g.rows, "periods": g.periods,
                  "years": g.years, "span": g.span, "sd_y": g.sd_y, "grid": list(g.grid),
                  "delta": list(map(float, dl)), "mean_t0": float(np.nanmean(t[0])),
                  "kappa": k, "kappa_gap": gap, "delta_increasing": mono,
                  "ir_at_r": dict(zip(map(str, SHOW_R), ir_at, strict=True)),
                  "r_at_ir": dict(zip(map(str, SHOW_IR), r_at, strict=True)),
                  "capped_from_ir": cap0, "ir50": first_at(pm, 0.5),
                  "ir95": first_at(pm, 0.95)}  # fmt: skip
        d1 = float(np.interp(0.1, np.sqrt(g.grid), dl))
        L.append(f"| {n} | {st} | {ncut[n]:,} | {g.rows:,} | {g.years:.1f} ({g.span:.1f}) | "
                 f"{per[n]['mean_t0']:+.2f} | {d1:.2f} | {k:.1f} ({100 * gap:.0f}%"
                 f"{'' if mono else ', not increasing'}) | "
                 + " | ".join(f"{x:.3f}" for x in ir_at) + " | "
                 + " | ".join(fr(x) for x in r_at) + f" | {fi(cap0)} | "
                 f"{fi(per[n]['ir50'])} | {fi(per[n]['ir95'])} |")  # fmt: skip
    js["per_gate"] = per
    big = [n for n in gs if per[n]["kappa_gap"] > KAPPA_GAP or not per[n]["delta_increasing"]]
    L += ["", "Gates with delta off the sqrt line by more than 15% or not increasing (grid used, "
          f"not kappa): {', '.join(big) or 'none'}.", ""]  # fmt: skip

    # ---- equity
    marg = {n: 1 - mix[n].mean(axis=1) for n in gs}  # fail rate on IR
    f5d = fail_joint([mix[n] for n in FIVE])  # (IR, draws)
    f5 = f5d.mean(axis=1)
    f5i = np.prod([marg[n] for n in FIVE], axis=0)
    base_t1 = np.prod([1 - interp_sqrt(maps[n].r, t2.R1, t2.TALLY1_D[n]) for n in FIVE], axis=0)
    f5c = calibrate(f5, f5i, base_t1)
    q = marg

    def eq_main(five: np.ndarray, drop: Sequence[str] = ()) -> np.ndarray:
        out = five.copy()
        for n in (*OUT3, *NEW):
            if n not in drop:
                out = out * q[n]
        return out

    jst = np.minimum.reduce([q["W38"], q["W39"], q["W41n"], q["W41"]])
    jst_no41 = np.minimum.reduce([q["W38"], q["W39"], q["W41n"]])
    curves = {
        "main: eleven gates, W41 in (J five x six independent)": eq_main(f5),
        "main on tally-2's calibrated five (post hoc)": eq_main(f5c),
        "E-S1 bounds": f5 * jst * np.minimum(q["W57"], q["W50"]),
        "E-S2 bounds": np.minimum.reduce([f5, q["W57"], q["W50"]]) * jst,
        "without W41 (J five x five independent)": eq_main(f5, ("W41",)),
        "without W41, E-S2 bounds": np.minimum.reduce([f5, q["W57"], q["W50"]]) * jst_no41,
        "W41 alone": q["W41"],
        "tally-2's eight alone": eq_main(f5, NEW),
    }  # fmt: skip
    L += [
        "## Equity set on the IR yardstick: tally-2's eight plus W41, W41n, W50",
        "",
        "| Reading | F at IR 0.1 | 0.2 | 0.3 | IR90 | **IR95** |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    js["equity"] = {}
    for k, f in curves.items():
        lv = r_levels(f)
        v = [float(f[IR.index(x)]) for x in (0.1, 0.2, 0.3)]
        js["equity"][k] = {"F": v, **lv}
        L.append(f"| {k} | {v[0]:.3f} | {v[1]:.3f} | {v[2]:.4f} | {fi(lv['IR90'])} | "
                 f"**{fi(lv['IR95'])}** |")  # fmt: skip
    main95 = js["equity"]["main: eleven gates, W41 in (J five x six independent)"]["IR95"]
    # leave one out
    loo = {}
    for n in EQUITY:
        if n in FIVE:
            five = fail_joint([mix[m] for m in FIVE if m != n]).mean(axis=1)
            f = eq_main(five)
        else:
            f = eq_main(f5, (n,))
        loo[n] = r_levels(f)["IR95"]
    carry = [n for n, v in loo.items() if v > (1 + LOO_RULE) * main95]
    js["equity_loo_ir95"] = loo
    js["equity_carried_by"] = carry
    L += ["", f"Leave one out (main IR95 {fi(main95)}; rule: removal raising it by more than "
          f"{100 * LOO_RULE:.0f}% names the gate as carrying the reading): "
          + "; ".join(f"{n} {fi(v)} ({100 * (v / main95 - 1):+.0f}%)" for n, v in loo.items())
          + f". **Carried by: {', '.join(carry) or 'no single gate'}.**", ""]  # fmt: skip
    # bootstrap
    rng = np.random.default_rng([SEED, 1])
    ind = [n for n in (*OUT3, *NEW)]
    b95 = []
    for _ in range(N_BOOT):
        i5 = rng.integers(0, n5, n5)
        f = f5d[:, i5].mean(axis=1)
        for n in ind:
            nn = mix[n].shape[1]
            f = f * (1 - mix[n][:, rng.integers(0, nn, nn)].mean(axis=1))
        b95.append(r_levels(f)["IR95"])
    eb = [float(np.quantile(b95, x)) for x in (0.05, 0.5, 0.95)]
    js["equity_boot_ir95"] = eb
    L += [f"S4 (main IR95, 2,000 resamples: the five as whole joint draws, the six each own "
          f"draws): 5 / 50 / 95% {fi(eb[0])} / {fi(eb[1])} / {fi(eb[2])}.", ""]  # fmt: skip
    # translation of the main IR95
    i95 = IR.index(round(main95, 3)) if math.isfinite(main95) else None
    if i95 is not None:
        tr = {n: float(maps[n].r[i95]) for n in EQUITY}
        js["equity_ir95_as_r"] = tr
        g41 = gs["W41"]
        bt = np.abs(g41.z["betas"][:, : ncut["W41"]])
        med = np.median(bt, axis=1)
        sx = np.sqrt(np.array(g41.grid) / (1 - np.array(g41.grid)))
        k1 = float(np.median(med[1:] / sx[1:]))  # points per sqrt(r / (1 - r))
        r41 = tr["W41"]
        eff = k1 * math.sqrt(r41 / (1 - r41))
        js["W41_per_event"] = {"r": r41, "points": eff, "in_resid_sd": eff / g41.sd_y,
                               "resid_sd": g41.sd_y,
                               "check_at_r_0.25": k1 * math.sqrt(0.0025 / 0.9975)}  # fmt: skip
        L += [f"Main IR95 {fi(main95)} read back as each gate's r: "
              + ", ".join(f"{n} {fr(v)}" for n, v in tr.items()) + ".",
              "", f"W41 at that IR: r {fr(r41)}, a planted effect of about {eff:.2f} points of "
              f"six-month relative return per event month ({eff / g41.sd_y:.2f} outcome "
              f"residual SD, SD {g41.sd_y:.1f} points; check: {k1 * math.sqrt(0.0025 / 0.9975):.2f}"
              " points at r 0.25%, tally-3 3.5).", ""]  # fmt: skip

    # ---- bond (secondary)
    fbd = fail_joint([mix[n] for n in BOND])
    fb = fbd.mean(axis=1)
    fbi = np.prod([marg[n] for n in BOND], axis=0)
    L += [
        "## Bond set on the IR yardstick (secondary; J2 joint draws)",
        "",
        "| Reading | F at IR 0.1 | 0.2 | 0.3 | IR90 | **IR95** |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    js["bond"] = {}
    for k, f in (("J2 joint (counted)", fb), ("independent product of the same marginals", fbi)):
        lv = r_levels(f)
        v = [float(f[IR.index(x)]) for x in (0.1, 0.2, 0.3)]
        js["bond"][k] = {"F": v, **lv}
        L.append(f"| {k} | {v[0]:.3f} | {v[1]:.3f} | {v[2]:.4f} | {fi(lv['IR90'])} | "
                 f"**{fi(lv['IR95'])}** |")  # fmt: skip
    b0 = js["bond"]["J2 joint (counted)"]["IR95"]
    bl = {n: r_levels(fail_joint([mix[m] for m in BOND if m != n]).mean(axis=1))["IR95"]
          for n in BOND}  # fmt: skip
    js["bond_loo_ir95"] = bl
    L += ["", f"Leave one out (J2 IR95 {fi(b0)}): "
          + "; ".join(f"{n} {fi(v)} ({100 * (v / b0 - 1):+.0f}%)" for n, v in bl.items()) + ".",
          ""]  # fmt: skip
    rngb = np.random.default_rng([SEED, 2])
    bb = [r_levels(fbd[:, rngb.integers(0, nb, nb)].mean(axis=1))["IR95"] for _ in range(N_BOOT)]
    js["bond_boot_ir95"] = [float(np.quantile(bb, x)) for x in (0.05, 0.5, 0.95)]
    L += ["S4 (bond J2 IR95, 2,000 resamples of whole joint draws): 5 / 50 / 95% "
          + " / ".join(fi(x) for x in js["bond_boot_ir95"]) + ".", ""]  # fmt: skip
    return "\n".join(L) + "\n", js


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "report":
        md, js = report()
        (RESULTS / "tally-4.md").write_text(md)
        (RESULTS / "tally-4.json").write_text(json.dumps(js, indent=1))
        print(md)
    else:
        raise SystemExit(f"unknown command {argv[0]}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
