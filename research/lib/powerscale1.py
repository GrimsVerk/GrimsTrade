"""Lane power-scale-recompute-1: gate-power-2 / -3's kept rows on the pooled per-period IR scale,
power at pooled IR 0.15 and 0.30 against (a) the nominal bar and (b) each design's own simulated
null critical value (card `research/cards/power-scale-recompute-1.md`, pushed before this script's
first run). Post hoc by construction: nothing re-scored, no verdict or count change.

Each row's design is rebuilt only through `gatepower2.load` / `gatepower3.load` (both call
`snaps.p8_guard`); held and withdrawn rows are refused before any load. Run under the audit hook:

    uv run python -I research/lib/p8audit.py research/lib/powerscale1.py draws [ids...]
    uv run python -I research/lib/p8audit.py research/lib/powerscale1.py report
    # -> research/results/power-scale-recompute-1.md / .json

Per-draw summaries (t on the fitter's side per r and draw) stay in
`<cache>/power-scale-recompute-1/`. Pure functions are tested in tests/test_powerscale1.py.
"""

from __future__ import annotations

import json
import math
import statistics
import subprocess
import sys
import time
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gatepower2 as gp2  # noqa: E402
from gatepower3 import ir_power  # noqa: E402

RESULTS = HERE.parent / "results"
AS_RECORDED = "778929d7"  # both result files as their lanes wrote them (gpcustody_recompute)
R_GRID = (0.0, 0.0025, 0.005, 0.01, 0.02, 0.04, 0.08, 0.16)
N_NULL = 20_000
N_CHEAP = 5_000
MAX_MINUTES = 40.0
BATCH = 25
MECHANISMS = 150  # "Count after summary-33"
ALPHA = 0.10 / MECHANISMS
Z_BAR = 3.209  # one-sided normal z of 0.10 / 150
OLD_BAR = gp2.BAR_FAMILY  # 3.19, gate-power-2's family bar (reproduction check)
IR_TARGETS = (0.15, 0.30)
WORKERS = 3
P8_SLIP3 = ("W50", "W53", "W54", "W55")
HELD = ("W48", "W51", "W73", "R73", "W82", "W83", "W90", "W96", "W97", "W102", "R99", "W63",
        "W66", "W78")  # fmt: skip
WITHDRAWN = ("R36",)
OUT = frozenset(P8_SLIP3 + HELD + WITHDRAWN)


# ------------------------------------------------------------------ pure pieces


def own_crit(t_pred_null: np.ndarray, alpha: float = ALPHA) -> float:
    """The (1 - alpha) quantile of the predicted-side t under the design's own null."""
    v = np.asarray(t_pred_null, dtype=float)
    v = v[np.isfinite(v)]
    return float(np.quantile(v, 1 - alpha)) if v.size else math.nan


def pass_rates(t_pred: np.ndarray, c: float) -> list[float]:
    """Share of draws with predicted-side t >= c, per r (rows of t_pred, NaN counts as no)."""
    with np.errstate(invalid="ignore"):
        out: list[float] = (np.nan_to_num(t_pred, nan=-np.inf) >= c).mean(axis=1).tolist()
    return out


def pooled_ir(t_pred: np.ndarray, years: float) -> list[float]:
    """gatepower2.ir_at on predicted-side t: mean planted shift over sqrt(years)."""
    return gp2.ir_at({"t": -np.asarray(t_pred)}, years)


def at_ir(rates: Sequence[float], ir: Sequence[float], target: float) -> float:
    """Power at a pooled IR, linear in IR along the r grid; NaN if not reached."""
    if not all(math.isfinite(x) for x in ir):
        return math.nan
    return ir_power(list(rates), list(ir), target)


