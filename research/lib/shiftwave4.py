"""Lane shift-wave-4 (card research/cards/shift-wave-4.md, pushed before any number): on the real
3-month overlapping designs of W72 (333 rows) and W75 (249 rows), does "t >= 2 and shifted rank"
(the gate rule for doses below the 0.8 acf line) pass null doses too often on the gate's favoured
sign, and does "both" (plus the nested IAAFT rank) fix it?

Planted-null size study, a small planted-signal power contrast, and an optional section with
skewed and spiky doses on shift-wave-3's D200 (12-month outcome). The outcome, controls and rows
are real; only the dose is replaced by a series with no link to the outcome: arm N = raw minus
its past 60-month mean, arm L = raw. shift-wave-3's helpers (`research/lib/shiftwave3.py`, PR
#361, unmerged) are re-implemented here in the same form, not imported.

    SW4_OUT=<scratch dir> uv run python -I research/lib/shiftwave4.py check
    SW4_OUT=<scratch dir> uv run python -I research/lib/shiftwave4.py run W72     # W72, W75, D200
    SW4_OUT=<scratch dir> uv run python -I research/lib/shiftwave4.py power
    SW4_OUT=<scratch dir> uv run python -I research/lib/shiftwave4.py report      # -> results/

Each (design, generator) is saved to the scratch dir when done and skipped when its file exists
(checkpoint). The pure functions (top) read no file, price or network; randomness comes only
from the seeds passed in.
"""

from __future__ import annotations

import json
import os
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import shiftwave1 as s1  # noqa: E402

RESULTS = HERE.parent / "results"
SEED = 8014
DRAWS = 4000
BATCH = 200
N_UNCOND = 1000  # draws with the nested IAAFT rank whatever their t (IAAFT rank alone)
P_DRAWS = 1000
P_UNCOND = 300
R2 = 0.01
BAR = 5.0  # the lead's size bar (%)
NOMINAL = 100 * 2 / 41  # shift-wave-3's line (%)
LINE_ACF = 0.8
DESIGNS = ("W72", "W75", "D200")  # seed index 0, 1, 2
MAIN = ("W72", "W75")
FAVOURED = {"W72": -1, "W75": 1, "D200": 1}  # predicted sign of b
GENERATORS = ("WN", "AR50", "AR70", "AR80", "AR90", "LN0", "LN80", "J0", "J70")
PHI = {"WN": 0.0, "AR50": 0.5, "AR70": 0.7, "AR80": 0.8, "AR90": 0.9}
MAIN_GENS = ("WN", "AR50", "AR70", "AR80", "AR90")
BELOW = ("WN", "AR50", "AR70", "AR80")
SKEW_GENS = ("LN0", "LN80", "J0", "J70")
P_GENS = ("WN", "AR50", "AR80")
JUMP_P, JUMP_SCALE, JUMP_BASE = 0.05, 5.0, 0.2
SHIFTS = s1.SHIFTS
KMAX = s1.KMAX
WINDOW = s1.WINDOW


# ---------------------------------------------------------------- pure functions


def acf1_cols(d: np.ndarray) -> np.ndarray:
    """Lag-1 autocorrelation of each column of d (Pearson of x[1:] on x[:-1])."""
    a, b = d[1:], d[:-1]
    a = a - a.mean(axis=0)
    b = b - b.mean(axis=0)
    out: np.ndarray = (a * b).sum(axis=0) / np.sqrt((a * a).sum(axis=0) * (b * b).sum(axis=0))
    return out


def ar_filter(e: np.ndarray, phi: float) -> np.ndarray:
    """x(0) = e(0) / sqrt(1 - phi^2), x(i) = phi x(i-1) + e(i) along axis 0 (phi < 1)."""
    out = np.empty_like(e)
    out[0] = e[0] / np.sqrt(1 - phi * phi)
    for i in range(1, len(e)):
        out[i] = phi * out[i - 1] + e[i]
    return out


