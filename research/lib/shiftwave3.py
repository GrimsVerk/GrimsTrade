"""Lane shift-wave-3 (card research/cards/shift-wave-3.md, pushed before any number): on short
designs with a 12-month overlapping outcome, does "t >= 2 and shifted rank" (the gate rule for
doses below the 0.8 acf line) pass null doses too often, and does "both" (plus the nested IAAFT
rank) fix it?

Planted-null size study, plus a small planted-signal power contrast. The outcome, controls and
rows are real (W51's 406 rows, its last 300 and 200 rows, 300 rows 1950-1974; French Mkt-RF over
m+2 .. m+13, c12, c1, rv, NW 12); only the dose is replaced by a Gaussian AR(1) series with no
link to the outcome: arm N = raw minus its past 60-month mean, arm L = raw.

    SW3_OUT=<scratch dir> uv run python -I research/lib/shiftwave3.py check
    SW3_OUT=<scratch dir> uv run python -I research/lib/shiftwave3.py run D51      # one per design
    SW3_OUT=<scratch dir> uv run python -I research/lib/shiftwave3.py power D51    # D51, D200
    SW3_OUT=<scratch dir> uv run python -I research/lib/shiftwave3.py report       # -> results/

The pure functions (top) read no file, price or network; randomness comes only from the seeds
passed in.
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
SEED = 8013
DRAWS = 4000
BATCH = 200
N_UNCOND = 1000  # draws with the nested IAAFT rank whatever their t (IAAFT rank alone)
P_DRAWS = 1000  # power cells
P_UNCOND = 300
R2 = 0.01  # planted partial R^2 (power)
NOMINAL = 2 / 41
LINE_ACF = 0.8
DESIGNS = ("D51", "D300", "D200", "E300")
GENERATORS = ("WN", "AR50", "AR70", "AR80", "AR90")
PHI = {"WN": 0.0, "AR50": 0.5, "AR70": 0.7, "AR80": 0.8, "AR90": 0.9}
BELOW = ("WN", "AR50", "AR70", "AR80")  # generators meant to sit below the line
P_DESIGNS = ("D51", "D200")
P_GENS = ("WN", "AR50", "AR80")
SHIFTS = s1.SHIFTS
KMAX = s1.KMAX
WINDOW = s1.WINDOW


# ---------------------------------------------------------------- pure functions


def acf1_cols(d: np.ndarray) -> np.ndarray:
    """Lag-1 autocorrelation of each column of d (Pearson of x[1:] on x[:-1], `wide27.acf1`)."""
    a, b = d[1:], d[:-1]
    a = a - a.mean(axis=0)
    b = b - b.mean(axis=0)
    out: np.ndarray = (a * b).sum(axis=0) / np.sqrt((a * a).sum(axis=0) * (b * b).sum(axis=0))
    return out


def arms(raw: np.ndarray) -> dict[str, np.ndarray]:
    """N = own-norm (60 months), L = the same raw series over the same months."""
    return {"N": s1.own_norm(raw, WINDOW), "L": raw[WINDOW:]}


def needs_nest(t0: np.ndarray, top: np.ndarray, bot: np.ndarray) -> np.ndarray:
    """Draws that pass "t >= 2 and shifted" on either side (the nested rank decides "both")."""
    out: np.ndarray = ((t0 >= 2) & (top <= 2)) | ((t0 <= -2) & (bot <= 2))
    return out


def planted(des: s1.Design, x0: np.ndarray, r2: float) -> np.ndarray:
    """The outcome plus beta x0, beta > 0 such that x0's partial R^2 after the controls is r2
    when the real outcome's residual is the noise."""
    yr = s1.residualise(des.y, des.c)
    xr = s1.residualise(x0, des.c)
    beta = np.sqrt(r2 / (1 - r2)) * yr.std() / xr.std()
    out: np.ndarray = des.y + beta * x0
    return out


