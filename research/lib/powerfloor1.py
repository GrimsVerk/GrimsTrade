"""Lane power-floor-1: R1's synthetic critical-value floor (`gatepower4.syn_crit`, 100,000 null
draws) for power-scale-recompute-1's 67 kept rows and W96's open copy, then the R1 power column
(critical value max(c_own, c_syn), lower of the mean-t and direct-Sharpe readings) and its
aggregate over every kept row (card `research/cards/power-floor-1.md`, pushed before this
script's first run). Post hoc by construction: nothing re-scored, no verdict or count change.

Designs are rebuilt only through `gatepower2.load` / `gatepower3.load` (both call
`snaps.p8_guard`); held, withdrawn and P8-slip ids are refused before any load (`powerscale1.OUT`);
W96 only from held-rows-rebuild-3's open-copy pickle. Run under the audit hook:

    uv run python -I research/lib/p8audit.py research/lib/powerfloor1.py syn [ids...]
    uv run python -I research/lib/p8audit.py research/lib/powerfloor1.py w96
    uv run python -I research/lib/p8audit.py research/lib/powerfloor1.py fine [ids...]
    uv run python -I research/lib/p8audit.py research/lib/powerfloor1.py report
    # -> research/results/power-floor-1.md / .json

Per-design outputs (c_syn json, W96 and fine-grid draws) stay in `<cache>/power-floor-1/`.
Pure functions are tested in tests/test_powerfloor1.py.
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # one BLAS thread per worker (CPU cap)

import json  # noqa: E402
import math  # noqa: E402
import statistics  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections.abc import Mapping, Sequence  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import powerscale1 as ps  # noqa: E402

RESULTS = HERE.parent / "results"
LANE = "power-floor-1"
SYN_NULL = 100_000  # R1 (b): at least 100,000 null draws for a guard
SPAN_TOL = 1e-8  # residual share below which the projection spans the period dummies
WORKERS = 3
GP4 = ("W121", "W125", "W126", "W127", "W128", "W115")
FINE_IDS = ("W41", "W40", "W18", "W126")  # W126 added on the lead's call (review of #591)
R_FINE = (0.0, 1e-6, 2.5e-6, 5e-6, 1e-5, 2.5e-5, 5e-5, 1e-4, 2.5e-4, 5e-4, 1e-3, 2.5e-3, 5e-3,
          0.01, 0.02, 0.04)  # fmt: skip
SHARED_R = (0.0025, 0.005, 0.01, 0.02, 0.04)  # on both grids: pass counts must be equal
TARGETS = ("0.15", "0.3")
REPRO_N = 1000  # gate-power-2's draws: the reproduction compares counts out of 1,000


# ------------------------------------------------------------------ pure pieces


def same_count(a: float, b: float, n: int = REPRO_N) -> bool:
    """Two shares of the same n draws are the same count (exact equality in draws)."""
    return round(a * n) == round(b * n)


def t_gap(a: np.ndarray, b: np.ndarray) -> float:
    """Largest relative gap between two t vectors (NaN where both are NaN counts as equal;
    NaN on one side only is an infinite gap)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    na, nb = np.isnan(a), np.isnan(b)
    if np.any(na != nb):
        return math.inf
    ok = ~na
    if not ok.any():
        return 0.0
    d = np.abs(a[ok] - b[ok]) / np.maximum(np.abs(b[ok]), 1e-300)
    return float(d.max())


def spans_periods(q: np.ndarray, p0: np.ndarray, seed: int = 0, tol: float = SPAN_TOL) -> bool:
    """Whether the column space of the orthonormal q holds every period dummy of p0: a random
    combination of the period dummies leaves (almost) no residual after projecting on q."""
    w = np.random.default_rng(seed).standard_normal(int(p0.max()) + 1)
    v = w[p0]
    r = v - q @ (q.T @ v)
    return bool(np.linalg.norm(r) <= tol * np.linalg.norm(v))


def grid_first(x0: np.ndarray, p0: np.ndarray, mk: np.ndarray, np_: int, m: int
               ) -> tuple[np.ndarray, int, float]:  # fmt: skip
    """(DK periods, markets) grid of the rows' dose, the first row winning a shared cell;
    returns (grid, cells, largest dose gap between rows sharing a cell)."""
    out = np.full((np_, m), np.nan)
    rev = np.arange(len(x0))[::-1]
    out[p0[rev], mk[rev]] = x0[rev]
    cells = int(np.isfinite(out).sum())
    gap = float(np.max(np.abs(out[p0, mk] - x0))) if len(x0) else 0.0
    return out, cells, gap


