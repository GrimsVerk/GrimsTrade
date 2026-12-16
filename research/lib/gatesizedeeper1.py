"""Lane gate-size-deeper-1: the size of the FULL kill-only rule (t >= 2, calendar rank, dose
surrogate rank, #284 joint null, where the gate had each) under #618's four noise cells, on the
gates' own captured designs (card `research/cards/gate-size-deeper-1.md`, pushed before this
script's first run). Simulation only; synthetic outcome noise; outcome and controls replaced by
zeros before any use; nothing re-scored, no verdict or count change.

Designs load only as gate-size-persist-1 loads them (`gatesizepersist1.setup`). Run under the P8
open-audit hook, flag unset:

    uv run python -I research/lib/p8audit.py research/lib/gatesizedeeper1.py run [ids...]
    uv run python -I research/lib/p8audit.py research/lib/gatesizedeeper1.py report

Per-row outputs stay in `<cache>/gate-size-deeper-1/` (not committed). Pure parts are tested in
tests/test_gatesizedeeper1.py.
"""

from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")  # one BLAS thread per worker (CPU cap)

import copy  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from collections.abc import Mapping, Sequence  # noqa: E402
from pathlib import Path  # noqa: E402
from typing import Any  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gatesizepersist1 as gsp  # noqa: E402
import powercalib1 as pc  # noqa: E402

RESULTS = HERE.parent / "results"
LANE = "gate-size-deeper-1"
WORKERS = 3
DRAWS = 10_000
BATCH = 200  # null draws per surrogate set
N_SURR = 40  # dose surrogates per set (rank <= 2 of 41)
N_JOINT = 200  # #284 / 1,000-surrogate conditions, cut for time (card): rank <= 10 of 201
IAAFT_ROUNDS = 50
NOMINAL = gsp.NOMINAL["t2"]  # 2.275%
FLAG_RATIO = 2.0
NON_STRESS = ("Gaussian", "t(4)", "stale")
KILL_ONLY_FIRST = ("W32", "W36", "W45", "W111", "W114", "W117")
CALENDAR_ONLY = ("W32", "W36", "W111")  # kill-only passes whose full rule is rule (b)
NOT_MODELLED = {"W64": "permutations plus a block-bootstrap book", "R64": "as W64"}
LAST = ("W121", "W126")  # large two-way #284 panels


# ------------------------------------------------------------------ pure pieces


def need_of(k: int) -> int:
    """Rank need among 1 + k at the 5% level (gate-power-2's need_of)."""
    return max(1, math.floor(0.05 * (k + 1)))


def conditions(placebos: str) -> dict[str, Any]:
    """The surrogate conditions a gate's placebo cell (gate-null.md) makes gating:
    {'surr': 'iaaft' | 'phase' | 'shared' | None, 'joint': 'shared' | 'phase' | None}.
    'joint' is a 1,000-surrogate condition (#284 shared-phase, or W122's 1,000 phase
    surrogates), simulated with N_JOINT."""
    s = placebos.lower()
    out: dict[str, Any] = {"surr": None, "joint": None}
    if re.search(r"(#284|shared-phase joint)", s) and re.search(
        r"(#284|shared-phase)[^;|]*(gating|kill)", s
    ):
        out["joint"] = "shared"
    m = re.search(r"1,000 phase surrogates[^;|]*gating", s)
    if m:
        out["joint"] = "phase"
    m40 = re.search(
        r"\b40 (multivariate phase surrogates with shared phases|iaaft|phase) surrogates", s
    )
    if m40 is None:
        m40 = re.search(r"\b40 (multivariate phase) surrogates", s)
    if m40 is not None:
        fam = m40.group(1)
        out["surr"] = "shared" if fam.startswith("multivariate") else fam
    return out


def rank_low(t0: np.ndarray, tk: np.ndarray) -> np.ndarray:
    """1 + count of placebo t strictly below t0 (the predicted, negative side). tk (K, S)."""
    out: np.ndarray = 1 + (tk < t0[None, :]).sum(axis=0)
    return out


