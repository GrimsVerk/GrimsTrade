"""Lane gate-size-persist-1: the size of kept gates' own test under slow outcome noise with a
persistent dose (card `research/cards/gate-size-persist-1.md`, pushed before this script's first
run). Simulation only, on the gates' own captured designs (dose grid, calendars, DK lags,
effects); synthetic outcome noise; no outcome series read beyond what the designs hold; nothing
re-scored, no verdict or count change.

Designs load only as power-floor-1 loads them (`powerfloor1.load_built`: held, withdrawn and P8
refusals before any load) or from held-rows-cure-4's open-copy pickles (W97, W102). Run under the
P8 open-audit hook:

    uv run python -I research/lib/p8audit.py research/lib/gatesizepersist1.py acf [ids...]
    uv run python -I research/lib/p8audit.py research/lib/gatesizepersist1.py size [ids...]
    uv run python -I research/lib/p8audit.py research/lib/gatesizepersist1.py ruleb [ids...]
    uv run python -I research/lib/p8audit.py research/lib/gatesizepersist1.py report
    # -> research/results/gate-size-persist-1.md / .json

Per-design outputs stay in `<cache>/gate-size-persist-1/` (not committed). Pure parts are tested
in tests/test_gatesizepersist1.py.
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # one BLAS thread per worker (CPU cap)

import copy  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import statistics  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections.abc import Mapping, Sequence  # noqa: E402
from pathlib import Path  # noqa: E402
from statistics import NormalDist  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import powercalib1 as pc  # noqa: E402

RESULTS = HERE.parent / "results"
LANE = "gate-size-persist-1"
WORKERS = 3
NULL_DRAWS = 100_000
RULEB_DRAWS = 20_000
ACF_MIN = 0.5
T_GATE = 2.0  # every kept gate's t condition: t >= 2 on the predicted side (gate-null step 4)
BAR = NormalDist().inv_cdf(1 - 0.10 / pc.MECHANISMS)  # 3.209
T_05 = NormalDist().inv_cdf(0.95)  # 1.645
VALUES = {"t2": T_GATE, "bar": BAR, "z05": T_05}
NOMINAL = {k: 1 - NormalDist().cdf(v) for k, v in VALUES.items()}
FLAG_RATIO = 2.0
HELD_CURE = ("W97", "W102")  # held-rows-cure-4's open-copy designs
# syn_crit's cell (eg 0.40, eb 0) with #614's four noise cells; stale: monthly AR 0.5
CELLS = (
    pc.Cell("Gaussian", 0.40, 0.0, None, 0.0, 0.5),
    pc.Cell("t(4)", 0.40, 0.0, 4.0, 0.0, 0.5),
    pc.Cell("slow20", 0.40, 0.0, None, 0.20, 0.5),
    pc.Cell("stale", 0.40, 0.0, None, 0.60, 0.5**12),
)
SLOW_CELLS = ("slow20", "stale")
KILL_ONLY_PASSES = ("W32", "W36", "W45", "W53", "W73", "W114", "W117", "W99", "W111", "W123")


# ------------------------------------------------------------------ pure pieces


def pooled_acf1(grid: np.ndarray) -> tuple[float, float, int]:
    """Pooled within-market lag-1 autocorrelation of a (periods, markets) dose grid (NaN where
    undefined): each market demeaned over its own defined periods; pairs of consecutive periods
    both defined; sum of products over the sum of squares of all defined cells. Returns (pooled,
    median per-market acf1 over markets with >= 3 pairs, pairs)."""
    x = np.asarray(grid, float)
    if x.ndim == 1:
        x = x[:, None]
    num = den = 0.0
    pairs = 0
    per: list[float] = []
    for j in range(x.shape[1]):
        c = x[:, j]
        ok = np.isfinite(c)
        if ok.sum() < 2:
            continue
        d = np.where(ok, c - c[ok].mean(), np.nan)
        both = ok[1:] & ok[:-1]
        sp = float((d[1:][both] * d[:-1][both]).sum())
        ss = float((d[ok] ** 2).sum())
        num += sp
        den += ss
        pairs += int(both.sum())
        if both.sum() >= 3 and ss > 0:
            per.append(sp / ss)
    pooled = num / den if den > 0 else math.nan
    return pooled, (statistics.median(per) if per else math.nan), pairs


def rates(tn: np.ndarray, values: Mapping[str, float] = VALUES) -> dict[str, float]:
    """Share of null t at or past each value (upper side), NaN draws counted as not past."""
    t = np.nan_to_num(np.asarray(tn, float), nan=-np.inf)
    return {k: float((t >= v).mean()) for k, v in values.items()}


def mc_se(p: float, n: int) -> float:
    return math.sqrt(max(p * (1 - p), 0.0) / n) if n > 0 else math.nan


def rank_pass(t0: np.ndarray, tk: np.ndarray, need: int, t_min: float = T_GATE) -> np.ndarray:
    """Rule (b) on the negative (predicted, after the flip) side: t0 <= -t_min and 1 + the count
    of shifted t strictly below t0 <= need. t0 (S,), tk (K, S)."""
    rank = 1 + (tk < t0[None, :]).sum(axis=0)
    out: np.ndarray = (np.nan_to_num(t0, nan=np.inf) <= -t_min) & (rank <= need)
    return out


def dk_t_grid(z: np.ndarray, e: np.ndarray, ti: np.ndarray, lags: int, tt: int) -> np.ndarray:
    """syn_crit's DK t per noise column: z the projected dose on the rows (n,), e the projected
    noise (n, S), ti each row's DK period, no small-sample factor."""
    sxx = float(z @ z)
    b = (z @ e) / sxx
    g = np.zeros((tt, e.shape[1]))
    np.add.at(g, ti, z[:, None] * (e - z[:, None] * b[None, :]))
    v = (g * g).sum(axis=0)
    for lag in range(1, lags + 1):
        v = v + 2 * (1 - lag / (lags + 1)) * (g[lag:] * g[:-lag]).sum(axis=0)
    out: np.ndarray = np.where(v > 0, b * sxx / np.sqrt(np.where(v > 0, v, 1.0)), np.nan)
    return out