def row_figures(t_pred: np.ndarray, years: float, z_bar: float = Z_BAR) -> dict[str, Any]:
    """Per row: pooled IR per r, rates and power at the targets for (a) and (b), size, c_own."""
    c = own_crit(t_pred[0])
    ir = pooled_ir(t_pred, years)
    ra, rb = pass_rates(t_pred, z_bar), pass_rates(t_pred, c)
    return {
        "ir": ir,
        "rates_a": ra,
        "rates_b": rb,
        "c_own": c,
        "null_sd": float(np.nanstd(t_pred[0])),
        "size_a": ra[0],
        "a": {str(v): at_ir(ra, ir, v) for v in IR_TARGETS},
        "b": {str(v): at_ir(rb, ir, v) for v in IR_TARGETS},
    }


def direct_sharpe(
    xt: np.ndarray, y: np.ndarray, w: np.ndarray, p0: np.ndarray, np_: int,
    betas: np.ndarray, multi: bool, ppy: float,
) -> np.ndarray:  # fmt: skip
    """Annual Sharpe of the implied portfolio per (r, draw) (card amendment): per period
    P_t = sum x~ (y + beta w) / sum |x~| (multi-market) or x~ (y + beta w) (single series).
    xt, w (n, S); y (n,); betas (R, S); p0 (n,) period index in 0..np_-1."""
    s = xt.shape[1]
    a = np.zeros((np_, s))
    b = np.zeros((np_, s))
    d = np.zeros((np_, s))
    np.add.at(a, p0, xt * y[:, None])
    np.add.at(b, p0, xt * w)
    np.add.at(d, p0, np.abs(xt))
    has = np.zeros(np_, dtype=bool)
    has[p0] = True
    a, b, d = a[has], b[has], d[has]
    if multi:
        d = np.where(d > 0, d, np.nan)
        a, b = a / d, b / d
    pr = a[None, :, :] + betas[:, None, :] * b[None, :, :]  # (R, T, S)
    with np.errstate(invalid="ignore", divide="ignore"):
        out: np.ndarray = np.nanmean(pr, axis=1) / np.nanstd(pr, axis=1, ddof=1) * math.sqrt(ppy)
    return out


def direct_ir(sh: np.ndarray) -> list[float]:
    """Mean over draws of Sharpe(r) - Sharpe(0), per r (paired within draws)."""
    out: list[float] = np.nanmean(sh - sh[0][None, :], axis=1).tolist()
    return out


def lower(a: float, b: float) -> float:
    """The lower of two powers; the one present if the other is missing (card amendment 4)."""
    got = [x for x in (a, b) if math.isfinite(x)]
    return min(got) if got else math.nan


def aggregate(vals: Sequence[float]) -> dict[str, Any]:
    got = [x for x in vals if math.isfinite(x)]
    return {
        "reaching": len(got),
        "ge50": sum(1 for x in got if x >= 0.5),
        "median": statistics.median(got) if got else math.nan,
        "expected": sum(got),
    }


# ------------------------------------------------------------------ rows and draws


def recorded_rows() -> dict[str, dict[str, Any]]:
    """Kept rows of both result files as recorded, keyed by id, with the lane's tag."""
    out: dict[str, dict[str, Any]] = {}
    for name, lane in (("gate-power.json", "gp2"), ("gate-power-3.json", "gp3")):
        rel = f"research/results/{name}"
        text = subprocess.run(["git", "show", f"{AS_RECORDED}:{rel}"], cwd=HERE, check=True,
                              capture_output=True, text=True).stdout  # fmt: skip
        gates = json.loads(text)["gates"]
        seq = gates.values() if isinstance(gates, dict) else gates
        for g in seq:
            if g.get("ok") and "main" in g and g["gid"] not in OUT:
                out[g["gid"]] = {**g, "src": lane}
    return out


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    sys.path.insert(0, str(HERE.parents[1] / "src"))
    from grimstrade.cache import cache_root

    c = cache_root() / "power-scale-recompute-1"
    c.mkdir(parents=True, exist_ok=True)
    return c