def raw_paths(rng: np.random.Generator, gen: str, n: int, m: int) -> np.ndarray:
    """m raw series (n x m) of one generator: Gaussian AR(1) (`shiftwave1.ar_paths`), log-normal
    of an iid or unit-variance AR(1) Gaussian, or spikes (iid or fed into an AR(1) 0.7)."""
    if gen in PHI:
        return s1.ar_paths(rng, n, PHI[gen], m)
    if gen == "LN0":
        return np.exp(rng.standard_normal((n, m)))
    if gen == "LN80":
        return np.exp(s1.ar_paths(rng, n, 0.8, m) * np.sqrt(1 - 0.64))
    if gen in ("J0", "J70"):
        hit = rng.random((n, m)) < JUMP_P
        u = rng.standard_normal((n, m))
        v = rng.standard_normal((n, m))
        e = hit * JUMP_SCALE * u + JUMP_BASE * v
        return e if gen == "J0" else ar_filter(e, 0.7)
    raise ValueError(gen)


def arms(raw: np.ndarray) -> dict[str, np.ndarray]:
    """N = own-norm (60 months), L = the same raw series over the same months."""
    return {"N": s1.own_norm(raw, WINDOW), "L": raw[WINDOW:]}


def needs_nest(t0: np.ndarray, top: np.ndarray, bot: np.ndarray) -> np.ndarray:
    """Draws that pass "t >= 2 and shifted" on either side (the nested rank decides "both")."""
    out: np.ndarray = ((t0 >= 2) & (top <= 2)) | ((t0 <= -2) & (bot <= 2))
    return out


def planted(des: s1.Design, x0: np.ndarray, r2: float, sign: int = 1) -> np.ndarray:
    """The outcome plus sign beta x0, beta > 0 such that x0's partial R^2 after the controls is
    r2 when the real outcome's residual is the noise (shift-wave-3's rule)."""
    yr = s1.residualise(des.y, des.c)
    xr = s1.residualise(x0, des.c)
    beta = np.sqrt(r2 / (1 - r2)) * yr.std() / xr.std()
    out: np.ndarray = des.y + sign * beta * x0
    return out


def simulate(
    des: s1.Design,
    gen: str,
    seed: Sequence[int],
    draws: int = DRAWS,
    batch: int = BATCH,
    n_uncond: int = N_UNCOND,
) -> dict[str, dict[str, np.ndarray]]:
    """Per-draw statistics by arm: t0, top / bot ranks among the 40 shifted, acf (dose lag-1
    acf over the months the gate holds), itop / ibot (nested IAAFT ranks; -1 where not
    computed)."""
    span = des.n + KMAX
    rng = np.random.default_rng(list(seed))
    acc: dict[str, dict[str, list[np.ndarray]]] = {}
    done = 0
    while done < draws:
        m = min(batch, draws - done)
        raw = raw_paths(rng, gen, span + WINDOW, m)
        for arm, dose in arms(raw).items():
            t = s1.fit_family(des, dose, (0, *SHIFTS))
            t0, ts = t[:, 0], t[:, 1:]
            top, bot = s1.rank_top(t0, ts), s1.rank_top(-t0, -ts)
            want = needs_nest(t0, top, bot) | (done + np.arange(m) < n_uncond)
            nest = np.full((m, 2), -1, dtype=int)
            for j in np.flatnonzero(want):
                nest[j] = s1.nested_iaaft_rank(des, dose[:, j], span, (*seed, 1, done + int(j)))
            a = acc.setdefault(arm, {})
            for k, v in (
                ("t0", t0),
                ("top", top),
                ("bot", bot),
                ("acf", acf1_cols(dose)),
                ("itop", nest[:, 0]),
                ("ibot", nest[:, 1]),
            ):
                a.setdefault(k, []).append(v)
        done += m
    return {arm: {k: np.concatenate(v) for k, v in p.items()} for arm, p in acc.items()}