def full_pass(t0: np.ndarray, conds: Sequence[tuple[np.ndarray, int]]) -> np.ndarray:
    """t0 <= -2 and, for every (placebo t (K, S), need) condition, rank <= need."""
    ok: np.ndarray = np.nan_to_num(t0, nan=np.inf) <= -gsp.T_GATE
    for tk, need in conds:
        ok = ok & (rank_low(t0, tk) <= need)
    return ok


def flag_of(size: Mapping[str, float]) -> str:
    """Card flag rule: 'flagged' (non-stress cell above 2 x nominal), 'stress note' (slow20 above
    2 x nominal or 2 x own Gaussian, non-stress under), or 'no'."""
    lim = FLAG_RATIO * NOMINAL
    if any(size.get(c, 0.0) > lim for c in NON_STRESS):
        return "flagged"
    s20 = size.get("slow20", 0.0)
    if s20 > lim or s20 > FLAG_RATIO * size.get("Gaussian", math.inf):
        return "stress note"
    return "no"


# ------------------------------------------------------------------ surrogates


def surrogate_grid(rng: np.random.Generator, grid: np.ndarray, mask: np.ndarray, fam: str,
                   m: int, demeaned: bool) -> np.ndarray:  # fmt: skip
    """(Q, M, m) surrogates of the dose grid (Q, M), NaN where undefined. phase / iaaft: per
    market over its defined periods (independent across markets); shared: one phase per
    frequency for all markets (`paneldksize1.shared_phase`)."""
    import gatenull4
    import gatenull6

    q, mm = grid.shape
    ok = mask & np.isfinite(grid)
    if fam == "shared":
        import paneldksize1 as pdk

        g = np.where(ok, grid, 0.0)
        out: np.ndarray = pdk.shared_phase(rng, g, ok, m, demeaned=demeaned)
        return out
    out = np.full((q, mm, m), np.nan)
    for j in range(mm):
        idx = np.flatnonzero(ok[:, j])
        if len(idx) < 4:
            continue
        x = grid[idx, j][:, None]
        if fam == "phase":
            sur = gatenull4.phase_surr_batch(rng, x, m)[:, 0, :]
        elif fam == "iaaft":
            sur = gatenull6.iaaft_batch(rng, x, m, IAAFT_ROUNDS)[0][:, 0, :]
        else:
            raise ValueError(f"family {fam!r}")
        out[idx, j, :] = sur
    return out


# ------------------------------------------------------------------ cache jobs


def cache_dir(sub: str = "") -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / LANE / sub if sub else cache_root() / LANE
    c.mkdir(parents=True, exist_ok=True)
    return c


def row_ids() -> list[str]:
    """The card's rows: #618's 47 with a surrogate, #284 or permutation condition, plus W32,
    W36, W111; kill-only passes first, then by dose acf1 (largest first), W121 / W126 last."""
    res = json.loads((RESULTS / "gate-size-persist-1.json").read_text())["rows"]
    sel = [g for g, v in res.items()
           if any(k in v["value_type"] for k in ("surrog", "284", "perm"))]  # fmt: skip
    rest = sorted((g for g in sel + list(CALENDAR_ONLY)
                   if g not in KILL_ONLY_FIRST and g not in LAST),
                  key=lambda g: -res[g]["acf1"])  # fmt: skip
    return list(KILL_ONLY_FIRST) + rest + [g for g in LAST if g in sel]