def batches(d: Any, n: int) -> Iterator[np.ndarray]:  # pragma: no cover - needs the cache
    """panelpower1.outer_batches(d, "PS", n), one batch at a time (same rng sequence)."""
    import paneldksize1 as pdk

    rng = np.random.default_rng(d.s_seed)
    for a in range(0, n, BATCH):
        yield pdk.shared_phase(rng, d.grid, d.p.mask, min(BATCH, n - a), demeaned=d.demeaned,
                               shared=True)  # fmt: skip


def run_row(gid: str, src: str) -> str:  # pragma: no cover - needs the cache
    import gatenull5 as g5
    import panelpower1 as pp

    if gid in OUT:
        raise SystemExit(f"{gid}: held or withdrawn (gate-power-custody, p8-slip-3): refused")
    f = cache_dir() / f"{gid}.npz"
    if f.exists():
        return f"{gid}: cached"
    kind, true = None, None
    if src == "gp2":
        b, why = gp2.load(gid)
    else:
        import gatepower3 as gp3

        b, why, kind, true = gp3.load(gid)
    if b is None:
        return f"{gid}: not built ({why})"
    d = gp2.design_of(b)
    sy = pp.sd_y(d)
    fit = None
    if kind is not None:
        import gatepower3 as gp3

        fit = gp3.refit_fn(kind)
    t0 = time.time()
    n = N_NULL
    ts: list[np.ndarray] = []
    done = 0
    for dz in batches(d, n):
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in R_GRID])
        if fit is None:
            t = pp.dk_lin(d.p, 0, w0, w0).t(betas)
        else:
            s0 = g5.sub(d.p, 0)
            wk = pp.planted_rows(d.p, dz, 0)
            xb = true.x[s0.keep].copy()
            yk, per = d.p.y[s0.keep], d.p.d[s0.keep]
            t = np.empty(betas.shape)
            for c in range(dz.shape[2]):
                xb[:, true.j] = w0[:, c]
                for ri in range(betas.shape[0]):
                    t[ri, c] = fit(xb, yk + betas[ri, c] * wk[:, c], per, d.p.lags, true.j)[1]
        ts.append(t)
        done += dz.shape[2]
        if done == BATCH and (time.time() - t0) * n / BATCH / 60 > MAX_MINUTES:
            n = N_CHEAP  # card's cost rule; the rng sequence is the same, so stop at n
        if done >= n:
            break
    tt = np.concatenate(ts, axis=1)
    np.savez(f, t=tt, n=n)
    return f"{gid}: {tt.shape[1]} draws {time.time() - t0:.0f}s"


def _job(a: tuple[str, str]) -> str:  # pragma: no cover - needs the cache
    try:
        return run_row(*a)
    except Exception as e:  # noqa: BLE001 - one row's failure is reported, the rest run
        return f"{a[0]}: ERROR {type(e).__name__}: {e}"


def run_direct(gid: str, src: str) -> str:  # pragma: no cover - needs the cache
    """The card amendment's direct Sharpe on the same draws as run_row."""
    import gatenull5 as g5
    import panelpower1 as pp

    if gid in OUT:
        raise SystemExit(f"{gid}: held or withdrawn (gate-power-custody, p8-slip-3): refused")
    f = cache_dir() / f"{gid}-direct.npz"
    if f.exists():
        return f"{gid}: direct cached"
    base = cache_dir() / f"{gid}.npz"
    if not base.exists():
        return f"{gid}: no first-recompute draws"
    n = int(np.load(base)["n"])
    if src == "gp2":
        b, why = gp2.load(gid)
    else:
        import gatepower3 as gp3

        b, why, _, _ = gp3.load(gid)
    if b is None:
        return f"{gid}: not built ({why})"
    d = gp2.design_of(b)
    sy = pp.sd_y(d)
    s0 = g5.sub(d.p, 0)
    y = d.p.y[s0.keep]
    years = float(recorded_rows()[gid]["years"])
    ppy = len(np.unique(s0.p0)) / years
    multi = int(recorded_rows()[gid]["M"]) > 1
    t0 = time.time()
    out: list[np.ndarray] = []
    done = 0
    for dz in batches(d, n):
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in R_GRID])
        xt = w0 - s0.q @ (s0.q.T @ w0)  # predicted side is b < 0 here: the portfolio is -x~
        out.append(direct_sharpe(xt, -y, w0, s0.p0, s0.np_, -betas, multi, ppy))
        done += dz.shape[2]
        if done >= n:
            break
    sh = np.concatenate(out, axis=1)
    np.savez(f, sharpe=sh, n=n)
    return f"{gid}: direct {sh.shape[1]} draws {time.time() - t0:.0f}s"