def simulate_power(
    des: s1.Design,
    phi: float,
    seed: Sequence[int],
    sign: int,
    draws: int = P_DRAWS,
    n_uncond: int = P_UNCOND,
    r2: float = R2,
) -> dict[str, np.ndarray]:
    """Level-arm AR(1) doses with a planted slope of the given sign (partial R^2 r2) on the true
    calendar: per draw t0, top, bot, itop, ibot (-1 where not computed). The nested rank is
    computed for the first n_uncond draws and for every draw passing TS on the planted side."""
    span = des.n + KMAX
    rng = np.random.default_rng([*seed, 2])
    raw = s1.ar_paths(rng, span + WINDOW, phi, draws)
    dose = arms(raw)["L"]
    out: dict[str, list[Any]] = {k: [] for k in ("t0", "top", "bot", "itop", "ibot")}
    for j in range(draws):
        dj = replace(des, y=planted(des, dose[-des.n :, j], r2, sign))
        t = s1.fit_family(dj, dose[:, j : j + 1], (0, *SHIFTS))[0]
        t0, ts = t[0], t[1:]
        top = int(1 + (ts > t0).sum())
        bot = int(1 + (ts < t0).sum())
        it, ib = -1, -1
        ts_side = (t0 >= 2 and top <= 2) if sign > 0 else (t0 <= -2 and bot <= 2)
        if j < n_uncond or ts_side:
            it, ib = s1.nested_iaaft_rank(dj, dose[:, j], span, (*seed, 3, j))
        for k, v in (("t0", t0), ("top", top), ("bot", bot), ("itop", it), ("ibot", ib)):
            out[k].append(v)
    return {k: np.array(v) for k, v in out.items()}


def rate(mask: np.ndarray) -> list[float]:
    """[rate %, MC SE %]."""
    p, se = s1.rate_se(float(np.sum(mask)), len(mask))
    return [round(100 * p, 2), round(100 * se, 2)]


def status(r: Sequence[float], line: float = BAR) -> str:
    """over / at / under for [rate %, SE %] against the line (%)."""
    if r[0] - 2 * r[1] > line:
        return "over"
    return "at" if r[0] > line else "under"


def side_view(cell: Mapping[str, np.ndarray], sign: int) -> dict[str, np.ndarray]:
    """t, rank, nested rank as seen from one sign (sign -1: the mirror)."""
    if sign > 0:
        return {"t": cell["t0"], "r": cell["top"], "i": cell["itop"]}
    return {"t": -cell["t0"], "r": cell["bot"], "i": cell["ibot"]}


def summarise(cell: Mapping[str, np.ndarray], favoured: int) -> dict[str, Any]:
    """One cell-arm's rates (JSON-ready): plain keys on the favoured sign, `_oth` on the other."""
    n = len(cell["t0"])
    first = np.arange(n) < min(N_UNCOND, n)
    out: dict[str, Any] = {
        "draws": n,
        "acf_mean": round(float(cell["acf"].mean()), 3),
        "acf_share_ge_line": round(float((cell["acf"] >= LINE_ACF).mean()), 3),
        "sd_t0": round(float(cell["t0"].std(ddof=1)), 3),
        "T_abs": rate(np.abs(cell["t0"]) >= 2),
    }
    for suffix, sign in (("", favoured), ("_oth", -favoured)):
        v = side_view(cell, sign)
        t, r, i = v["t"], v["r"], v["i"]
        ts = (t >= 2) & (r <= 2)
        if np.any(ts & (i < 0)):
            raise ValueError("a TS draw lacks its nested rank")
        out["T" + suffix] = rate(t >= 2)
        out["S" + suffix] = rate(r <= 2)
        out["TS" + suffix] = rate(ts)
        out["TSB" + suffix] = rate(ts & (i >= 1) & (i <= 2))
        out["I" + suffix] = rate((i[first] >= 1) & (i[first] <= 2))
    out["TS_status"] = status(out["TS"])
    out["TS_status_488"] = status(out["TS"], NOMINAL)
    out["TSB_status"] = status(out["TSB"])
    out["TS_oth_status"] = status(out["TS_oth"])
    return out


