"""Lane per-market-ir-1 (research/cards/per-market-ir-1.md): a per-market information ratio for
the equity IR readings (the gate's implied position in one market, no cross-market breadth), and
its like-for-like comparison with tally-9's one-market yearly r_A.

Per gate at k = 0, on the gate's own design: xt (dose residualised), et (outcome residualised on
the design and xt), a = xt et. Pooled IR scale A / sqrt(V Y), per market A_m / sqrt(V_m Y_m), with
the gate's own Bartlett lags; c_g = RMS over markets of the per-market scale / the pooled scale,
B_g = 1 / c_g^2. Under the PS plant at k = 0 the planted shift is beta A / sqrt(V), so the
per-market IR at r is c_g IR_g(r): each gate's IR map is tally-4's with Y_g replaced by Y_g B_g.

    uv run python -I research/lib/permarketir1.py scales   # -> cache per-market-ir-1/scales.json
    uv run python -I research/lib/permarketir1.py report   # -> results/per-market-ir-1.md / .json
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")  # at most 3 BLAS threads (card), before numpy loads

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))

RESULTS = Path(__file__).resolve().parents[1] / "results"
MIN_YEARS = 10.0
R_SHOW = 0.01
N_SUR = 50


# ------------------------------------------------------------------ pure pieces


def bartlett_lrv(g: np.ndarray, lags: int) -> float:
    """Bartlett long-run variance (sum, not mean) of a period series, as gatenull5.dk_t."""
    g = np.asarray(g, dtype=float)
    v = float((g * g).sum())
    for lag in range(1, lags + 1):
        if lag >= len(g):
            break
        v += 2 * (1 - lag / (lags + 1)) * float((g[lag:] * g[:-lag]).sum())
    return v


def period_sums(a: np.ndarray, p0: np.ndarray, n_p: int | None = None) -> np.ndarray:
    n = int(p0.max()) + 1 if n_p is None else n_p
    g = np.zeros(n)
    np.add.at(g, p0, a)
    return g


def scales(xt: np.ndarray, et: np.ndarray, mk: np.ndarray, p0: np.ndarray, lags: int,
           per_year: float, min_years: float = MIN_YEARS) -> dict[str, Any]:  # fmt: skip
    """Pooled and per-market IR scales (IR per unit planted beta) and c_g, B_g (card)."""
    a = xt * et
    g = period_sums(a, p0)
    big_a, v = float((xt * xt).sum()), bartlett_lrv(g, lags)
    y_pool = len(np.unique(p0)) / per_year
    pool = big_a / math.sqrt(v * y_pool)
    t = big_a / math.sqrt(v)
    per: list[dict[str, float]] = []
    for m in np.unique(mk):
        sel = mk == m
        pm = p0[sel]
        lo = int(pm.min())
        gm = period_sums(a[sel], pm - lo)
        am, vm = float((xt[sel] ** 2).sum()), bartlett_lrv(gm, lags)
        ym = len(np.unique(pm)) / per_year
        ir_m = am / math.sqrt(vm * ym) if vm > 0 else math.nan
        per.append({"market": int(m), "years": ym, "scale": ir_m, "rows": int(sel.sum())})
    return {"pool": pool, "t_per_beta": t, "years": y_pool, "markets": per,
            **breadth(pool, per, min_years)}  # fmt: skip


def breadth(pool: float, per: Sequence[Mapping[str, float]], min_years: float = MIN_YEARS,
            weighted: bool = False) -> dict[str, Any]:  # fmt: skip
    """c = RMS (or Y-weighted RMS) over markets with >= min_years of the per-market scale / the
    pooled scale; B = 1 / c^2."""
    use = [p for p in per if p["years"] >= min_years and math.isfinite(p["scale"])]
    if not use:
        return {"c": math.nan, "B": math.nan, "n_used": 0, "n_left_out": len(per)}
    s2 = np.array([p["scale"] ** 2 for p in use])
    w = np.array([p["years"] for p in use]) if weighted else np.ones(len(use))
    c = math.sqrt(float((w * s2).sum() / w.sum())) / pool
    return {"c": c, "B": 1 / c**2, "n_used": len(use), "n_left_out": len(per) - len(use)}


def r_eq(ir: float) -> float:
    """r-equivalent of a one-market annual IR: IR = sqrt(s), s = r / (1 - r)."""
    return ir * ir / (1 + ir * ir) if math.isfinite(ir) else math.inf


def ir_of_r(r: float) -> float:
    return math.sqrt(r / (1 - r))


# ------------------------------------------------------------------ cache-dependent


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    p: Path = hc.cache() / "per-market-ir-1"
    p.mkdir(parents=True, exist_ok=True)
    return p


def per_year(name: str) -> int:  # pragma: no cover - needs the modules
    import tally5 as t5
    import tally7 as t7
    import tally8 as t8

    tab = {**t5.PER_YEAR, **t7.PER_YEAR, **t8.PER_YEAR, "W125": 1}
    return int(tab[name])


def load_design(name: str) -> Any:  # pragma: no cover - needs the cache
    import tally1 as t1
    import tally2 as t2
    import tally3 as t3
    import tally5 as t5
    import tally7 as t7
    import tally8 as t8
    import tally9 as t9

    if name in (*t2.JOINT, *t2.OUTSIDE):
        return t1.load(name)
    if name in t3.EQUITY:
        return t3.load(name).design
    if name in t5.ADDED:
        return t5.load_added(name).design
    if name in t7.NEW:
        return t7.load_new(name).design
    if name == t9.NAME:
        return t9.load_w125().design
    return t8.load_new(name).design


def gate_list() -> list[str]:  # pragma: no cover - needs the cache
    import tally2 as t2
    import tally3 as t3
    import tally5 as t5
    import tally9 as t9

    okb = json.loads((t5.cache_dir() / "check-ok.json").read_text())
    add = [n for n in t5.ADD_EQ if okb.get(n)]
    return [*t2.JOINT, *t2.OUTSIDE, *t3.EQUITY, *add, "W115", "R106b", *t9.NEW8, t9.NAME]


def gate_scales(name: str, sur: bool = True) -> dict[str, Any]:  # pragma: no cover
    import gatenull5 as g5
    import panelpower1 as pp

    d = load_design(name)
    s = g5.sub(d.p, 0)
    q = s.q
    mk, p0 = d.p.mk[s.keep], s.p0
    x = g5.row_values(d.p, d.grid[:, :, None], 0)
    b_ref, t_ref = g5.dk_t(d.p, 0, x)
    xt = (x - q @ (q.T @ x))[:, 0]
    yy = d.p.y[s.keep][:, None]
    yt = (yy - q @ (q.T @ yy))[:, 0]
    b = float((xt * yt).sum() / (xt * xt).sum())
    et = yt - xt * b
    py = per_year(name)
    out = scales(xt, et, mk, p0, d.p.lags, py)
    out["t_real"] = float(t_ref[0])
    out["t_check"] = b * out["t_per_beta"]
    out["lags"] = int(d.p.lags)
    out["per_year"] = py
    out["n_markets"] = len(out["markets"])
    out["all_markets"] = breadth(out["pool"], out["markets"], 0.0)
    out["weighted"] = breadth(out["pool"], out["markets"], MIN_YEARS, weighted=True)
    if sur:
        try:
            cs = []
            for dz in pp.outer_batches(d, "PS", N_SUR):
                ws = pp.row0(d, dz)
                wt = ws - q @ (q.T @ ws)
                for j in range(wt.shape[1]):
                    w = wt[:, j]
                    bj = float((w * yt).sum() / (w * w).sum())
                    cs.append(scales(w, yt - w * bj, mk, p0, d.p.lags, py)["c"])
            out["sur_c"] = float(np.nanmean(cs))
            out["sur_B"] = 1 / out["sur_c"] ** 2
            out["n_sur"] = len(cs)
        except Exception as exc:  # noqa: BLE001 - named in the record, does not decide
            out["sur_error"] = f"{type(exc).__name__}: {exc}"[:200]
    return out


def run_scales(names: Sequence[str] | None = None) -> dict[str, Any]:  # pragma: no cover
    f = cache_dir() / "scales.json"
    have: dict[str, Any] = json.loads(f.read_text()) if f.exists() else {}
    for n in names or gate_list():
        if n in have:
            continue
        print(n, flush=True)
        have[n] = gate_scales(n)
        f.write_text(json.dumps(have, default=float, indent=1))
    return have


# ------------------------------------------------------------------ readings


def ir_mixes_scaled(
    newp: Mapping[str, Any], bmul: Mapping[str, float]
) -> tuple[dict[str, np.ndarray], list[str]]:  # pragma: no cover
    """tally7_report.ir_mixes with each gate's years multiplied by bmul[name] (default 1)."""
    import tally2 as t2
    import tally3 as t3
    import tally4 as t4
    import tally5 as t5
    import tally6 as t6

    t6.use(t6.NEW)
    t4js = json.loads((t3.RESULTS / "tally-4.json").read_text())
    okb = json.loads((t5.cache_dir() / "check-ok.json").read_text())
    added = [n for n in t5.ADDED if okb.get(n)]
    gs = {n: t5.load_tg(n, t4js) for n in (*t5.EQ11, *t5.BOND6, *added)}
    n5 = min(gs[n].t.shape[1] for n in t4.FIVE)
    nb = min(gs[n].t.shape[1] for n in t5.BOND6)
    mix: dict[str, np.ndarray] = {}
    years: dict[str, float] = {}
    ir1: dict[str, float] = {}
    for n, g in gs.items():
        nc = n5 if n in t4.FIVE else nb if n in t5.BOND6 else g.t.shape[1]
        dl = t5.delta_scaled(g.t[:, :nc], g.rho["T4"][:nc])
        years[n] = g.years
        ir1[n] = float(np.interp(math.sqrt(R_SHOW), np.sqrt(g.grid), dl) / math.sqrt(g.years))
        mix[n] = t4.mixed(g.passes[:, :nc], t4.ir_map(dl, g.grid, g.years * bmul.get(n, 1.0)))
    for n, v in newp.items():
        t = v["z"]["t"]
        dl = t5.delta_scaled(t, np.ones(t.shape[1]))
        years[n] = v["years"]
        ir1[n] = float(np.interp(math.sqrt(R_SHOW), np.sqrt(t2.R2), dl) / math.sqrt(v["years"]))
        mix[n] = t4.mixed(v["passes"], t4.ir_map(dl, t2.R2, v["years"] * bmul.get(n, 1.0)))
    MIX_INFO.update(years=years, ir1=ir1)
    return mix, added