def null_t(dose: np.ndarray, ppy: int, lags: int, effects: str, cell: pc.Cell, n: int,
           seed: Sequence[int], burn: bool, batch: int = 50) -> np.ndarray:  # fmt: skip
    """`gatepower4.syn_crit`'s null DK t's on the dose grid with another noise cell. burn=True
    makes the same rng draws syn_crit makes before its null draws (design_power's noise SD and
    IR draws, helper cell), so the Gaussian cell with syn_crit's seed gives its t's exactly."""
    import gatepower4 as gp4

    x = np.asarray(dose, dtype=float)
    mask = np.isfinite(x)
    tt, mm = x.shape
    rng = np.random.default_rng(list(seed))
    if burn:
        helper = pc.Cell("helper", 0.40, 0.0, None, 0.0, 0.5)
        pc.synth_noise(rng, tt, mm, 100, helper, ppy)
        for start in range(0, gp4.SYN_IR_DRAWS, batch):
            pc.synth_noise(rng, tt, mm, min(batch, gp4.SYN_IR_DRAWS - start), helper, ppy)
    ti, mi = np.nonzero(mask)
    if effects not in ("two-way", "market"):
        raise ValueError(f"effects: {effects!r}")
    fe = [gp4.dummies(mi, False)] + ([gp4.dummies(ti, True)] if effects == "two-way" else [])
    q = gp4.basis(np.column_stack(fe))
    z = x[ti, mi] - q @ (q.T @ x[ti, mi])
    out = []
    for start in range(0, n, batch):
        s = min(batch, n - start)
        e = pc.synth_noise(rng, tt, mm, s, cell, ppy)[ti, mi, :]
        e = e - q @ (q.T @ e)
        out.append(dk_t_grid(z, e, ti, lags, tt))
    return np.concatenate(out)


def flag(sizes: Mapping[str, Mapping[str, float]], key: str = "t2") -> bool:
    """Card step 3: size in slow20 or stale at the judged value above 2 x nominal."""
    return any(sizes[c][key] > FLAG_RATIO * NOMINAL[key] for c in SLOW_CELLS if c in sizes)


# ------------------------------------------------------------------ cache jobs


def cache_dir(sub: str = "") -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / LANE / sub if sub else cache_root() / LANE
    c.mkdir(parents=True, exist_ok=True)
    return c


def row_ids() -> list[str]:
    """The 75 R1-scale rows: power-floor-1's 73 plus held-rows-cure-4's W97 and W102."""
    rows = json.loads((RESULTS / "power-floor-1.json").read_text())["rows"]
    return sorted(rows) + list(HELD_CURE)