def summarise_power(cell: Mapping[str, np.ndarray], sign: int) -> dict[str, Any]:
    v = side_view(cell, sign)
    ts = (v["t"] >= 2) & (v["r"] <= 2)
    tsb = ts & (v["i"] >= 1) & (v["i"] <= 2)
    d, se = s1.paired_diff(ts, tsb)
    return {
        "draws": len(v["t"]),
        "T": rate(v["t"] >= 2),
        "TS": rate(ts),
        "TSB": rate(tsb),
        "cost": [round(100 * d, 2), round(100 * se, 2)],
        "S": rate(v["r"] <= 2),
    }


def rule1(
    tab: Mapping[str, Mapping[str, Any]],
    designs: Sequence[str] = MAIN,
    gens: Sequence[str] = BELOW,
    line: float = BAR,
    side: str = "TS",
) -> dict[str, Any]:
    """The card's reading rule 1 on the below-the-line cell-arms (keys design/gen/arm)."""
    below = {
        k: v
        for k, v in tab.items()
        if k.split("/")[0] in designs and k.split("/")[1] in gens and v["acf_mean"] < LINE_ACF
    }
    over = sorted(k for k, v in below.items() if status(v[side], line) == "over")
    both_arms = sorted(
        {(d, g) for d in designs for g in gens if all(f"{d}/{g}/{a}" in over for a in ("N", "L"))}
    )
    wn_over = [k for k in over if k.split("/")[1] in ("WN", "LN0", "J0")]
    if both_arms:
        parts = []
        for d in designs:
            acfs = [
                below[f"{d}/{g}/{a}"]["acf_mean"]
                for dd, g in both_arms
                if dd == d
                for a in ("N", "L")
            ]
            gs = [g for dd, g in both_arms if dd == d]
            if not gs:
                continue
            if "WN" in gs:
                parts.append(f"mis-sized on {d} at every persistence")
            else:
                parts.append(f"mis-sized on {d} from acf {np.floor(10 * min(acfs)) / 10:.1f}")
        verdict = "; ".join(parts)
    elif len(over) <= 1 and not wn_over:
        verdict = "holds"
    else:
        verdict = "unclear"
    return {"verdict": verdict, "n_below": len(below), "over": over}


def rule2(tab: Mapping[str, Mapping[str, Any]], over: Sequence[str], line: float = BAR) -> str:
    if not over:
        return "n/a (TS over nowhere)"
    bad = [k for k in over if status(tab[k]["TSB"], line) == "over"]
    return "fixes it" if not bad else "does not fix it: " + ", ".join(bad)


def rule3(ptab: Mapping[str, Mapping[str, Any]]) -> str:
    costs = [v["cost"][0] for v in ptab.values()]
    if not costs:
        return "n/a"
    if all(c <= 3 for c in costs):
        return "cheap"
    if any(c > 5 for c in costs):
        return "costly"
    return "in between"


def w75_reading(tab: Mapping[str, Mapping[str, Any]]) -> str:
    """Card rule 3 (question 3): W75's AR70 arms against the bar."""
    keys = [f"W75/AR70/{a}" for a in ("N", "L")]
    if not all(k in tab for k in keys):
        return "n/a"
    over = [k for k in keys if status(tab[k]["TS"]) == "over"]
    if not over:
        return "W75 was gated on a sized rule"
    return "TS over in " + ", ".join(over) + ": lead decision needed (see the record)"


# ---------------------------------------------------------------- cache and run


def _w72() -> tuple[s1.Design, Any, Any, Any]:  # pragma: no cover - needs the cache
    import wide44 as w44

    spec = w44.Spec()
    r, _, _, dose, _ = w44.load("crude")
    rows = {m: v for m, v in w44.build(r, spec).items() if m in dose}
    des = replace(s1._arrays(rows, spec.ctrl), name="W72", lags=spec.lags)
    return des, rows, dose, (w44.fit, spec)


def _w75() -> tuple[s1.Design, Any, Any, Any]:  # pragma: no cover - needs the cache
    import wide28 as w28
    import wide46 as w46

    n_all, _, mkt, daily = w46.load()
    dose = w28.dose_series(n_all, 3)
    spec = w46.SPEC
    rows = {m: v for m, v in w28.build(mkt, daily, spec).items() if m in dose}
    des = replace(s1._arrays(rows, spec.ctrl), name="W75", lags=spec.lags)
    return des, rows, dose, (w28.fit, spec)