def classify_r1(p15: float, p30: float) -> str:
    """Card: 'realistic' if rule (c) lower power >= 50% at IR 0.15, else 'moderate' if >= 50% at
    IR 0.30, else 'large only' (a grid that does not reach the IR counts as below)."""
    if math.isfinite(p15) and p15 >= 0.5:
        return "realistic"
    if math.isfinite(p30) and p30 >= 0.5:
        return "moderate"
    return "large only"


def aggregate_r1(rows: Mapping[str, Mapping[str, Any]]) -> dict[str, Any]:
    """The card's aggregate: per IR and rule (a, b, c) on the lower reading, powerscale1's
    aggregate (reaching, >= 50%, median, expected); classes; rows >= 70% at IR 0.30; how many
    critical values move (floor binds; c_own below the bar and R1's value above it)."""
    out: dict[str, Any] = {"n": len(rows)}
    for k in TARGETS:
        out[k] = {r: ps.aggregate([v[f"{r}_low"][k] for v in rows.values()]) for r in "abc"}
    cls = [classify_r1(v["c_low"]["0.15"], v["c_low"]["0.3"]) for v in rows.values()]
    out["classes"] = {c: cls.count(c) for c in ("realistic", "moderate", "large only")}
    out["ge70_at_0.3"] = {
        r: sum(1 for v in rows.values() if v[f"{r}_low"]["0.3"] >= 0.7) for r in "abc"
    }
    out["floor_binds"] = sorted(g for g, v in rows.items() if v["c_syn"] > v["c_own"])
    out["moved_above_bar"] = sorted(
        g for g, v in rows.items() if v["c_own"] <= ps.Z_BAR < v["c_r1"]
    )
    out["c_own_below_bar"] = sorted(g for g, v in rows.items() if v["c_own"] <= ps.Z_BAR)
    out["c_r1_below_bar"] = sorted(g for g, v in rows.items() if v["c_r1"] <= ps.Z_BAR)
    cs = [v["c_syn"] for v in rows.values()]
    out["c_syn_median"] = statistics.median(cs) if cs else math.nan
    out["c_r1_median"] = statistics.median(v["c_r1"] for v in rows.values()) if rows else math.nan
    return out


# ------------------------------------------------------------------ cache jobs


def cache_dir(sub: str = "") -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / LANE / sub if sub else cache_root() / LANE
    c.mkdir(parents=True, exist_ok=True)
    return c


def refused() -> frozenset[str]:
    """Ids refused before any load: powerscale1.OUT (held, withdrawn, p8-slip-3) plus the
    code gate's gate-power-2 refusals (snaps.GP2_UNTOUCHED_P8_RUN, W56, W74)."""
    from snaps import GP2_UNTOUCHED_P8_RUN

    return frozenset(ps.OUT) | frozenset(GP2_UNTOUCHED_P8_RUN) | {"W56", "W74"}


def psr1_rows() -> dict[str, dict[str, Any]]:
    """power-scale-recompute-1's rows as recorded (reproduction passed, not refused)."""
    rows = json.loads((RESULTS / "power-scale-recompute-1.json").read_text())["rows"]
    out = refused()
    return {g: v for g, v in rows.items() if v.get("repro_ok") and g not in out}


def psr1_refused() -> list[str]:
    """power-scale-recompute-1's recorded rows this lane refuses before a load (W59)."""
    rows = json.loads((RESULTS / "power-scale-recompute-1.json").read_text())["rows"]
    return sorted(g for g in rows if g in refused())


def w96_info() -> dict[str, Any]:
    """W96's open-copy design figures (held-rows-rebuild-3) and its recorded gate-power-2 row."""
    d = json.loads((RESULTS / "held-rows-rebuild-3-power.json").read_text())["designs"]["W96"]
    gates = json.loads((RESULTS / "gate-power.json").read_text())["gates"]
    seq = gates.values() if isinstance(gates, dict) else gates
    rec = next(g for g in seq if g["gid"] == "W96")
    return {"design": d, "recorded": rec}