def simulate(
    des: s1.Design,
    phi: float,
    seed: Sequence[int],
    draws: int = DRAWS,
    batch: int = BATCH,
    n_uncond: int = N_UNCOND,
) -> dict[str, dict[str, np.ndarray]]:
    """Per-draw statistics by arm: t0, ts (draws x 40), top / bot ranks among the shifted, acf
    (dose lag-1 acf over the months the gate holds), itop / ibot (nested IAAFT ranks; -1 where
    not computed)."""
    span = des.n + KMAX
    rng = np.random.default_rng(list(seed))
    acc: dict[str, dict[str, list[np.ndarray]]] = {}
    done = 0
    while done < draws:
        m = min(batch, draws - done)
        raw = s1.ar_paths(rng, span + WINDOW, phi, m)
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
                ("ts", ts),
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
    draws: int = P_DRAWS,
    n_uncond: int = P_UNCOND,
    r2: float = R2,
) -> dict[str, np.ndarray]:
    """Level-arm doses with a planted slope (partial R^2 r2) on the true calendar: per draw t0,
    top, bot, itop, ibot (-1 where not computed)."""
    span = des.n + KMAX
    rng = np.random.default_rng([*seed, 2])
    raw = s1.ar_paths(rng, span + WINDOW, phi, draws)
    dose = arms(raw)["L"]
    out: dict[str, list[Any]] = {k: [] for k in ("t0", "top", "bot", "itop", "ibot")}
    for j in range(draws):
        dj = replace(des, y=planted(des, dose[-des.n :, j], r2))
        t = s1.fit_family(dj, dose[:, j : j + 1], (0, *SHIFTS))[0]
        t0, ts = t[0], t[1:]
        top = int(1 + (ts > t0).sum())
        bot = int(1 + (ts < t0).sum())
        it, ib = -1, -1
        if j < n_uncond or (t0 >= 2 and top <= 2) or (t0 <= -2 and bot <= 2):
            it, ib = s1.nested_iaaft_rank(dj, dose[:, j], span, (*seed, 3, j))
        for k, v in (("t0", t0), ("top", top), ("bot", bot), ("itop", it), ("ibot", ib)):
            out[k].append(v)
    return {k: np.array(v) for k, v in out.items()}


def rate(mask: np.ndarray) -> list[float]:
    """[rate %, MC SE %]."""
    p, se = s1.rate_se(float(np.sum(mask)), len(mask))
    return [round(100 * p, 2), round(100 * se, 2)]


def status(r: Sequence[float], line: float = 100 * NOMINAL) -> str:
    """over / at / under for [rate %, SE %] against the line."""
    if r[0] - 2 * r[1] > line:
        return "over"
    return "at" if r[0] > line else "under"


def summarise(cell: Mapping[str, np.ndarray]) -> dict[str, Any]:
    """One cell-arm's rates (JSON-ready)."""
    t0, top, bot = cell["t0"], cell["top"], cell["bot"]
    it, ib = cell["itop"], cell["ibot"]
    first = np.arange(len(t0)) < min(N_UNCOND, len(t0))
    ts_top = (t0 >= 2) & (top <= 2)
    ts_bot = (t0 <= -2) & (bot <= 2)
    if np.any(ts_top & (it < 0)) or np.any(ts_bot & (ib < 0)):
        raise ValueError("a TS draw lacks its nested rank")
    out: dict[str, Any] = {
        "draws": len(t0),
        "acf_mean": round(float(cell["acf"].mean()), 3),
        "acf_share_ge_line": round(float((cell["acf"] >= LINE_ACF).mean()), 3),
        "sd_t0": round(float(t0.std(ddof=1)), 3),
        "T": rate(t0 >= 2),
        "T_bot": rate(t0 <= -2),
        "T_abs": rate(np.abs(t0) >= 2),
        "S": rate(top <= 2),
        "S_bot": rate(bot <= 2),
        "TS": rate(ts_top),
        "TS_bot": rate(ts_bot),
        "TSB": rate(ts_top & (it >= 1) & (it <= 2)),
        "TSB_bot": rate(ts_bot & (ib >= 1) & (ib <= 2)),
        "I": rate((it[first] >= 1) & (it[first] <= 2)),
        "I_bot": rate((ib[first] >= 1) & (ib[first] <= 2)),
        "TI": rate((t0[first] >= 2) & (it[first] >= 1) & (it[first] <= 2)),
    }
    for k in ("T", "TS", "TSB", "TS_bot"):
        out[f"{k}_status"] = status(out[k])
    return out