def _d51() -> tuple[s1.Design, Any, Any, Any]:  # pragma: no cover - needs the cache
    """shift-wave-3's D51 (W51's 406 rows, 12-month outcome), built with its recipe."""
    import zipfile

    import wide28 as w28
    import wide32 as w32
    from wide27 import mi, parse_factors

    from grimstrade.cache import cache_root

    root = cache_root()
    with zipfile.ZipFile(root / w32.FACTORS) as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / w32.DAILY) as z:
        daily = w28.parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    vint = w32.load_vintages()
    dose = w32.reindex(
        w32.dose_asknown(vint, vint[w32.month_end(w32.FIRST_E)], mi(1968, 1), w32.LAST)
    )
    spec = w28.Spec(h=12, lags=12, first=w32.ROW_FIRST - 1, last=w32.ROW_LAST - 1)
    rows = {m: r for m, r in w28.build(mkt, daily, spec).items() if m in dose}
    des = replace(s1._arrays(rows, spec.ctrl), name="D51", lags=12)
    return des, rows, dose, (w28.fit, spec)


def code_check(
    name: str, des: s1.Design, rows: Any, dose: Any, fitter: Any
) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Batched fitter against the gate's own fitter at all 41 calendars on the real dose."""
    fit, spec = fitter
    ks = (0, *SHIFTS)
    first, last = min(rows), max(rows)
    months = range(first - KMAX, last + 1)
    if any(m not in dose for m in months):
        raise SystemExit(f"{name}: the dose does not cover rows + {KMAX} earlier months")
    arr = np.array([dose[m] for m in months])
    ref = np.array([fit(rows, dose, spec, k)[1] for k in ks])
    got = s1.fit_family(des, arr[:, None], ks)[0]
    return {
        "rows": des.n,
        "first": int(first),
        "last": int(last),
        "contiguous": last - first + 1 == des.n,
        "t0": round(float(ref[0]), 4),
        "gap": float(np.abs(ref - got).max()),
        "dose_acf1_rows_plus_103": round(float(acf1_cols(arr[:, None])[0]), 3),
    }


PUBLISHED = {"W72": -0.28, "W75": -0.26, "D51": -0.416}


def load(check: bool = False) -> dict[str, s1.Design]:  # pragma: no cover - needs the cache
    """The three designs; with check=True the card's code check (else stop)."""
    built = {"W72": _w72(), "W75": _w75(), "D51": _d51()}
    d51 = built["D51"][0]
    des = {
        "W72": built["W72"][0],
        "W75": built["W75"][0],
        "D200": replace(d51, name="D200", y=d51.y[-200:], c=d51.c[-200:]),
    }
    if (des["W72"].n, des["W75"].n, d51.n) != (333, 249, 406):
        raise SystemExit(f"rows {des['W72'].n}, {des['W75'].n}, {d51.n}: expected 333, 249, 406")
    if check:
        msg: dict[str, Any] = {}
        ok = True
        for name, (d, rows, dose, fitter) in built.items():
            c = code_check(name, d, rows, dose, fitter)
            nd = 3 if name == "D51" else 2
            c["published_t"] = PUBLISHED[name]
            c["ok"] = c["gap"] <= 1e-8 and c["contiguous"] and round(c["t0"], nd) == PUBLISHED[name]
            ok = ok and c["ok"]
            msg[name] = c
        msg["D200_months"] = [int(max(built["D51"][1]) - 199), int(max(built["D51"][1]))]
        print(json.dumps(msg))
        if not ok:
            raise SystemExit("code check failed")
        (out_dir() / "shift-wave-4-check.json").write_text(json.dumps(msg) + "\n")
    return des