def load_design(gid: str) -> tuple[Any, str]:  # pragma: no cover - needs the cache
    import powerfloor1 as pf

    if gid in HELD_CURE:
        import pickle

        f = pf.cache_dir().parent / "held-rows-cure-4" / "designs" / f"{gid}.pkl"
        return pickle.loads(f.read_bytes()), ""
    return pf.load_built(gid)


def setup(gid: str) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """The design's k = 0 dose grid and syn_crit's settings (as power-floor-1 recorded them
    where it has the row; W97 / W102 the same way from their own design)."""
    import gatenull5 as g5
    import powerfloor1 as pf

    b, why = load_design(gid)
    if b is None:
        raise RuntimeError(f"not built: {why}")
    p = b.panel
    s0 = g5.sub(p, 0)
    x0 = g5.row_values(p, b.grid[:, :, None], 0)[:, 0]
    mk = p.mk[s0.keep]
    grid, cells, _gap = pf.grid_first(x0, s0.p0, mk, s0.np_, len(p.markets))
    import gatepower4 as gp4  # noqa: F401 - after the build, as power-floor-1 (patches gatenull5)

    rec = json.loads((RESULTS / "power-floor-1.json").read_text())["rows"].get(gid)
    if rec is not None:
        syn = rec["syn"]
        info = {"effects": syn["effects"], "ppy": int(syn["ppy"]), "lags": int(syn["lags"]),
                "c_syn_rec": float(syn["c_syn"]), "years": float(rec["years"])}  # fmt: skip
    else:
        import gatepower2 as gp2

        d = json.loads((RESULTS / "held-rows-cure-4-power.json").read_text())["designs"][gid]
        years = gp2.years_of(d)
        two = pf.spans_periods(s0.q, s0.p0)
        info = {"effects": "two-way" if two else "market", "ppy": max(1, round(s0.np_ / years)),
                "lags": int(b.lags), "c_syn_rec": math.nan, "years": years}  # fmt: skip
    return {"b": b, "grid": grid, "cells": cells, **info}


def acf_row(gid: str) -> str:  # pragma: no cover - needs the cache
    f = cache_dir("acf") / f"{gid}.json"
    if f.exists():
        return f"{gid}: acf cached"
    s = setup(gid)
    a, med, pairs = pooled_acf1(s["grid"])
    b = s["b"]
    out = {"acf1": a, "acf1_median_market": med, "pairs": pairs, "T": int(s["grid"].shape[0]),
           "M": int(s["grid"].shape[1]), "cells": s["cells"], "effects": s["effects"],
           "ppy": s["ppy"], "lags": s["lags"], "years": s["years"], "c_syn_rec": s["c_syn_rec"],
           "shifts": [int(k) for k in getattr(b, "shifts", ())]}  # fmt: skip
    f.write_text(json.dumps(out, indent=1))
    return f"{gid}: acf1 {a:+.3f} (median market {med:+.3f}, {pairs} pairs)"


def size_row(gid: str) -> str:  # pragma: no cover - needs the cache
    f = cache_dir("size") / f"{gid}.json"
    if f.exists():
        return f"{gid}: size cached"
    s = setup(gid)
    tt, mm = s["grid"].shape
    out: dict[str, Any] = {"draws": NULL_DRAWS}
    t0 = time.time()
    for ci, cell in enumerate(CELLS):
        if ci == 0:  # syn_crit's seed and rng order: must give the recorded c_syn
            tn = null_t(s["grid"], s["ppy"], s["lags"], s["effects"], cell, NULL_DRAWS,
                        (pc.SEED, tt, mm), burn=True)  # fmt: skip
            out["c_syn"] = float(np.quantile(tn, 1 - 0.10 / pc.MECHANISMS))
        else:
            tn = null_t(s["grid"], s["ppy"], s["lags"], s["effects"], cell, NULL_DRAWS,
                        (pc.SEED, tt, mm, ci), burn=False)  # fmt: skip
        out[cell.name] = rates(tn)
        out[cell.name + "_sd"] = float(np.nanstd(tn))
        out[cell.name + "_crit"] = float(np.quantile(tn, 1 - 0.10 / pc.MECHANISMS))
    out["secs"] = time.time() - t0
    f.write_text(json.dumps(out, indent=1))
    r = out["slow20"]
    return (f"{gid}: c_syn {out['c_syn']:.4f} (rec {s['c_syn_rec']:.4f}); slow20 t>=2 "
            f"{r['t2']:.4f}, bar {r['bar']:.5f} ({out['secs']:.0f}s)")  # fmt: skip