def full_row(gid: str, draws: int = DRAWS, cells: Sequence[int] | None = None,
             f: Path | None = None) -> str:  # pragma: no cover - needs the cache
    """One row's full-rule sizes. Defaults are #628's run; gate-size-deeper-2 passes fewer draws,
    one cell index per job and its own output file (per-cell seeds, so a cell's draws are the
    first `draws` of #628's stream for that row and cell)."""
    import gatenull5 as g5

    if f is None:
        f = cache_dir("full") / f"{gid}.json"
    if f.exists():
        return f"{gid}: cached"
    if gid in NOT_MODELLED:
        f.write_text(json.dumps({"not_run": f"rule not modelled ({NOT_MODELLED[gid]})"}))
        return f"{gid}: not modelled"
    pls = gsp.placebo_cells().get(gid, "")
    cond = conditions(pls) if gid not in CALENDAR_ONLY else {"surr": None, "joint": None}
    s = gsp.setup(gid)
    b = s["b"]
    shifts = [int(k) for k in getattr(b, "shifts", ())]
    cal = len(shifts) >= 20  # as #618
    if not cal:
        shifts = []
    p0 = b.panel
    n = len(p0.d)
    p = copy.copy(p0)
    p.ctrl, p.y, p.sub = np.zeros((n, 0)), np.zeros(n), {}
    dmin = int(p.d.min())
    dd = int(p.d.max()) - dmin + 1
    grid = np.asarray(b.grid, float)
    xs = {k: g5.row_values(p, grid[:, :, None], k) for k in [0, *shifts]}
    keeps = {k: g5.sub(p, k).keep for k in xs}
    keep0 = keeps[0]
    out: dict[str, Any] = {"draws": draws, "shifts": len(shifts), "calendar_modelled": cal,
                           "surr": cond["surr"], "joint": cond["joint"],
                           "placebos": pls}  # fmt: skip
    t_start = time.time()
    for ci, cell in enumerate(gsp.CELLS):
        if cells is not None and ci not in cells:
            continue
        rng = np.random.default_rng([pc.SEED, 3, dd, len(p.markets), ci])
        cnt = {"t2": 0, "ruleb": 0, "full": 0}
        for start in range(0, draws, BATCH):
            m = min(BATCH, draws - start)
            e = pc.synth_noise(rng, dd, len(p.markets), m, cell, s["ppy"])
            er = e[p.d - dmin, p.mk, :]
            t0 = g5.dk_t(p, 0, xs[0], er[keep0])[1]
            conds_b: list[tuple[np.ndarray, int]] = []
            if shifts:
                tk = np.vstack([g5.dk_t(p, k, xs[k], er[keeps[k]])[1]
                                for k in shifts])  # fmt: skip
                conds_b.append((tk, need_of(len(shifts))))
            conds = list(conds_b)
            for key, ns in (("surr", N_SURR), ("joint", N_JOINT)):
                fam = cond[key]
                if fam is None:
                    continue
                sg = surrogate_grid(rng, grid, p.mask, fam, ns, bool(getattr(b, "demeaned", False)))
                xsur = g5.row_values(p, sg, 0)  # (n0, ns)
                ts = np.vstack([g5.dk_t(p, 0, xsur[:, [j]], er[keep0])[1]
                                for j in range(ns)])  # fmt: skip
                conds.append((np.nan_to_num(ts, nan=np.inf), need_of(ns)))
            cnt["t2"] += int(full_pass(t0, []).sum())
            cnt["ruleb"] += int(full_pass(t0, conds_b).sum())
            cnt["full"] += int(full_pass(t0, conds).sum())
        out[cell.name] = {k: v / draws for k, v in cnt.items()}
    out["secs"] = time.time() - t_start
    f.write_text(json.dumps(out, indent=1))
    if cells is not None:
        return f"{gid} cells {list(cells)}: done ({out['secs']:.0f}s)"
    return (f"{gid}: full G {out['Gaussian']['full']:.4f} t4 {out['t(4)']['full']:.4f} slow20 "
            f"{out['slow20']['full']:.4f} stale {out['stale']['full']:.4f} "
            f"({out['secs']:.0f}s)")  # fmt: skip


def _job(gid: str) -> str:  # pragma: no cover - needs the cache
    try:
        return full_row(gid)
    except Exception as e:  # noqa: BLE001 - one row's failure is reported, the rest run
        return f"{gid}: ERROR {type(e).__name__}: {e}"