def load_built(gid: str) -> tuple[Any, str]:  # pragma: no cover - needs the cache
    """The row's gate-power design: gatepower2 / gatepower3 load (p8_guard inside), W96 from
    held-rows-rebuild-3's open-copy pickle. Held / withdrawn ids are refused first."""
    import gatepower2 as gp2

    if gid == "W96":
        import pickle

        f = cache_dir().parent / "held-rows-rebuild-3" / "designs" / "W96.pkl"
        return pickle.loads(f.read_bytes()), ""
    if gid in refused():
        raise SystemExit(f"{gid}: held, withdrawn or code-gate refused: refused before a load")
    if gid in GP4:
        import gatepower4 as gp4

        gp4._patch_pp()  # gate-power-4's pooled_row set-up (two-way planted rows)
        return gp4.load(gid)
    src = psr1_rows()[gid]["src"]
    if src == "gp2":
        return gp2.load(gid)
    import gatepower3 as gp3

    b, why, _, _ = gp3.load(gid)
    return b, why


def years_of(gid: str) -> float:
    if gid in GP4:  # gate-power-4's pooled draws carry their years
        return float(
            np.load(cache_dir().parent / "gate-power-4" / "pooled" / f"{gid}.npz")["years"]
        )
    if gid == "W96":
        import gatepower2 as gp2

        return gp2.years_of(w96_info()["design"])
    return float(psr1_rows()[gid]["years"])


def syn_row(gid: str) -> str:  # pragma: no cover - needs the cache
    """c_syn on the design's own dose grid (dose only: synthetic noise, never an outcome)."""
    import gatenull5 as g5

    f = cache_dir("syn") / f"{gid}.json"
    if f.exists():
        return f"{gid}: syn cached"
    b, why = load_built(gid)
    if b is None:
        return f"{gid}: not built ({why})"
    p = b.panel
    s0 = g5.sub(p, 0)
    x0 = g5.row_values(p, b.grid[:, :, None], 0)[:, 0]
    mk = p.mk[s0.keep]
    grid, cells, gap = grid_first(x0, s0.p0, mk, s0.np_, len(p.markets))
    two = spans_periods(s0.q, s0.p0)
    effects = "two-way" if two else "market"
    years = years_of(gid)
    ppy = max(1, round(s0.np_ / years))
    import gatepower4 as gp4  # after the design is built (gp4 patches gatenull5 on import)

    t0 = time.time()
    c, n = gp4.syn_crit(grid, ppy, int(b.lags), effects, SYN_NULL)
    out = {"c_syn": c, "draws": n, "effects": effects, "ppy": ppy, "lags": int(b.lags),
           "rows": len(x0), "cells": cells, "shared_cell_gap": gap, "T": int(s0.np_),
           "M": len(p.markets), "secs": time.time() - t0}  # fmt: skip
    f.write_text(json.dumps(out, indent=1))
    cc = f"cells {cells}/{len(x0)}"
    return f"{gid}: c_syn {c:.3f} ({n} draws, {effects}, {cc}) {out['secs']:.0f}s"


def draws_row(gid: str, r_grid: Sequence[float], tag: str) -> str:  # pragma: no cover - cache
    """powerscale1's 20,000 shared-phase draws (same seed, same batches) on r_grid: the
    true-position t and the implied portfolio's annual Sharpe (powerscale1.run_row /
    run_direct, one pass)."""
    import gatenull5 as g5
    import gatepower2 as gp2
    import panelpower1 as pp

    f = cache_dir(tag) / f"{gid}.npz"
    if f.exists():
        return f"{gid}: {tag} cached"
    b, why = load_built(gid)
    if b is None:
        return f"{gid}: not built ({why})"
    d = gp2.design_of(b)
    sy = pp.sd_y(d)
    s0 = g5.sub(d.p, 0)
    y = d.p.y[s0.keep]
    years = years_of(gid)
    ppy = len(np.unique(s0.p0)) / years
    multi = int(b.markets) > 1
    t0 = time.time()
    ts, shs = [], []
    done = 0
    for dz in ps.batches(d, ps.N_NULL):
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in r_grid])
        ts.append(pp.dk_lin(d.p, 0, w0, w0).t(betas))
        xt = w0 - s0.q @ (s0.q.T @ w0)  # predicted side is b < 0: the portfolio is -x~
        shs.append(ps.direct_sharpe(xt, -y, w0, s0.p0, s0.np_, -betas, multi, ppy))
        done += dz.shape[2]
        if done >= ps.N_NULL:
            break
    np.savez(f, t=np.concatenate(ts, axis=1), sharpe=np.concatenate(shs, axis=1),
             n=ps.N_NULL, years=years, ppy=ppy, r_grid=np.array(r_grid))  # fmt: skip
    return f"{gid}: {tag} {done} draws {time.time() - t0:.0f}s"