def ruleb_row(gid: str) -> str:  # pragma: no cover - needs the cache
    """Rule (b) on the design's own recovered shifts, dose only (controls dropped, outcome
    replaced by zeros), synthetic noise per DK period and market, Gaussian and slow20."""
    import gatenull5 as g5
    import gatepower2 as gp2

    f = cache_dir("ruleb") / f"{gid}.json"
    if f.exists():
        return f"{gid}: ruleb cached"
    s = setup(gid)
    b = s["b"]
    shifts = [int(k) for k in getattr(b, "shifts", ())]
    if len(shifts) < 20:
        f.write_text(json.dumps({"skipped": f"{len(shifts)} shifts (< 20)"}))
        return f"{gid}: ruleb skipped ({len(shifts)} shifts)"
    p0 = b.panel
    n = len(p0.d)
    p = copy.copy(p0)  # keeps a TwoWayPanel's own attributes (keeps, dt, rescale)
    p.ctrl, p.y, p.sub = np.zeros((n, 0)), np.zeros(n), {}
    need = gp2.need_of(len(shifts))
    dmin = int(p.d.min())
    dd = int(p.d.max()) - dmin + 1
    xs = {k: g5.row_values(p, b.grid[:, :, None], k) for k in [0, *shifts]}
    keeps = {k: g5.sub(p, k).keep for k in xs}
    out: dict[str, Any] = {"draws": RULEB_DRAWS, "shifts": len(shifts), "need": need}
    t_start = time.time()
    for ci, cell in enumerate(CELLS):
        if cell.name not in ("Gaussian", "slow20"):
            continue
        rng = np.random.default_rng([pc.SEED, 2, dd, len(p.markets), ci])
        passes = t2 = 0
        batch = 200
        for start in range(0, RULEB_DRAWS, batch):
            m = min(batch, RULEB_DRAWS - start)
            e = pc.synth_noise(rng, dd, len(p.markets), m, cell, s["ppy"])
            er = e[p.d - dmin, p.mk, :]
            ts = {k: g5.dk_t(p, k, xs[k], er[keeps[k]])[1] for k in xs}
            tk = np.vstack([ts[k] for k in shifts])
            passes += int(rank_pass(ts[0], tk, need).sum())
            t2 += int((np.nan_to_num(ts[0], nan=np.inf) <= -T_GATE).sum())
        out[cell.name] = {"rule_b": passes / RULEB_DRAWS, "t2_lower": t2 / RULEB_DRAWS}
    out["secs"] = time.time() - t_start
    f.write_text(json.dumps(out, indent=1))
    return (f"{gid}: rule (b) Gaussian {out['Gaussian']['rule_b']:.4f} slow20 "
            f"{out['slow20']['rule_b']:.4f} ({out['secs']:.0f}s)")  # fmt: skip


def _job(a: tuple[str, str]) -> str:  # pragma: no cover - needs the cache
    gid, kind = a
    try:
        return {"acf": acf_row, "size": size_row, "ruleb": ruleb_row}[kind](gid)
    except Exception as e:  # noqa: BLE001 - one row's failure is reported, the rest run
        return f"{gid} {kind}: ERROR {type(e).__name__}: {e}"


def run_jobs(todo: Sequence[tuple[str, str]], workers: int = WORKERS) -> None:  # pragma: no cover
    import multiprocessing as mp

    with mp.get_context("fork").Pool(workers, maxtasksperchild=1) as pool:
        for msg in pool.imap_unordered(_job, todo):
            print(msg, flush=True)


def persistent_ids() -> list[str]:  # pragma: no cover - needs the cache
    out = []
    for gid in row_ids():
        f = cache_dir("acf") / f"{gid}.json"
        if f.exists() and json.loads(f.read_text())["acf1"] >= ACF_MIN:
            out.append(gid)
    return out


# ------------------------------------------------------------------ value type and report