def _job_direct(a: tuple[str, str]) -> str:  # pragma: no cover - needs the cache
    try:
        return run_direct(*a)
    except Exception as e:  # noqa: BLE001 - one row's failure is reported, the rest run
        return f"{a[0]}: ERROR {type(e).__name__}: {e}"


def draws(ids: Sequence[str], direct: bool = False) -> None:  # pragma: no cover - needs the cache
    import multiprocessing as mp

    rows = recorded_rows()
    todo = [(g, rows[g]["src"]) for g in (ids or rows) if g in rows
            and math.isfinite(float(rows[g].get("years") or math.nan))]  # fmt: skip
    todo.sort(key=lambda a: -int(rows[a[0]].get("n") or 0))  # largest first
    with mp.get_context("fork").Pool(WORKERS, maxtasksperchild=1) as pool:
        for msg in pool.imap_unordered(_job_direct if direct else _job, todo):
            print(msg, flush=True)


# ------------------------------------------------------------------ report


def old_ir(g: Mapping[str, Any], v: float) -> float:
    if "ir_power" in g:
        return float(g["ir_power"][str(v)])
    ir = g.get("ir")
    return at_ir(g["main"], ir, v) if ir else math.nan


def p(v: float) -> str:
    return f"{100 * v:.1f}" if math.isfinite(v) else "-"


def report() -> None:  # pragma: no cover - needs the cache
    rows = recorded_rows()
    out: dict[str, Any] = {"rows": {}, "missing": [], "no_years": []}
    for gid, g in rows.items():
        yrs = float(g.get("years") or math.nan)
        if not math.isfinite(yrs):
            out["no_years"].append(gid)
            continue
        f = cache_dir() / f"{gid}.npz"
        if not f.exists():
            out["missing"].append(gid)
            continue
        z = np.load(f)
        tp = -z["t"]
        fig = row_figures(tp, yrs)
        first = tp[:, :1000]
        rep = [float((np.nan_to_num(first[i], nan=-np.inf) >= OLD_BAR).mean()) for i in (3, 5)]
        rec = [g["bar_family"][2], g["bar_family"][4]]
        fig.update({
            "src": g["src"], "years": yrs, "n_draws": int(z["n"]), "T": g["T"], "M": g["M"],
            "rows": g["n"], "repro": rep, "recorded": rec,
            "repro_ok": all(abs(a - b) <= 0.001 for a, b in zip(rep, rec, strict=True)),
            "old": {str(v): old_ir(g, v) for v in IR_TARGETS}, "main_rule": g["main_rule"],
        })  # fmt: skip
        fd = cache_dir() / f"{gid}-direct.npz"
        if fd.exists():  # card amendment: the direct Sharpe of the implied portfolio
            dir_ir = direct_ir(np.load(fd)["sharpe"])
            fig["dir_ir"] = dir_ir
            for rule, rates in (("a", fig["rates_a"]), ("b", fig["rates_b"])):
                fig[rule + "_dir"] = {str(v): at_ir(rates, dir_ir, v) for v in IR_TARGETS}
                fig[rule + "_low"] = {
                    str(v): lower(fig[rule][str(v)], fig[rule + "_dir"][str(v)])
                    for v in IR_TARGETS
                }  # fmt: skip
        out["rows"][gid] = fig
    ok = {k: v for k, v in out["rows"].items() if v["repro_ok"]}
    agg: dict[str, Any] = {}
    for part, sel in (("gp2", "gp2"), ("gp3", "gp3"), ("all", None)):
        rs = [v for v in ok.values() if sel is None or v["src"] == sel]
        agg[part] = {"n": len(rs)}
        for v in IR_TARGETS:
            k = str(v)
            agg[part][k] = {
                "old": aggregate([r["old"][k] for r in rs]),
                "a": aggregate([r["a"][k] for r in rs]),
                "b": aggregate([r["b"][k] for r in rs]),
                # added after the first look (presentation only): (a) / (b) on the old rows
                "a_same": aggregate([r["a"][k] for r in rs if math.isfinite(r["old"][k])]),
                "b_same": aggregate([r["b"][k] for r in rs if math.isfinite(r["old"][k])]),
                **{
                    f"{rule}_{sc}": aggregate(
                        [r[f"{rule}_{sc}"][k] for r in rs if f"{rule}_{sc}" in r]
                    )
                    for rule in ("a", "b")
                    for sc in ("dir", "low")
                },  # fmt: skip
            }
        cs = [r["c_own"] for r in rs if math.isfinite(r["c_own"])]
        agg[part]["c_own_median"] = statistics.median(cs) if cs else math.nan
        agg[part]["c_own_above_bar"] = sum(1 for c in cs if c > Z_BAR)
        agg[part]["size_a_median"] = statistics.median(r["size_a"] for r in rs) if rs else math.nan
        agg[part]["size_a_expected"] = sum(r["size_a"] for r in rs)
    out["aggregates"] = agg
    out["failed_repro"] = sorted(k for k, v in out["rows"].items() if not v["repro_ok"])
    (RESULTS / "power-scale-recompute-1.json").write_text(json.dumps(out, indent=1) + "\n")
    (RESULTS / "power-scale-recompute-1.md").write_text(report_md(out))
    print(report_md(out))