def _job(a: tuple[str, str]) -> str:  # pragma: no cover - needs the cache
    gid, kind = a
    try:
        if kind == "syn":
            return syn_row(gid)
        if kind == "w96":
            return draws_row(gid, ps.R_GRID, "pooled")
        return draws_row(gid, R_FINE, "fine")
    except Exception as e:  # noqa: BLE001 - one row's failure is reported, the rest run
        return f"{gid} {kind}: ERROR {type(e).__name__}: {e}"


def run_jobs(todo: Sequence[tuple[str, str]]) -> None:  # pragma: no cover - needs the cache
    import multiprocessing as mp

    with mp.get_context("fork").Pool(WORKERS, maxtasksperchild=1) as pool:
        for msg in pool.imap_unordered(_job, todo):
            print(msg, flush=True)


# ------------------------------------------------------------------ report


def figures(tp: np.ndarray, sharpe: np.ndarray, years: float, c_syn: float) -> dict[str, Any]:
    import gatepower4 as gp4

    return gp4.r1_figures(tp, sharpe, years, c_syn)


def repro_counts(tp: np.ndarray, idx: Sequence[int]) -> list[float]:
    first = tp[:, :REPRO_N]
    return [float((np.nan_to_num(first[i], nan=-np.inf) >= ps.OLD_BAR).mean()) for i in idx]