def summarise_power(cell: Mapping[str, np.ndarray]) -> dict[str, Any]:
    t0, top, it = cell["t0"], cell["top"], cell["itop"]
    ts = (t0 >= 2) & (top <= 2)
    tsb = ts & (it >= 1) & (it <= 2)
    d, se = s1.paired_diff(ts, tsb)
    return {
        "draws": len(t0),
        "T": rate(t0 >= 2),
        "TS": rate(ts),
        "TSB": rate(tsb),
        "cost": [round(100 * d, 2), round(100 * se, 2)],
        "S": rate(top <= 2),
    }


def rule1(tab: Mapping[str, Mapping[str, Any]], side: str = "TS") -> dict[str, Any]:
    """The card's reading rule 1 on the below-the-line cell-arms (keys design/gen/arm)."""
    below = {
        k: v
        for k, v in tab.items()
        if k.split("/")[1] in BELOW and v["acf_mean"] < LINE_ACF and "/" in k
    }
    over = sorted(k for k, v in below.items() if status(v[side]) == "over")

    def designs_with(gen: str) -> int:
        return sum(
            all(
                f"{d}/{gen}/{a}" in below and status(below[f"{d}/{gen}/{a}"][side]) == "over"
                for a in ("N", "L")
            )
            for d in DESIGNS
        )

    gen_two = [g for g in BELOW if designs_with(g) >= 2]
    wn_designs = sum(
        any(
            f"{d}/WN/{a}" in below and status(below[f"{d}/WN/{a}"][side]) == "over"
            for a in ("N", "L")
        )
        for d in DESIGNS
    )
    if "WN" in gen_two:
        verdict = "move it to every persistence"
    elif gen_two:
        acfs = [
            below[f"{d}/{g}/{a}"]["acf_mean"]
            for g in gen_two
            for d in DESIGNS
            for a in ("N", "L")
            if f"{d}/{g}/{a}" in below and status(below[f"{d}/{g}/{a}"][side]) == "over"
        ]
        verdict = f"move it down to acf {np.floor(10 * min(acfs)) / 10:.1f}"
    elif len(over) <= 2 and wn_designs < 2:
        verdict = "holds"
    else:
        verdict = "unclear"
    return {"verdict": verdict, "n_below": len(below), "over": over, "gens_two_designs": gen_two}


def rule2(tab: Mapping[str, Mapping[str, Any]], over: Sequence[str]) -> str:
    if not over:
        return "n/a (TS over nowhere)"
    bad = [k for k in over if status(tab[k]["TSB"]) == "over"]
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


# ---------------------------------------------------------------- cache and run