OUTSIDE = {  # kill-only passes outside the 75: dose acf1 as their own records give it
    "W53": ("withdrawn (P8-origin), not loaded", "0.98 (gate-null row W53, pooled)"),
    "W73": ("P8-origin design, not loaded", "0.96 (gate-null row W73, B's IAAFT acf1)"),
    "W99": ("refused design (P8 custody), not loaded", "0.998 (wide-60 dry run)"),
    "W123": ("daily, no period calendar: not in the R1-scale rows",
             "0.297 (news-pessimism-day-1, gate z)"),
}  # fmt: skip


def value_type(placebos: str) -> str:
    """The conditions a kept gate's verdict was judged against, from its gate-null placebo cell:
    every kept gate (after wide-9) needs t >= 2 on the predicted side (P) and its own placebo
    ranks on the real outcome (R)."""
    import re

    s = placebos.lower()
    out = ["P: t >= 2"]
    if re.search(r"calendar(?!-year permutation)|\bk = |\bs = |shift", s):
        out.append("R: calendars")
    clauses = re.split(r"[;|]|\bplus\b", s)
    sur = [c for c in clauses if re.search(r"iaaft|(?<!shared-)phase", c)]
    if any("gating" in c or ("shown" not in c and "descriptive" not in c) for c in sur):
        out.append("R: dose surrogates")
    if re.search(r"(#284|shared-phase)[^;|]*(gating|kill)", s):
        out.append("R: #284 joint null")
    if "permutation" in s:
        out.append("R: permutations")
    if "bootstrap" in s and "gating" in s.split("bootstrap", 1)[1][:40]:
        out.append("R: block bootstrap")
    return "; ".join(out)


def placebo_cells() -> dict[str, str]:
    import re

    import ledgerconsistency1 as lc

    text = (HERE.parent / "gate-null.md").read_text()
    out: dict[str, str] = {}
    for g in lc.gates(text):
        cells = [c.strip() for c in g.text.split("|")]
        out[g.key] = cells[1] if len(cells) > 1 else ""
    for k, v in out.items():  # "as W22": the earlier gate's placebo family
        m = re.fullmatch(r"as (W\d+)", v.strip())
        if m and m.group(1) in out:
            out[k] = out[m.group(1)]
    return out


def pct(v: float, nd: int = 2) -> str:
    return "-" if not math.isfinite(v) else f"{100 * v:.{nd}f}"


def ratio(v: float, key: str) -> str:
    return "-" if not math.isfinite(v) else f"{v / NOMINAL[key]:.1f}x"


def collect() -> dict[str, Any]:  # pragma: no cover - needs the cache
    pls = placebo_cells()
    rows: dict[str, Any] = {}
    for gid in row_ids():
        a = json.loads((cache_dir("acf") / f"{gid}.json").read_text())
        r: dict[str, Any] = {**a, "value_type": value_type(pls.get(gid, "")),
                             "placebos": pls.get(gid, ""),
                             "kill_only_pass": gid in KILL_ONLY_PASSES}  # fmt: skip
        fs, fb = cache_dir("size") / f"{gid}.json", cache_dir("ruleb") / f"{gid}.json"
        if fs.exists():
            r["size"] = json.loads(fs.read_text())
            r["reproduces_c_syn"] = (not math.isfinite(a["c_syn_rec"])) or (
                r["size"]["c_syn"] == a["c_syn_rec"]
            )
            r["flag_t2"] = flag(r["size"], "t2")
            r["flag_bar"] = flag(r["size"], "bar")
        if fb.exists():
            r["ruleb"] = json.loads(fb.read_text())
        rows[gid] = r
    pers = [g for g, r in rows.items() if r["acf1"] >= ACF_MIN]
    sized = [g for g in pers if "size" in rows[g]]
    agg: dict[str, Any] = {
        "rows": len(rows),
        "acf_ge_0.5": len(pers),
        "sized": len(sized),
        "missing_size": sorted(set(pers) - set(sized)),
        "flag_t2": sorted(g for g in sized if rows[g]["flag_t2"]),
        "flag_bar": sorted(g for g in sized if rows[g]["flag_bar"]),
        "reproduce_fail": sorted(g for g in sized if not rows[g]["reproduces_c_syn"]),
        "kill_only_flagged": sorted(
            g for g in sized if rows[g]["flag_t2"] and rows[g]["kill_only_pass"]
        ),
        "slow_vs_gauss_t2_gt2": sorted(
            g
            for g in sized
            if max(rows[g]["size"][c]["t2"] for c in SLOW_CELLS)
            > FLAG_RATIO * rows[g]["size"]["Gaussian"]["t2"]
        ),
        "ruleb_run": sorted(g for g in sized if "Gaussian" in rows[g].get("ruleb", {})),
    }
    rb = {g: rows[g]["ruleb"] for g in agg["ruleb_run"]}
    agg["ruleb_slow_gt2_gauss"] = sorted(
        g for g, v in rb.items() if v["slow20"]["rule_b"] > FLAG_RATIO * v["Gaussian"]["rule_b"]
    )
    agg["ruleb_slow_gt_rank"] = sorted(
        g for g, v in rb.items() if v["slow20"]["rule_b"] > v["need"] / (v["shifts"] + 1)
    )
    for c in ("Gaussian", "slow20", "stale"):
        for k in VALUES:
            v = [rows[g]["size"][c][k] for g in sized]
            agg[f"{c}_{k}_median"] = statistics.median(v) if v else math.nan
            agg[f"{c}_{k}_max"] = max(v) if v else math.nan
    return {"rows": rows, "aggregate": agg, "outside": OUTSIDE, "nominal": NOMINAL,
            "values": VALUES, "draws": NULL_DRAWS, "ruleb_draws": RULEB_DRAWS}  # fmt: skip