def report() -> dict[str, Any]:  # pragma: no cover - needs the cache
    from snaps import p8_guard

    psr = psr1_rows()
    gp4rec = json.loads((RESULTS / "gate-power-4.json").read_text())
    gp4rows = gp4rec["r1_pooled"]["rows"]
    rows: dict[str, Any] = {}
    checks: dict[str, Any] = {"psr1_match": [], "psr1_mismatch": [], "repro_fail": [],
                              "gp4_match": [], "gp4_mismatch": [], "missing": []}  # fmt: skip
    checks["refused"] = psr1_refused()
    psr_dir = cache_dir().parent / "power-scale-recompute-1"
    for gid, rec in psr.items():
        fs = cache_dir("syn") / f"{gid}.json"
        if not fs.exists():
            checks["missing"].append(gid)
            continue
        syn = json.loads(fs.read_text())
        z = np.load(p8_guard(psr_dir / f"{gid}.npz"))
        sh = np.load(p8_guard(psr_dir / f"{gid}-direct.npz"))["sharpe"]
        tp = -z["t"]
        fig = figures(tp, sh, float(rec["years"]), float(syn["c_syn"]))
        same = all(
            math.isclose(fig[f"{r}_low"][k], rec[f"{r}_low"][k], rel_tol=1e-12, abs_tol=1e-12)
            or not (math.isfinite(fig[f"{r}_low"][k]) or math.isfinite(rec[f"{r}_low"][k]))
            for r in "ab" for k in TARGETS
        ) and math.isclose(fig["c_own"], rec["c_own"], rel_tol=1e-12)  # fmt: skip
        checks["psr1_match" if same else "psr1_mismatch"].append(gid)
        rep = repro_counts(tp, (3, 5))
        ok = all(same_count(a, b) for a, b in zip(rep, rec["recorded"], strict=True))
        if not ok:
            checks["repro_fail"].append(gid)
        fig.update({"set": "psr1", "src": rec["src"], "years": float(rec["years"]),
                    "rows": rec["rows"], "M": rec["M"], "T": rec["T"], "syn": syn,
                    "repro": rep, "recorded": rec["recorded"], "repro_ok": ok,
                    "grid": "coarse"})  # fmt: skip
        rows[gid] = fig
    # gate-power-4's six, from that lane's cache, against its recorded figures
    gp4_dir = cache_dir().parent / "gate-power-4" / "pooled"
    for gid in GP4:
        z = np.load(p8_guard(gp4_dir / f"{gid}.npz"))
        syn = json.loads((gp4_dir / f"{gid}-syn.json").read_text())
        tp = -z["t"]
        fig = figures(tp, z["sharpe"], float(z["years"]), float(syn["c_syn"]))
        rec = gp4rows[gid]
        same = all(
            math.isclose(fig[f"{r}_low"][k], rec[f"{r}_low"][k], rel_tol=1e-12, abs_tol=1e-12)
            for r in "abc" for k in TARGETS if math.isfinite(rec[f"{r}_low"][k])
        )  # fmt: skip
        checks["gp4_match" if same else "gp4_mismatch"].append(gid)
        rep = repro_counts(tp, (3, 5))
        ok = all(same_count(a, b) for a, b in zip(rep, rec["recorded"], strict=True))
        if not ok:
            checks["repro_fail"].append(gid)
        fig.update({"set": "gp4", "years": float(z["years"]), "rows": rec["rows"], "M": rec["M"],
                    "syn": syn, "repro": rep, "recorded": rec["recorded"], "repro_ok": ok,
                    "grid": "coarse"})  # fmt: skip
        rows[gid] = fig
    # W96's open copy
    fw, fs = cache_dir("pooled") / "W96.npz", cache_dir("syn") / "W96.json"
    if fw.exists() and fs.exists():
        z = np.load(fw)
        syn = json.loads(fs.read_text())
        tp = -z["t"]
        fig = figures(tp, z["sharpe"], float(z["years"]), float(syn["c_syn"]))
        w = w96_info()
        recd = [w["recorded"]["bar_family"][2], w["recorded"]["bar_family"][4]]
        rep = repro_counts(tp, (3, 5))
        ok = all(same_count(a, b) for a, b in zip(rep, recd, strict=True))
        if not ok:
            checks["repro_fail"].append("W96")
        fig.update({"set": "w96", "years": float(z["years"]), "rows": w["design"]["n"],
                    "M": w["design"]["M"], "syn": syn, "repro": rep, "recorded": recd,
                    "repro_ok": ok, "grid": "coarse"})  # fmt: skip
        rows["W96"] = fig
    else:
        checks["missing"].append("W96")
    # the finer r grid for the sparse event rows
    fine: dict[str, Any] = {}
    for gid in FINE_IDS:
        ff = cache_dir("fine") / f"{gid}.npz"
        if gid not in rows or not ff.exists():
            continue
        z = np.load(ff)
        src_dir = gp4_dir if gid in GP4 else psr_dir
        tc = -np.load(p8_guard(src_dir / f"{gid}.npz"))["t"]
        tf = -z["t"]
        null_ok = bool(np.allclose(tf[0], tc[0], rtol=1e-9, atol=0, equal_nan=True))
        gaps = []  # the t's at every r on both grids, compared directly
        for r in SHARED_R:
            i, j = R_FINE.index(r), ps.R_GRID.index(r)
            gaps.append((r, t_gap(tf[i], tc[j])))
        cnt = [(r, int((np.nan_to_num(tf[R_FINE.index(r)], nan=-np.inf) >= ps.Z_BAR).sum()))
               for r in SHARED_R]  # fmt: skip
        ok = null_ok and all(g <= 1e-9 for _, g in gaps)
        fig = figures(tf, z["sharpe"], float(z["years"]), rows[gid]["syn"]["c_syn"])
        fine[gid] = {"repro_ok": ok, "null_equal": null_ok, "t_rel_gap": gaps, "bar_counts": cnt,
                     **{f"{r}_low": fig[f"{r}_low"] for r in "abc"},
                     **{f"{r}": fig[r] for r in ("a", "b", "c")},
                     **{f"{r}_dir": fig[f"{r}_dir"] for r in ("a", "b", "c")},
                     "ir": fig["ir"], "dir_ir": fig["dir_ir"], "c_own": fig["c_own"]}  # fmt: skip
    coarse = {g: v for g, v in rows.items() if v["repro_ok"]}
    deciding = dict(coarse)
    first_step = {}  # coarse-grid rows whose IR 0.30 lies inside the first grid step
    for g, v in coarse.items():
        if g in fine and fine[g]["repro_ok"]:
            continue
        if v["ir"][1] > 0.3 or ("dir_ir" in v and v["dir_ir"][1] > 0.3):
            first_step[g] = {"ir1": v["ir"][1], "dir_ir1": v.get("dir_ir", [math.nan] * 2)[1],
                             "power_c_r1": v["rates_c"][1]}  # fmt: skip
    checks["first_step"] = first_step
    for gid, v in fine.items():
        if v["repro_ok"] and gid in deciding:
            deciding[gid] = {**deciding[gid], **{k: v[k] for k in ("a_low", "b_low", "c_low")},
                             "grid": "fine"}  # fmt: skip
    out = {
        "rows": rows, "fine": fine, "checks": checks, "r_fine": list(R_FINE),
        "aggregates": {
            "all": aggregate_r1(deciding),
            "all_coarse": aggregate_r1(coarse),
            "psr1": aggregate_r1({g: v for g, v in deciding.items() if v["set"] == "psr1"}),
            "gp4": aggregate_r1({g: v for g, v in deciding.items() if v["set"] == "gp4"}),
        },
        "deciding_grid": {g: v["grid"] for g, v in deciding.items()},
    }  # fmt: skip
    (RESULTS / f"{LANE}.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    md = report_md(out)
    (RESULTS / f"{LANE}.md").write_text(md)
    return out


def _p(v: float) -> str:
    return f"{100 * v:.1f}" if math.isfinite(v) else "-"


def report_md(out: Mapping[str, Any]) -> str:  # pragma: no cover - formatting
    agg = out["aggregates"]
    L = [
        "# power-floor-1: R1's power column over every kept row (synthetic floor added)",
        "",
        "Lane `power-floor-1` (card `research/cards/power-floor-1.md`). Post hoc; no count "
        "change. Power in %, on the lower of the mean-t and direct-Sharpe readings, at pooled "
        "per-year IR 0.15 / 0.30. (a) bar 3.209; (b) c_own (real null, 20,000 draws); (c) R1's "
        "value max(c_own, c_syn), c_syn from 100,000 synthetic null draws. '-' = the IR is not "
        "reached on the r grid.",
        "",
        "## Aggregates (lower reading; reaching / >= 50% / median / expected passes)",
        "",
        "| set | rows | IR | (a) bar | (b) c_own | (c) R1 value |",
        "|---|---:|---:|---|---|---|",
    ]
    for part, label in (("all", "**all kept rows (deciding)**"),
                        ("all_coarse", "all kept rows, coarse grid only"),
                        ("psr1", "power-scale-recompute-1's rows"),
                        ("gp4", "gate-power-4's six")):  # fmt: skip
        a = agg[part]
        for k in TARGETS:
            cells = [
                f"{a[k][r]['reaching']} / {a[k][r]['ge50']} / {_p(a[k][r]['median'])} / "
                f"{a[k][r]['expected']:.1f}"
                for r in "abc"
            ]
            L.append(f"| {label} | {a['n']} | {float(k):.2f} | " + " | ".join(cells) + " |")
    a = agg["all"]
    L += [
        "",
        f"Classes on rule (c), all rows: realistic {a['classes']['realistic']}, moderate "
        f"{a['classes']['moderate']}, large only {a['classes']['large only']}. Rows >= 70% at "
        f"IR 0.30: (a) {a['ge70_at_0.3']['a']}, (b) {a['ge70_at_0.3']['b']}, (c) "
        f"{a['ge70_at_0.3']['c']}.",
        "",
        f"Floor binds (c_syn > c_own) in {len(a['floor_binds'])} of {a['n']} rows: "
        f"{', '.join(a['floor_binds']) or 'none'}. c_own at or below the bar in "
        f"{len(a['c_own_below_bar'])} rows ({', '.join(a['c_own_below_bar']) or 'none'}); "
        f"R1's value moves above the bar in {len(a['moved_above_bar'])} of them "
        f"({', '.join(a['moved_above_bar']) or 'none'}). Median c_syn {a['c_syn_median']:.2f}, "
        f"median R1 value {a['c_r1_median']:.2f}.",
        "",
        "## Every row",
        "",
        "| Gate | set | years | effects | cells / rows | c_own | c_syn | R1 value | "
        "(a) 0.15 / 0.30 | (b) 0.15 / 0.30 | **(c) 0.15 / 0.30** | grid |",
        "|" + "---|" * 12,
    ]
    dec = out["deciding_grid"]
    for gid, r in sorted(out["rows"].items(), key=lambda x: x[0]):
        f = out["fine"].get(gid) if dec.get(gid) == "fine" else None
        src = f or r
        syn = r["syn"]
        L.append(
            f"| {gid} | {r['set']} | {r['years']:.1f} | {syn.get('effects', '-')} | "
            f"{syn.get('cells', '-')} / {syn.get('rows', r.get('rows', '-'))} | "
            f"{r['c_own']:.2f} | {r['c_syn']:.2f} | {r['c_r1']:.2f} | "
            f"{_p(src['a_low']['0.15'])} / {_p(src['a_low']['0.3'])} | "
            f"{_p(src['b_low']['0.15'])} / {_p(src['b_low']['0.3'])} | "
            f"**{_p(src['c_low']['0.15'])} / {_p(src['c_low']['0.3'])}** | "
            f"{dec.get(gid, 'out: reproduction failed')} |"
        )
    if out["fine"]:
        L += ["", "## Finer r grid (W41, W40, W18; W126 on the lead's call)", "",
              "| Gate | reproduces | (c) coarse 0.15 / 0.30 | (c) fine 0.15 / 0.30 | "
              "mean-t (c) fine | direct (c) fine | "
              "mean-t IR at r 1e-5 / 1e-4 / 1e-3 | direct IR same |",
              "|---|---|---|---|---|---|---|---|"]  # fmt: skip
        for gid, v in out["fine"].items():
            r = out["rows"][gid]
            i5, i4, i3 = R_FINE.index(1e-5), R_FINE.index(1e-4), R_FINE.index(1e-3)
            L.append(
                f"| {gid} | {'yes' if v['repro_ok'] else 'NO'} | "
                f"{_p(r['c_low']['0.15'])} / {_p(r['c_low']['0.3'])} | "
                f"{_p(v['c_low']['0.15'])} / {_p(v['c_low']['0.3'])} | "
                f"{_p(v['c']['0.15'])} / {_p(v['c']['0.3'])} | "
                f"{_p(v['c_dir']['0.15'])} / {_p(v['c_dir']['0.3'])} | "
                f"{v['ir'][i5]:.2f} / {v['ir'][i4]:.2f} / {v['ir'][i3]:.2f} | "
                f"{v['dir_ir'][i5]:.2f} / {v['dir_ir'][i4]:.2f} / {v['dir_ir'][i3]:.2f} |"
            )
    c = out["checks"]
    L += [
        "",
        "## Checks",
        "",
        f"- power-scale-recompute-1's recorded (a) / (b) lower figures and c_own recomputed "
        f"from its cached draws: equal in {len(c['psr1_match'])} rows, differ in "
        f"{len(c['psr1_mismatch'])} ({', '.join(c['psr1_mismatch']) or 'none'}).",
        f"- gate-power-4's recorded figures recomputed: equal in {len(c['gp4_match'])}, differ "
        f"in {len(c['gp4_mismatch'])} ({', '.join(c['gp4_mismatch']) or 'none'}).",
        f"- Reproduction (draws with t >= 3.19 among the first 1,000 at r 1% and 4%, exact "
        f"count): failed {', '.join(c['repro_fail']) or 'none'}.",
        f"- Missing c_syn or draws: {', '.join(c['missing']) or 'none'}.",
        f"- Refused before a load (code gate): {', '.join(c['refused']) or 'none'}.",
        "- Fine grid: t's at r 0.25-4% equal the coarse draws' t's (largest relative gap "
        + "; ".join(f"{g} {max(x for _, x in v['t_rel_gap']):.1e}" for g, v in out["fine"].items())
        + ").",
        "- Coarse-grid rows whose IR 0.30 lies inside the first grid step (either reading; "
        "power against R1's value at that step): "
        + (
            ", ".join(f"{g} {_p(v['power_c_r1'])}%" for g, v in sorted(c["first_step"].items()))
            or "none"
        )
        + ".",
        "",
    ]
    return "\n".join(L)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    if argv[0] == "syn":
        ids = list(argv[1:]) or [*psr1_rows(), "W96"]
        rec = psr1_rows()
        ids.sort(key=lambda g: -int(rec[g]["rows"]) if g in rec else 0)  # largest first
        run_jobs([(g, "syn") for g in ids])
    elif argv[0] == "w96":
        run_jobs([("W96", "w96")])
    elif argv[0] == "fine":
        run_jobs([(g, "fine") for g in (argv[1:] or FINE_IDS)])
    elif argv[0] == "report":
        out = report()
        print(report_md(out))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