def run_jobs(ids: Sequence[str], workers: int = WORKERS) -> None:  # pragma: no cover
    import multiprocessing as mp

    with mp.get_context("fork").Pool(workers, maxtasksperchild=1) as pool:
        for msg in pool.imap(_job, ids):
            print(msg, flush=True)


# ------------------------------------------------------------------ report


def pct(v: float | None, nd: int = 2) -> str:
    return "-" if v is None or not math.isfinite(v) else f"{100 * v:.{nd}f}"


def mc_se(p: float, n: int = DRAWS) -> float:
    return math.sqrt(max(p * (1 - p), 0.0) / n)


CELL_NAMES = ("Gaussian", "t(4)", "slow20", "stale")


def collect() -> dict[str, Any]:  # pragma: no cover - needs the cache
    res = json.loads((RESULTS / "gate-size-persist-1.json").read_text())["rows"]
    rows: dict[str, Any] = {}
    for gid in row_ids():
        f = cache_dir("full") / f"{gid}.json"
        r: dict[str, Any] = {
            "acf1": res[gid]["acf1"],
            "value_type": res[gid]["value_type"],
            "kill_only_pass": gid in gsp.KILL_ONLY_PASSES,
            "size618": res[gid].get("size"),
            "ruleb618": res[gid].get("ruleb"),
        }
        if not f.exists():
            r["status"] = "not run (time)"
        else:
            d = json.loads(f.read_text())
            if "not_run" in d:
                r["status"] = "not run (" + d["not_run"] + ")"
            else:
                r.update({k: v for k, v in d.items() if k != "acf1"})
                r["status"] = "run"
                r["flag"] = flag_of({c: d[c]["full"] for c in CELL_NAMES})
        rows[gid] = r
    run = [g for g, r in rows.items() if r["status"] == "run"]
    agg: dict[str, Any] = {
        "rows": len(rows),
        "run": len(run),
        "not_run": {g: r["status"] for g, r in rows.items() if r["status"] != "run"},
        "flagged": sorted(g for g in run if rows[g]["flag"] == "flagged"),
        "stress": sorted(g for g in run if rows[g]["flag"] == "stress note"),
    }
    for c in CELL_NAMES:
        v = sorted(rows[g][c]["full"] for g in run)
        if v:
            agg[f"{c}_median"] = float(np.median(v))
            agg[f"{c}_max"] = v[-1]
            agg[f"{c}_over2nom"] = sum(x > FLAG_RATIO * NOMINAL for x in v)
    agg["slow_over2_own_gauss"] = sorted(
        g for g in run if rows[g]["slow20"]["full"] > FLAG_RATIO * rows[g]["Gaussian"]["full"]
    )
    return {"rows": rows, "aggregate": agg, "draws": DRAWS, "nominal": NOMINAL}