def load(check: bool = False) -> dict[str, s1.Design]:  # pragma: no cover - needs the cache
    """The four designs; with check=True the card's code check (else stop)."""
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
    dose51 = w32.reindex(
        w32.dose_asknown(vint, vint[w32.month_end(w32.FIRST_E)], mi(1968, 1), w32.LAST)
    )
    spec51 = w28.Spec(h=12, lags=12, first=w32.ROW_FIRST - 1, last=w32.ROW_LAST - 1)
    rows51 = {m: r for m, r in w28.build(mkt, daily, spec51).items() if m in dose51}
    d51 = replace(s1._arrays(rows51, spec51.ctrl), name="D51", lags=12)
    specE = w28.Spec(h=12, lags=12, first=mi(1950, 1) - 1, last=mi(1974, 12) - 1)
    rowsE = w28.build(mkt, daily, specE)
    dE = replace(s1._arrays(rowsE, specE.ctrl), name="E300", lags=12)
    if (d51.n, dE.n) != (406, 300):
        raise SystemExit(f"rows {d51.n}, {dE.n}: expected 406, 300")

    def tail(d: s1.Design, n: int, name: str) -> s1.Design:
        return replace(d, name=name, y=d.y[-n:], c=d.c[-n:])

    des = {"D51": d51, "D300": tail(d51, 300, "D300"), "D200": tail(d51, 200, "D200"), "E300": dE}
    if check:
        ks = (0, *SHIFTS)
        last = max(rows51)
        arr = np.array([dose51[m] for m in range(min(rows51) - KMAX, last + 1)])
        ref = np.array([w28.fit(rows51, dose51, spec51, k)[1] for k in ks])
        got = s1.fit_family(d51, arr[:, None], ks)[0]
        gap51 = float(np.abs(ref - got).max())
        rng = np.random.default_rng([SEED, 99])
        mE0 = min(rowsE) - KMAX
        xs = rng.standard_normal(max(rowsE) - mE0 + 1)
        dd = {mE0 + i: float(v) for i, v in enumerate(xs)}
        refE = np.array([w28.fit(rowsE, dd, specE, k)[1] for k in ks])
        gotE = s1.fit_family(dE, xs[:, None], ks)[0]
        gapE = float(np.abs(refE - gotE).max())
        msg = {
            "D51_t0": round(float(ref[0]), 4),
            "D51_gap": gap51,
            "E300_gap": gapE,
            "E300_rows": [int(min(rowsE)), int(max(rowsE))],
            "D51_rows": [int(min(rows51)), int(max(rows51))],
            "rows": {k: v.n for k, v in des.items()},
        }
        print(json.dumps(msg))
        if gap51 > 1e-8 or gapE > 1e-8 or round(float(ref[0]), 3) != -0.416:
            raise SystemExit("code check failed")
        (out_dir() / "shift-wave-3-check.json").write_text(json.dumps(msg) + "\n")
    return des


def out_dir() -> Path:  # pragma: no cover
    p = os.environ.get("SW3_OUT")
    if not p:
        raise SystemExit("set SW3_OUT to a scratch folder for the per-draw statistics")
    Path(p).mkdir(parents=True, exist_ok=True)
    return Path(p)


def run(design: str) -> None:  # pragma: no cover - needs the cache
    des = load()[design]
    out = out_dir()
    for gen in GENERATORS:
        t0 = time.time()
        seed = (SEED, DESIGNS.index(design), GENERATORS.index(gen))
        res = simulate(des, PHI[gen], seed)
        flat = {f"{arm}__{k}": v for arm, parts in res.items() for k, v in parts.items()}
        np.savez_compressed(out / f"shift-wave-3-{design}-{gen}.npz", **flat)
        print(f"{design} {gen}: {time.time() - t0:.0f} s", flush=True)


def power(design: str) -> None:  # pragma: no cover - needs the cache
    des = load()[design]
    out = out_dir()
    for gen in P_GENS:
        t0 = time.time()
        seed = (SEED, DESIGNS.index(design), GENERATORS.index(gen))
        res = simulate_power(des, PHI[gen], seed)
        np.savez_compressed(out / f"shift-wave-3-power-{design}-{gen}.npz", **res)
        print(f"power {design} {gen}: {time.time() - t0:.0f} s", flush=True)