def table_md(res: Mapping[str, Any]) -> str:
    rows = res["rows"]
    L = [
        "# gate-size-persist-1: size of kept gates' own t condition under slow outcome noise",
        "",
        "Generated by `research/lib/gatesizepersist1.py report` (card "
        "`research/cards/gate-size-persist-1.md`). Synthetic noise on each design's own dose "
        f"grid; {NULL_DRAWS:,} null draws per row and cell; rule (b) {RULEB_DRAWS:,} draws. "
        "Size = share of null draws with t at or past the value (one-sided). Nominal: t >= 2 "
        f"{pct(NOMINAL['t2'], 3)}%, bar {BAR:.3f} {pct(NOMINAL['bar'], 4)}%, 1.645 5%.",
        "",
        "## Affected rows (dose acf1 >= 0.5; every one judged at t >= 2 plus own placebo ranks)",
        "",
        "| gate | dose acf1 | value type | t >= 2: Gaussian / t(4) / slow20 / stale, % "
        "(slow20 x nominal) | bar: Gaussian / slow20 / stale, % (slow20 x nominal) | 1.645: "
        "Gaussian / slow20 / stale, % | rule (b) Gaussian / slow20, % | flag t >= 2 | flag "
        "bar |",
        "|---|---:|---|---|---|---|---|---|---|",
    ]
    pers = sorted((g for g, r in rows.items() if r["acf1"] >= ACF_MIN),
                  key=lambda g: -rows[g]["acf1"])  # fmt: skip
    for g in pers:
        r = rows[g]
        name = f"**{g}** (kill-only pass)" if r["kill_only_pass"] else g
        if "size" not in r:
            L.append(f"| {name} | {r['acf1']:.3f} | {r['value_type']} | not run | | | | | |")
            continue
        z = r["size"]
        t2 = " / ".join(pct(z[c]["t2"]) for c in ("Gaussian", "t(4)", "slow20", "stale"))
        br = " / ".join(pct(z[c]["bar"], 3) for c in ("Gaussian", "slow20", "stale"))
        z5 = " / ".join(pct(z[c]["z05"], 1) for c in ("Gaussian", "slow20", "stale"))
        rb = r.get("ruleb", {})
        rbs = (
            f"{pct(rb['Gaussian']['rule_b'])} / {pct(rb['slow20']['rule_b'])}"
            if "Gaussian" in rb
            else ("-" if not rb else rb.get("skipped", "-"))
        )
        L.append(
            f"| {name} | {r['acf1']:.3f} | {r['value_type']} | {t2} "
            f"({ratio(z['slow20']['t2'], 't2')}) | {br} ({ratio(z['slow20']['bar'], 'bar')}) | "
            f"{z5} | {rbs} | {'yes' if r['flag_t2'] else 'no'} | "
            f"{'yes' if r['flag_bar'] else 'no'} |"
        )
    a = res["aggregate"]
    L += [
        "",
        "## Aggregate",
        "",
        f"- Rows checked: {a['rows']}; dose acf1 >= 0.5: {a['acf_ge_0.5']}; simulated: "
        f"{a['sized']} (missing: {', '.join(a['missing_size']) or 'none'}).",
        f"- Gaussian control reproduces the recorded c_syn exactly in every row that has one "
        f"(failures: {', '.join(a['reproduce_fail']) or 'none'}).",
        f"- Flagged at t >= 2 (slow20 or stale above 2 x nominal): {len(a['flag_t2'])} rows; "
        f"kill-only passes among them: {', '.join(a['kill_only_flagged']) or 'none'}.",
        f"- Flagged at the bar: {len(a['flag_bar'])} rows.",
        "- slow20 or stale above 2 x the row's own Gaussian size at t >= 2 (the slow part "
        f"alone, the short-sample excess set aside): {len(a['slow_vs_gauss_t2_gt2'])} rows.",
        f"- Rule (b) run on {len(a['ruleb_run'])} rows (the others have fewer than 20 recovered "
        "shifts, or, W121 and W126, are two-way panels too large for 20,000 draws here); slow20 "
        f"above 2 x its Gaussian rule (b) size: {len(a['ruleb_slow_gt2_gauss'])} rows "
        f"({', '.join(a['ruleb_slow_gt2_gauss']) or 'none'}); slow20 above the rank "
        f"condition's own level need / (1 + K): {len(a['ruleb_slow_gt_rank'])} rows "
        f"({', '.join(a['ruleb_slow_gt_rank']) or 'none'}).",
    ]
    for c in ("Gaussian", "slow20", "stale"):
        L.append(
            f"- {c}: median size at t >= 2 {pct(a[f'{c}_t2_median'])}% (max "
            f"{pct(a[f'{c}_t2_max'])}%); at the bar {pct(a[f'{c}_bar_median'], 3)}% (max "
            f"{pct(a[f'{c}_bar_max'], 3)}%); at 1.645 {pct(a[f'{c}_z05_median'], 1)}% (max "
            f"{pct(a[f'{c}_z05_max'], 1)}%)."
        )
    L += ["", "## Rows below acf1 0.5 (not simulated)", ""]
    L += ["| gate | dose acf1 | median market acf1 | value type |", "|---|---:|---:|---|"]
    for g in sorted((g for g, r in rows.items() if r["acf1"] < ACF_MIN),
                    key=lambda g: rows[g]["acf1"]):  # fmt: skip
        r = rows[g]
        L.append(f"| {g} | {r['acf1']:.3f} | {r['acf1_median_market']:.3f} | "
                 f"{r['value_type']} |")  # fmt: skip
    L += ["", "## Kill-only passes outside the 75 rows", "", "| gate | why not simulated | "
          "dose acf1 (its own record) |", "|---|---|---|"]  # fmt: skip
    for g, (why, acf) in OUTSIDE.items():
        L.append(f"| {g} | {why} | {acf} |")
    L += ["", "## Design settings", "", "| gate | T | M | lags | ppy | effects | years | "
          "shifts |", "|---|---:|---:|---:|---:|---|---:|---:|"]  # fmt: skip
    for g in sorted(rows):
        r = rows[g]
        L.append(f"| {g} | {r['T']} | {r['M']} | {r['lags']} | {r['ppy']} | {r['effects']} | "
                 f"{r['years']:.1f} | {len(r['shifts'])} |")  # fmt: skip
    return "\n".join(L) + "\n"


def write_report() -> str:  # pragma: no cover - needs the cache
    res = collect()
    (RESULTS / "gate-size-persist-1.json").write_text(json.dumps(res, indent=1, default=float))
    (RESULTS / "gate-size-persist-1.md").write_text(table_md(res))
    a = res["aggregate"]
    return (f"rows {a['rows']}, acf>=0.5 {a['acf_ge_0.5']}, sized {a['sized']}, flags t2 "
            f"{len(a['flag_t2'])}, bar {len(a['flag_bar'])}, kill-only flagged "
            f"{a['kill_only_flagged']}")  # fmt: skip


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd, ids = argv[0], list(argv[1:])
    if cmd == "acf":
        run_jobs([(g, "acf") for g in (ids or row_ids())])
    elif cmd in ("size", "ruleb"):
        run_jobs([(g, cmd) for g in (ids or persistent_ids())])
    elif cmd == "report":
        print(write_report())
    else:
        raise SystemExit(f"unknown command {cmd!r}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