def out_dir() -> Path:  # pragma: no cover
    p = os.environ.get("SW4_OUT")
    if not p:
        raise SystemExit("set SW4_OUT to a scratch folder for the per-draw statistics")
    Path(p).mkdir(parents=True, exist_ok=True)
    return Path(p)


def run(design: str) -> None:  # pragma: no cover - needs the cache
    des = load()[design]
    out = out_dir()
    gens = MAIN_GENS if design in MAIN else SKEW_GENS
    for gen in gens:
        p = out / f"shift-wave-4-{design}-{gen}.npz"
        if p.exists():
            print(f"{design} {gen}: done before (checkpoint)", flush=True)
            continue
        t0 = time.time()
        seed = (SEED, DESIGNS.index(design), GENERATORS.index(gen))
        res = simulate(des, gen, seed)
        flat = {f"{arm}__{k}": v for arm, parts in res.items() for k, v in parts.items()}
        np.savez_compressed(p, **flat)
        print(f"{design} {gen}: {time.time() - t0:.0f} s", flush=True)


def power() -> None:  # pragma: no cover - needs the cache
    allx = load()
    out = out_dir()
    for design in MAIN:
        for gen in P_GENS:
            p = out / f"shift-wave-4-power-{design}-{gen}.npz"
            if p.exists():
                continue
            t0 = time.time()
            seed = (SEED, DESIGNS.index(design), GENERATORS.index(gen))
            res = simulate_power(allx[design], PHI[gen], seed, FAVOURED[design])
            np.savez_compressed(p, **res)
            print(f"power {design} {gen}: {time.time() - t0:.0f} s", flush=True)


def _cells(out: Path) -> dict[str, Any]:  # pragma: no cover - reads the run's files
    tab: dict[str, Any] = {}
    for design in DESIGNS:
        for gen in GENERATORS:
            p = out / f"shift-wave-4-{design}-{gen}.npz"
            if not p.exists():
                continue
            z = np.load(p)
            res: dict[str, dict[str, np.ndarray]] = {}
            for key in z.files:
                arm, k = key.split("__")
                res.setdefault(arm, {})[k] = z[key]
            for arm in ("N", "L"):
                tab[f"{design}/{gen}/{arm}"] = summarise(res[arm], FAVOURED[design])
    return tab


def report() -> None:  # pragma: no cover - needs the run's files
    out = out_dir()
    tab = _cells(out)
    ptab: dict[str, Any] = {}
    for design in MAIN:
        for gen in P_GENS:
            p = out / f"shift-wave-4-power-{design}-{gen}.npz"
            if p.exists():
                z = np.load(p)
                ptab[f"{design}/{gen}/L"] = summarise_power(
                    {k: z[k] for k in z.files}, FAVOURED[design]
                )
    r1 = rule1(tab)
    doc: dict[str, Any] = {
        "check": json.loads((out / "shift-wave-4-check.json").read_text()),
        "rule1": r1,
        "rule1_other_sign": rule1(tab, side="TS_oth"),
        "rule1_at_488": rule1(tab, line=NOMINAL),
        "rule2": rule2(tab, r1["over"]),
        "w75": w75_reading(tab),
        "rule3": rule3(ptab),
        "cells": tab,
        "power": ptab,
    }
    if any(k.startswith("D200/") for k in tab):
        rs = rule1(tab, designs=("D200",), gens=SKEW_GENS, line=NOMINAL)
        rs["verdict"] = rs["verdict"].replace("mis-sized on D200", "skew breaks TS on D200")
        doc["skew_rule1"] = rs
        doc["skew_rule2"] = rule2(tab, rs["over"], NOMINAL)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "shift-wave-4.json").write_text(json.dumps(doc, indent=1) + "\n")
    (RESULTS / "shift-wave-4.md").write_text(markdown(doc))
    print(markdown(doc))


def _r(x: Sequence[float]) -> str:
    return f"{x[0]:.1f} ({x[1]:.1f})"