MIX_INFO: dict[str, Any] = {}


def ir_q(mx: Mapping[str, np.ndarray]) -> dict[str, np.ndarray]:  # pragma: no cover
    import tally4 as t4

    q = {n: 1 - v.mean(axis=1) for n, v in mx.items()}
    q["F5"] = t4.fail_joint([mx[n] for n in t4.FIVE]).mean(axis=1)
    return q


def readings(bmul: Mapping[str, float]) -> dict[str, dict[str, float]]:  # pragma: no cover
    """tally-9's IR readings (W125 in, cross-calendar E) with per-gate year multipliers."""
    import tally5 as t5
    import tally7_report as r7
    import tally8_report as r8
    import tally9 as t9
    import tally9_report as r9

    ce_new = json.loads((t9.cache_dir() / "check-E.json").read_text())
    bd = r9.bound_of(r9.ce8()) + r9.bound_of(ce_new)
    newp = {**r7.new_passes(), **r8.new_passes8(), "W125": r9.w125_passes()}
    mix, add_t5 = ir_mixes_scaled(newp, bmul)
    add_eq = [n for n in t5.ADD_EQ if n in add_t5]
    new9 = [*t9.NEW8, "W125"]
    cv = r9.curves(r9.ir_bases(add_eq, new9), ir_q(mix), new9, bd)
    return {k: r7.ir_of(v) for k, v in cv.items()}


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    import tally9 as t9
    import tally9_report as r9

    sc = json.loads((cache_dir() / "scales.json").read_text())
    js9 = json.loads((RESULTS / "tally-9.json").read_text())
    ref9 = {r["name"]: r["+ W125, cross-calendar E"] for r in js9["readings"] if r["ir"]}
    hm_ref = {r["name"]: r["horizon-matched"] for r in js9["readings"]}
    hj = json.loads((t9.cache_dir() / "hmap.json").read_text())
    hm = r9.hm_objects(hj)
    js: dict[str, Any] = {"scales": sc, "min_years": MIN_YEARS}
    # ---- check P
    base = readings({})
    yrs, ir1 = dict(MIX_INFO["years"]), dict(MIX_INFO["ir1"])
    gaps = {}
    for k, v in base.items():
        for lv in ("IR95", "IR90"):
            gaps[f"{k} / {lv}"] = abs(v[lv] - ref9[f"{k} / {lv}"])
    tgap = {n: abs(abs(s["t_check"]) - abs(s["t_real"])) / max(abs(s["t_real"]), 1e-12)
            for n, s in sc.items()}  # fmt: skip
    ygap = {n: abs(s["years"] - yrs[n]) for n, s in sc.items()}
    js["check"] = {
        "reading_gap": max(gaps.values()),
        "t_gap": max(tgap.values()),
        "t_gaps": tgap,
        "years_gap": ygap,
        "years_gap_max": max(ygap.values()),
    }
    js["check"]["ok"] = (js["check"]["reading_gap"] == 0 and js["check"]["t_gap"] < 1e-8
                         and js["check"]["years_gap_max"] < 1e-9)  # fmt: skip
    if not js["check"]["ok"]:
        return f"check P failed: {json.dumps(js['check'], default=float)}\n", js
    # ---- per gate
    pg = {}
    for n, s in sc.items():
        ra = float(hm[n].r_a(R_SHOW)) if n in hm else R_SHOW
        pm = s["c"] * ir1[n]
        pg[n] = {"N": s["n_markets"], "n_used": s["n_used"], "B": s["B"], "B_over_N":
                 s["B"] / s["n_used"], "IR_r1": ir1[n], "IRpm_r1": pm, "rA_r1": ra,
                 "k": pm / ir_of_r(ra), "B_all": s["all_markets"]["B"],
                 "B_weighted": s["weighted"]["B"], "B_sur": s.get("sur_B", math.nan),
                 "sur_error": s.get("sur_error", ""), "years": s["years"],
                 "per_year": s["per_year"], "lags": s["lags"]}  # fmt: skip
    js["per_gate"] = pg
    # ---- readings on the per-market scale
    variants = {"main": {n: s["B"] for n, s in sc.items()},
                "all markets": {n: s["all_markets"]["B"] for n, s in sc.items()},
                "Y-weighted": {n: s["weighted"]["B"] for n, s in sc.items()},
                "surrogate": {n: s.get("sur_B", s["B"]) for n, s in sc.items()}}  # fmt: skip
    rd = {"pooled (tally-9)": base}
    for k, bm in variants.items():
        rd[k] = readings(bm)
    js["readings"] = rd
    js["tally9_hm"] = {k: hm_ref.get(k) for k in ("without W41 / r95", "without W41 / r90",
                                                   "main / r95", "main / r90")}  # fmt: skip
    js["tally9_links_ignored"] = {r["name"]: r["HM + W125, tally-8 E"] for r in js9["readings"]
                                  if r["name"] in ("without W41 / r95", "main / r95")}  # fmt: skip
    js["when"] = datetime.now(UTC).isoformat(timespec="seconds")
    return render(js), js