def report() -> None:  # pragma: no cover - needs the run's files
    out = out_dir()
    tab: dict[str, Any] = {}
    for design in DESIGNS:
        for gen in GENERATORS:
            p = out / f"shift-wave-3-{design}-{gen}.npz"
            if not p.exists():
                continue
            z = np.load(p)
            res: dict[str, dict[str, np.ndarray]] = {}
            for key in z.files:
                arm, k = key.split("__")
                res.setdefault(arm, {})[k] = z[key]
            for arm, cell in res.items():
                tab[f"{design}/{gen}/{arm}"] = summarise(cell)
    ptab: dict[str, Any] = {}
    for design in P_DESIGNS:
        for gen in P_GENS:
            p = out / f"shift-wave-3-power-{design}-{gen}.npz"
            if p.exists():
                z = np.load(p)
                ptab[f"{design}/{gen}/L"] = summarise_power({k: z[k] for k in z.files})
    r1 = rule1(tab)
    doc = {
        "check": json.loads((out / "shift-wave-3-check.json").read_text()),
        "rule1": r1,
        "rule1_mirror": rule1(tab, "TS_bot"),
        "rule2": rule2(tab, r1["over"]),
        "rule3": rule3(ptab),
        "cells": tab,
        "power": ptab,
    }
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "shift-wave-3.json").write_text(json.dumps(doc, indent=1) + "\n")
    (RESULTS / "shift-wave-3.md").write_text(markdown(doc))
    print(markdown(doc))


def _r(x: Sequence[float]) -> str:
    return f"{x[0]:.1f} ({x[1]:.1f})"


def markdown(doc: Mapping[str, Any]) -> str:
    """The results tables from the report's JSON document."""
    tab, ptab = doc["cells"], doc["power"]
    lines = [
        "# shift-wave-3: results",
        "",
        "Card `research/cards/shift-wave-3.md`; code `research/lib/shiftwave3.py`. Rates in % "
        "(MC SE), predicted side b > 0 unless marked; nominal of a rank 4.88%. T: t >= 2; "
        "TS: t >= 2 and shifted rank <= 2 of 41 (the rule below the 0.8 line); TSB: TS and "
        'nested IAAFT rank <= 2 of 41 ("both"); S: shifted rank alone; I: IAAFT rank alone '
        "(first 1,000 draws). Status of TS (over / at / under 4.88% at 2 SE) in brackets.",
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
            "TS mirror | TSB mirror | abs t >= 2 |",
            "|---|---|---:|---|---|---|---|---|---|---|---|",
        ]
        for k in rows:
            v = tab[k]
            g, a = k.split("/")[1:]
            lines.append(
                f"| {g}-{a} | {v['acf_mean']:.2f} ({100 * v['acf_share_ge_line']:.0f}%) | "
                f"{v['sd_t0']:.2f} | {_r(v['T'])} | {_r(v['TS'])} [{v['TS_status']}] | "
                f"{_r(v['TSB'])} | {_r(v['S'])} | {_r(v['I'])} | {_r(v['TS_bot'])} | "
                f"{_r(v['TSB_bot'])} | {_r(v['T_abs'])} |"
            )
        lines.append("")
    if ptab:
        lines += [
            "## Power (planted partial R^2 1%, level arm, 1,000 draws)",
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
        f"- Rule 1 (TS below the line, predicted side): **{r1['verdict']}**; "
        f"{len(r1['over'])} of {r1['n_below']} below-the-line cell-arms over: "
        f"{', '.join(r1['over']) or 'none'}. Mirror side: {doc['rule1_mirror']['verdict']} "
        f"({len(doc['rule1_mirror']['over'])} over).",
        f"- Rule 2 (does both fix it): {doc['rule2']}.",
        f"- Rule 3 (power cost of both): {doc['rule3']}.",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":  # pragma: no cover
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check":
        load(check=True)
    elif cmd == "run":
        run(sys.argv[2])
    elif cmd == "power":
        power(sys.argv[2])
    elif cmd == "report":
        report()
    else:
        raise SystemExit(__doc__)