def markdown(doc: Mapping[str, Any]) -> str:
    """The results tables from the report's JSON document."""
    tab, ptab = doc["cells"], doc["power"]
    lines = [
        "# shift-wave-4: results",
        "",
        "Card `research/cards/shift-wave-4.md`; code `research/lib/shiftwave4.py`. Rates in % "
        "(MC SE) on the gate's **favoured** sign (W72 b < 0, W75 and D200 b > 0) unless marked "
        "'other'. T: t past 2 on that sign; TS: T and shifted rank <= 2 of 41 (the rule below "
        'the 0.8 line); TSB: TS and nested IAAFT rank <= 2 of 41 ("both"); S: shifted rank '
        "alone; I: IAAFT rank alone (first 1,000 draws). Status of TS against the 5.0% bar "
        "(over / at / under at 2 MC SE) in brackets; against 4.88% after the slash.",
        "",
        f"Code check: {json.dumps(doc['check'])}",
        "",
    ]
    for design in DESIGNS:
        rows = [k for k in tab if k.startswith(design + "/")]
        if not rows:
            continue
        lines += [
            f"## {design} ({tab[rows[0]]['draws']} draws per cell-arm)",
            "",
            "| Cell-arm | dose acf1 (share >= 0.8) | SD t | T | TS | TSB | S | I | "
            "TS other | TSB other | abs t >= 2 |",
            "|---|---|---:|---|---|---|---|---|---|---|---|",
        ]
        for k in rows:
            v = tab[k]
            g, a = k.split("/")[1:]
            lines.append(
                f"| {g}-{a} | {v['acf_mean']:.2f} ({100 * v['acf_share_ge_line']:.0f}%) | "
                f"{v['sd_t0']:.2f} | {_r(v['T'])} | {_r(v['TS'])} "
                f"[{v['TS_status']} / {v['TS_status_488']}] | "
                f"{_r(v['TSB'])} | {_r(v['S'])} | {_r(v['I'])} | {_r(v['TS_oth'])} | "
                f"{_r(v['TSB_oth'])} | {_r(v['T_abs'])} |"
            )
        lines.append("")
    if ptab:
        lines += [
            "## Power (planted partial R^2 1% on the favoured sign, level arm, 1,000 draws)",
            "",
            "| Cell | T | TS | TSB | cost of both (TS - TSB, paired SE) | S |",
            "|---|---|---|---|---|---|",
        ]
        for k, v in ptab.items():
            lines.append(
                f"| {k} | {_r(v['T'])} | {_r(v['TS'])} | {_r(v['TSB'])} | "
                f"{v['cost'][0]:+.1f} ({v['cost'][1]:.1f}) | {_r(v['S'])} |"
            )
        lines.append("")
    r1 = doc["rule1"]
    lines += [
        "## Reading rules",
        "",
        f"- Rule 1 (TS below the line, favoured sign, 5.0% bar): **{r1['verdict']}**; "
        f"{len(r1['over'])} of {r1['n_below']} below-the-line cell-arms over: "
        f"{', '.join(r1['over']) or 'none'}. Other sign: {doc['rule1_other_sign']['verdict']} "
        f"({len(doc['rule1_other_sign']['over'])} over). Against 4.88%: "
        f"{doc['rule1_at_488']['verdict']} ({len(doc['rule1_at_488']['over'])} over: "
        f"{', '.join(doc['rule1_at_488']['over']) or 'none'}).",
        f"- Rule 2 (does both fix it): {doc['rule2']}.",
        f"- Rule 3 (W75): {doc['w75']}.",
        f"- Rule 4 (power cost of both): {doc['rule3']}.",
    ]
    if "skew_rule1" in doc:
        s = doc["skew_rule1"]
        lines.append(
            f"- Optional (D200, skewed / spiky doses, 4.88% line): **{s['verdict']}**; "
            f"{len(s['over'])} of {s['n_below']} over: {', '.join(s['over']) or 'none'}; "
            f"both: {doc['skew_rule2']}."
        )
    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":  # pragma: no cover
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check":
        load(check=True)
    elif cmd == "run":
        run(sys.argv[2])
    elif cmd == "power":
        power()
    elif cmd == "report":
        report()
    else:
        raise SystemExit(__doc__)