def report_md(out: Mapping[str, Any]) -> str:  # pragma: no cover - formatting
    L = [
        "# power-scale-recompute-1: gate-power-2 / -3 kept rows at pooled IR 0.15 and 0.30",
        "",
        "Post hoc, descriptive (card `research/cards/power-scale-recompute-1.md`). Pooled IR = "
        "mean planted shift of the gate's t / sqrt(years of DK periods) (gate-power-2's "
        "`ir_at`). (a) t >= 3.209 (0.10/150); (b) t >= c_own, the design's own (1 - 0.10/150) "
        "quantile of 20,000 shared-phase null draws (about 13 draws beyond it: noisy). Old = "
        "the main rule (|t| >= 2 with the rank, an upper bound) at the same pooled IR, as "
        "recorded. Power in %; '-' = the target IR is not reached at r 16%.",
        "",
        "## Aggregates (rows whose reproduction check passed)",
        "",
        "| set | rows | IR | old: reaching / >=50% / median / expected | (a) bar 3.209 | "
        "(b) own c | median c_own; rows c_own > 3.209 | median size at 3.209; sum |",
        "|---|---:|---:|---|---|---|---|---|",
    ]
    for part, a in out["aggregates"].items():
        for v in IR_TARGETS:
            k = str(v)
            cells = []
            for rule in ("old", "a", "b"):
                x = a[k][rule]
                cells.append(f"{x['reaching']} / {x['ge50']} / {p(x['median'])} / "
                             f"{x['expected']:.1f}")  # fmt: skip
            L.append(
                f"| {part} | {a['n']} | {v:.2f} | "
                + " | ".join(cells)
                + f" | {a['c_own_median']:.2f}; {a['c_own_above_bar']} | "
                + f"{p(a['size_a_median'])}; {a['size_a_expected']:.2f} |"
            )
    L += ["", "Same rows as the old column (rows the old grid reaches; added after the first "
          "look, presentation only): median / expected passes.", "",
          "| set | IR | old | (a) | (b) |", "|---|---:|---|---|---|"]  # fmt: skip
    for part, a in out["aggregates"].items():
        for v in IR_TARGETS:
            x = a[str(v)]
            L.append(f"| {part} | {v:.2f} | " + " | ".join(
                f"{x[r]['reaching']} rows: {p(x[r]['median'])} / {x[r]['expected']:.1f}"
                for r in ("old", "a_same", "b_same")) + " |")  # fmt: skip
    L += ["", "## Card amendment: direct Sharpe of the implied portfolio "
          "(lead's clarification of R1)",
          "", "Rows: reaching / >=50% / median / expected passes. 'lower' = per row the lower of "
          "the mean-t and the direct-Sharpe power (the guard's reading).", "",
          "| set | IR | (a) direct | (b) direct | (a) lower | (b) lower |",
          "|---|---:|---|---|---|---|"]  # fmt: skip
    for part, a in out["aggregates"].items():
        for v in IR_TARGETS:
            x = a[str(v)]
            if "a_dir" not in x:
                continue
            L.append(f"| {part} | {v:.2f} | " + " | ".join(
                f"{x[c]['reaching']} / {x[c]['ge50']} / {p(x[c]['median'])} / "
                f"{x[c]['expected']:.1f}"
                for c in ("a_dir", "b_dir", "a_low", "b_low")) + " |")  # fmt: skip
    L += ["", "| gate | M | mean-t IR at r 1% | direct IR at r 1% | (a) direct 0.15 / 0.30 | "
          "(b) direct 0.15 / 0.30 | (a) lower 0.30 | (b) lower 0.30 |",
          "|" + "---|" * 8]  # fmt: skip
    for gid, r in out["rows"].items():
        if "dir_ir" not in r:
            continue
        fb = " (mean-t only: direct not reached)" if not math.isfinite(r["a_dir"]["0.3"]) else ""
        L.append(f"| {gid} | {r['M']} | {r['ir'][3]:.2f} | {r['dir_ir'][3]:.2f} | "
                 f"{p(r['a_dir']['0.15'])} / {p(r['a_dir']['0.3'])} | "
                 f"{p(r['b_dir']['0.15'])} / {p(r['b_dir']['0.3'])} | "
                 f"{p(r['a_low']['0.3'])}{fb} | {p(r['b_low']['0.3'])}{fb} |")  # fmt: skip
    L += ["", "## Rows", "",
          "| gate | src | rows | years | draws | null SD | size at 3.209 | c_own | IR at r 1% | "
          "old 0.15 / 0.30 | (a) 0.15 / 0.30 | (b) 0.15 / 0.30 | repro (3.19 at r 1% / 4%: "
          "new vs recorded) |", "|" + "---|" * 13]  # fmt: skip
    for gid, r in out["rows"].items():
        L.append(
            f"| {gid} | {r['src']} | {r['rows']:,} | {r['years']:.1f} | {r['n_draws']:,} | "
            f"{r['null_sd']:.2f} | {p(r['size_a'])} | {r['c_own']:.2f} | {r['ir'][3]:.2f} | "
            f"{p(r['old']['0.15'])} / {p(r['old']['0.3'])} | "
            f"{p(r['a']['0.15'])} / {p(r['a']['0.3'])} | {p(r['b']['0.15'])} / {p(r['b']['0.3'])}"
            f" | {p(r['repro'][0])} / {p(r['repro'][1])} vs {p(r['recorded'][0])} / "
            f"{p(r['recorded'][1])}{'' if r['repro_ok'] else ' FAILED'} |"
        )
    L += ["", "No years (no pooled figure, as in the old IR columns): "
          f"{', '.join(out['no_years'])}.",
          f"Refused by the code gate (snaps.p8_guard; no draws): "
          f"{', '.join(out['missing']) or 'none'}. Reproduction failed: "
          f"{', '.join(out['failed_repro']) or 'none'}.", ""]  # fmt: skip
    return "\n".join(L)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - CLI
    if argv[:1] == ["draws"]:
        draws(argv[1:])
    elif argv[:1] == ["direct"]:
        draws(argv[1:], direct=True)
    elif argv[:1] == ["report"]:
        report()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