def table_md(res: Mapping[str, Any]) -> str:
    rows = res["rows"]
    a = res["aggregate"]
    L = [
        "# gate-size-deeper-1: size of the full kill-only rule under four noise cells",
        "",
        "Generated by `research/lib/gatesizedeeper1.py report` (card "
        "`research/cards/gate-size-deeper-1.md`). Synthetic noise on each design's own dose "
        f"grid; {DRAWS:,} null draws per row and cell; nominal {pct(NOMINAL, 3)}% (t >= 2); "
        f"MC SE about {pct(mc_se(NOMINAL), 2)} points at nominal. Full = every modelled "
        "condition; rule (b) = t and calendar rank only (same draws); t = t >= 2 alone. "
        "Every #284 row (W114, W117, R114, R117, W122, W125, W127, W128) is an upper bound: "
        "the gates' #284 condition also needs |t| above the null's 95% |t| quantile, not "
        "modelled here (review-628; record section 2).",
        "",
        "| gate | dose acf1 | conditions modelled | full: Gaussian / t(4) / slow20 / stale, % "
        "| full slow20 / stale x own Gaussian | rule (b): Gaussian / slow20, % | t alone: "
        "Gaussian / slow20, % (#618) | flag |",
        "|---|---:|---|---|---|---|---|---|",
    ]
    for g, r in rows.items():
        name = f"**{g}** (kill-only pass)" if r["kill_only_pass"] else g
        if r["status"] != "run":
            L.append(f"| {name} | {r['acf1']:.3f} | {r['value_type']} | {r['status']} | | | | |")
            continue
        cm = ["t >= 2"]
        cm.append(f"calendar rank ({r['shifts']} shifts)" if r["calendar_modelled"]
                  else "calendar NOT modelled (no recovered shifts; upper bound)")  # fmt: skip
        if r["surr"]:
            cm.append(f"{r['surr']} surrogates 40")
        if r["joint"]:
            cm.append(
                f"{r['joint']} joint {N_JOINT} (#284 / 1,000), one-sided only: the gate's |t| "
                "part not modelled, upper bound"
            )
        full = " / ".join(pct(r[c]["full"]) for c in CELL_NAMES)
        gs = r["Gaussian"]["full"]
        rat = " / ".join(
            "-" if gs <= 0 else f"{r[c]['full'] / gs:.1f}x" for c in ("slow20", "stale")
        )
        rb = f"{pct(r['Gaussian']['ruleb'])} / {pct(r['slow20']['ruleb'])}"
        tt = (f"{pct(r['Gaussian']['t2'])} / {pct(r['slow20']['t2'])}"
              + (f" ({pct(r['size618']['Gaussian']['t2'])} / {pct(r['size618']['slow20']['t2'])})"
                 if r.get("size618") else ""))  # fmt: skip
        L.append(f"| {name} | {r['acf1']:.3f} | {'; '.join(cm)} | {full} | {rat} | {rb} | {tt} | "
                 f"{r['flag']} |")  # fmt: skip
    L += [
        "",
        "## Aggregate",
        "",
        f"- Rows: {a['rows']}; run: {a['run']}; not run: "
        + (", ".join(f"{g} ({s})" for g, s in a["not_run"].items()) or "none")
        + ".",
        f"- Flagged (full rule above 2 x nominal in Gaussian, t(4) or stale): "
        f"{len(a['flagged'])} ({', '.join(a['flagged']) or 'none'}).",
        f"- Stress note only (slow20): {len(a['stress'])} ({', '.join(a['stress']) or 'none'}).",
        f"- slow20 above 2 x the row's own Gaussian full-rule size: "
        f"{len(a['slow_over2_own_gauss'])} ({', '.join(a['slow_over2_own_gauss']) or 'none'}).",
    ]
    for c in CELL_NAMES:
        if f"{c}_median" in a:
            L.append(
                f"- {c}: median full-rule size {pct(a[f'{c}_median'])}% (max "
                f"{pct(a[f'{c}_max'])}%); above 2 x nominal in {a[f'{c}_over2nom']} rows."
            )
    return "\n".join(L) + "\n"


def write_report() -> str:  # pragma: no cover - needs the cache
    res = collect()
    (RESULTS / "gate-size-deeper-1.json").write_text(json.dumps(res, indent=1, default=float))
    (RESULTS / "gate-size-deeper-1.md").write_text(table_md(res))
    a = res["aggregate"]
    return f"run {a['run']} of {a['rows']}; flagged {a['flagged']}; stress {a['stress']}"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd, ids = argv[0], list(argv[1:])
    if cmd == "run":
        run_jobs(ids or row_ids())
    elif cmd == "report":
        print(write_report())
    elif cmd == "conds":
        pls = gsp.placebo_cells()
        for g in row_ids():
            print(g, conditions(pls.get(g, "")) if g not in CALENDAR_ONLY else "calendar only")
    else:
        raise SystemExit(f"unknown command {cmd!r}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