def f3(x: float) -> str:
    return "not reached" if not math.isfinite(x) else f"{x:.3f}"


def fp(x: float) -> str:
    return "not reached" if not math.isfinite(x) else f"{100 * x:.2f}%"


def render(js: Mapping[str, Any]) -> str:  # pragma: no cover - formatting only
    c = js["check"]
    out = [
        "# per-market-ir-1: results (generated by research/lib/permarketir1.py)\n",
        f"Generated {js['when']}. Card: research/cards/per-market-ir-1.md. Post hoc.\n",
        "## Check P\n",
        f"- readings with B = 1 against tally-9's IR95 / IR90: largest gap {c['reading_gap']:.3g}",
        f"- pooled A / sqrt(V) x beta against each gate's DK t: largest rel. gap {c['t_gap']:.3g}",
        f"- Y_g against the years tally-9's IR map used: largest gap {c['years_gap_max']:.3g}",
        f"- **{'passes' if c['ok'] else 'FAILS'}**\n",
        "## Per gate (at r 1%)\n",
        "| Gate | periods a year | DK lags | years | markets (used) | B | B / N | IR pooled | "
        "IR per market | r_A | k = IR per market / sqrt(s_A) | B all markets | B Y-weighted | "
        "B surrogate |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for n, g in js["per_gate"].items():
        out.append(
            f"| {n} | {g['per_year']} | {g['lags']} | {g['years']:.1f} | "
            f"{g['N']} ({g['n_used']}) | "
            f"{g['B']:.2f} | {g['B_over_N']:.2f} | {g['IR_r1']:.3f} | {g['IRpm_r1']:.3f} | "
            f"{100 * g['rA_r1']:.2f}% | {g['k']:.2f} | {g['B_all']:.2f} | {g['B_weighted']:.2f} | "
            f"{g['B_sur']:.2f} |"
        )
    out += ["", "## Readings (IR95 / IR90; per-market columns with the r-equivalent of IR95)\n",
            "| Reading | pooled (tally-9) | **per market** | r-equivalent | all markets | "
            "Y-weighted | surrogate |", "|---|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    rd = js["readings"]
    for k in rd["main"]:
        pl = rd["pooled (tally-9)"][k]
        cells = [f"{f3(pl['IR95'])} / {f3(pl['IR90'])}",
                 f"**{f3(rd['main'][k]['IR95'])}** / {f3(rd['main'][k]['IR90'])}",
                 fp(r_eq(rd["main"][k]["IR95"]))]  # fmt: skip
        cells += [f"{f3(rd[v][k]['IR95'])}" for v in ("all markets", "Y-weighted", "surrogate")]
        out.append(f"| {k} | " + " | ".join(cells) + " |")
    out += ["", "tally-9 horizon-matched common r (for comparison): "
            + ", ".join(f"{k} {fp(v)}" for k, v in js["tally9_hm"].items() if v is not None)
            + "; with the cross-calendar links ignored: "
            + ", ".join(f"{k} {fp(v)}" for k, v in js["tally9_links_ignored"].items()),
            ""]  # fmt: skip
    return "\n".join(out) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    what = argv[0] if argv else "report"
    if what == "scales":
        run_scales(argv[1:] or None)
    elif what == "report":
        md, js = report()
        (RESULTS / "per-market-ir-1.md").write_text(md)
        (RESULTS / "per-market-ir-1.json").write_text(json.dumps(js, default=float, indent=1))
        print(md)
    else:
        raise SystemExit(f"unknown: {what}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
