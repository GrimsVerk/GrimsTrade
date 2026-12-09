"""Lane per-market-ir-bonds (research/cards/per-market-ir-bonds.md): per-market-ir-1's per-market
information ratio (no cross-market breadth) for the bond readings (the J2 six and W74), and each
bond gate's scale ratio k against a one-market yearly forecast. Post hoc, descriptive.

The yardstick is per-market-ir-1's (`permarketir1.scales` / `breadth`, unchanged): c_g = RMS over
markets of the per-market IR scale / the pooled scale, B_g = 1 / c_g^2, each gate's IR map with
its years multiplied by B_g. Surrogate doses: the first 50 J2 joint draws (W74 through tally-5's
`w74_map` of W66's dose).

    uv run python -I research/lib/permarketirbonds.py scales   # -> cache per-market-ir-bonds/
    uv run python -I research/lib/permarketirbonds.py report   # -> results/per-market-ir-bonds.*

Cached files are untrusted downloads: run with `python -I`.
"""

from __future__ import annotations

import json
import math
import os
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "3")  # at most 3 BLAS threads (card), before numpy loads

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import permarketir1 as pm  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SIX = ("W63", "W66", "W70", "W76", "R76", "W78")
ADD = ("W74",)
PER_YEAR = 12  # every bond gate: monthly rows
LEVEL_OUTCOME = ("W74",)  # outcome a level, not a 12-month return: k not comparable (card)
N_SUR = 50
# pooled readings of tally-6 / tally-8 (Check P 1: B = 1 must give these, gap 0)
REF = {
    "bond J2 six": {"IR95": 0.401, "IR90": 0.352},
    "bond with W74": {"IR95": 0.380, "IR90": 0.338},
    "bond six, independent": {"IR95": 0.429},
}
R_REF = {"r95": 0.0173, "r90": 0.0137}  # bond J2 joint r yardstick (tally-6 / tally-8)


# ------------------------------------------------------------------ pure pieces


def bond_curves(mix: Mapping[str, np.ndarray], six: Sequence[str] = SIX,
                add: Sequence[str] = ADD) -> dict[str, np.ndarray]:  # fmt: skip
    """Fail curves over the IR grid as tally-5's `tallies` (bond part): the six's per-draw joint
    fail product, the additions times it independently, the six independent."""
    q = {n: 1 - m.mean(axis=1) for n, m in mix.items()}
    fj = np.ones_like(mix[six[0]])
    for n in six:
        fj = fj * (1 - mix[n])
    fb = fj.mean(axis=1)
    with_add = fb.copy()
    for n in add:
        if n in q:
            with_add = with_add * q[n]
    return {"bond J2 six": fb, "bond with W74": with_add,
            "bond six, independent": np.prod([q[n] for n in six], axis=0)}  # fmt: skip


def first_below(f: np.ndarray, level: float, grid: Sequence[float]) -> float:
    idx = np.flatnonzero(np.asarray(f) < level)
    return float(grid[idx[0]]) if len(idx) else math.inf


def k_ratio(c: float, ir1: float, r: float = pm.R_SHOW) -> float:
    """k = per-market IR at r / one-market sqrt(s_A) (identity horizon map: r_A = r)."""
    return c * ir1 / pm.ir_of_r(r)


def sur_breadth(cs: Iterable[float]) -> tuple[float, float]:
    """Mean c over surrogate draws and its B."""
    c = float(np.nanmean(list(cs)))
    return c, 1 / c**2


# ------------------------------------------------------------------ cache-dependent


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    p: Path = hc.cache() / "per-market-ir-bonds"
    p.mkdir(parents=True, exist_ok=True)
    return p


def bond_joint() -> Any:  # pragma: no cover - needs the cache
    import tally3 as t3
    import tally6 as t6

    t6.use(t6.NEW)  # tally-6's correct-side cache (as tally-7 to tally-9)
    ok = json.loads((t3.cache_dir() / "check-ok.json").read_text())
    return t3.BondJoint(tuple(n for n in t3.BOND if ok.get(n)))


def sources() -> dict[str, tuple[Any, Callable[[int], np.ndarray]]]:  # pragma: no cover
    """Gate -> (design, surrogate dose grid of J2 batch bi)."""
    import tally3 as t3
    import tally5 as t5

    jb = bond_joint()
    out: dict[str, tuple[Any, Callable[[int], np.ndarray]]] = {}
    for n in SIX:
        k = t3.DOSE_OF[n]
        out[n] = (jb.gates[n].design, lambda bi, k=k: jb.batch(bi, "J2")[k])
    w74 = t5.load_added("W74").design
    f = t5.w74_map(jb.gates["W66"].design, w74)
    out["W74"] = (w74, lambda bi: f(jb.batch(bi, "J2")["W66"]))
    return out


def gate_scales(d: Any, sur: Callable[[int], np.ndarray]) -> dict[str, Any]:  # pragma: no cover
    import gatenull5 as g5
    import panelpower1 as pp

    s = g5.sub(d.p, 0)
    q = s.q
    mk, p0 = d.p.mk[s.keep], s.p0
    x = g5.row_values(d.p, d.grid[:, :, None], 0)
    _, t_ref = g5.dk_t(d.p, 0, x)
    xt = (x - q @ (q.T @ x))[:, 0]
    yy = d.p.y[s.keep][:, None]
    yt = (yy - q @ (q.T @ yy))[:, 0]
    b = float((xt * yt).sum() / (xt * xt).sum())
    et = yt - xt * b
    out = pm.scales(xt, et, mk, p0, d.p.lags, PER_YEAR)
    out["t_real"] = float(t_ref[0])
    out["t_check"] = b * out["t_per_beta"]
    out["lags"] = int(d.p.lags)
    out["per_year"] = PER_YEAR
    out["n_markets"] = len(out["markets"])
    out["all_markets"] = pm.breadth(out["pool"], out["markets"], 0.0)
    out["weighted"] = pm.breadth(out["pool"], out["markets"], pm.MIN_YEARS, weighted=True)
    cs: list[float] = []
    bi = 0
    while len(cs) < N_SUR:
        ws = pp.row0(d, sur(bi))
        wt = ws - q @ (q.T @ ws)
        for j in range(wt.shape[1]):
            if len(cs) >= N_SUR:
                break
            w = wt[:, j]
            bj = float((w * yt).sum() / (w * w).sum())
            cs.append(pm.scales(w, yt - w * bj, mk, p0, d.p.lags, PER_YEAR)["c"])
        bi += 1
    out["sur_c"], out["sur_B"] = sur_breadth(cs)
    out["n_sur"] = len(cs)
    return out


def run_scales() -> dict[str, Any]:  # pragma: no cover - needs the cache
    f = cache_dir() / "scales.json"
    have: dict[str, Any] = json.loads(f.read_text()) if f.exists() else {}
    for n, (d, sur) in sources().items():
        if n in have:
            continue
        print(n, flush=True)
        have[n] = gate_scales(d, sur)
        f.write_text(json.dumps(have, default=float, indent=1))
    return have


INFO: dict[str, Any] = {}


def readings(bmul: Mapping[str, float]) -> dict[str, dict[str, float]]:  # pragma: no cover
    """tally-5 / tally-7's bond IR readings with each gate's years multiplied by bmul[name]."""
    import tally3 as t3
    import tally4 as t4
    import tally5 as t5
    import tally6 as t6

    t6.use(t6.NEW)
    t4js = json.loads((t3.RESULTS / "tally-4.json").read_text())
    okb = json.loads((t5.cache_dir() / "check-ok.json").read_text())
    add = [n for n in ADD if okb.get(n)]
    gs = {n: t5.load_tg(n, t4js) for n in (*SIX, *add)}
    nb = min(gs[n].t.shape[1] for n in SIX)
    mix: dict[str, np.ndarray] = {}
    years: dict[str, float] = {}
    ir1: dict[str, float] = {}
    for n, g in gs.items():
        nc = nb if n in SIX else g.t.shape[1]
        dl = t5.delta_scaled(g.t[:, :nc], g.rho["T4"][:nc])
        years[n] = g.years
        ir1[n] = float(np.interp(math.sqrt(pm.R_SHOW), np.sqrt(g.grid), dl) / math.sqrt(g.years))
        mix[n] = t4.mixed(g.passes[:, :nc], t4.ir_map(dl, g.grid, g.years * bmul.get(n, 1.0)))
    INFO.update(years=years, ir1=ir1, add=add)
    cv = bond_curves(mix, SIX, add)
    return {k: {"IR95": first_below(f, 0.05, t4.IR), "IR90": first_below(f, 0.10, t4.IR)}
            for k, f in cv.items()}  # fmt: skip


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    sc = json.loads((cache_dir() / "scales.json").read_text())
    js: dict[str, Any] = {"scales": sc, "min_years": pm.MIN_YEARS, "ref": REF, "r_ref": R_REF}
    # ---- check P
    base = readings({})
    yrs, ir1 = dict(INFO["years"]), dict(INFO["ir1"])
    gaps = {f"{k} / {lv}": abs(base[k][lv] - v) for k, d in REF.items() for lv, v in d.items()}
    tgap = {n: abs(abs(s["t_check"]) - abs(s["t_real"])) / max(abs(s["t_real"]), 1e-12)
            for n, s in sc.items()}  # fmt: skip
    ygap = {n: abs(s["years"] - yrs[n]) for n, s in sc.items()}
    ck = {"reading_gaps": gaps, "reading_gap": max(gaps.values()), "t_gaps": tgap,
          "t_gap": max(tgap.values()), "years_gap": ygap,
          "years_gap_max": max(ygap.values())}  # fmt: skip
    ck["ok"] = ck["reading_gap"] < 1e-12 and ck["t_gap"] < 1e-8 and ck["years_gap_max"] < 1e-9
    js["check"] = ck
    if not ck["ok"]:
        return f"check P failed: {json.dumps(ck, default=float)}\n", js
    # ---- per gate
    pg = {}
    for n, s in sc.items():
        pmr = s["c"] * ir1[n]
        pg[n] = {"N": s["n_markets"], "n_used": s["n_used"], "B": s["B"],
                 "B_over_N": s["B"] / s["n_used"], "IR_r1": ir1[n], "IRpm_r1": pmr,
                 "k": k_ratio(s["c"], ir1[n]), "level_outcome": n in LEVEL_OUTCOME,
                 "B_all": s["all_markets"]["B"], "B_weighted": s["weighted"]["B"],
                 "B_sur": s["sur_B"], "n_sur": s["n_sur"], "years": s["years"],
                 "lags": s["lags"], "t_real": s["t_real"],
                 "market_years": [m["years"] for m in s["markets"]]}  # fmt: skip
    js["per_gate"] = pg
    variants = {"main": {n: s["B"] for n, s in sc.items()},
                "all markets": {n: s["all_markets"]["B"] for n, s in sc.items()},
                "Y-weighted": {n: s["weighted"]["B"] for n, s in sc.items()},
                "surrogate": {n: s["sur_B"] for n, s in sc.items()}}  # fmt: skip
    rd = {"pooled": base}
    for k, bm in variants.items():
        rd[k] = readings(bm)
    js["readings"] = rd
    js["when"] = datetime.now(UTC).isoformat(timespec="seconds")
    return render(js), js


def render(js: Mapping[str, Any]) -> str:  # pragma: no cover - formatting only
    c = js["check"]
    out = [
        "# per-market-ir-bonds: results (generated by research/lib/permarketirbonds.py)\n",
        f"Generated {js['when']}. Card: research/cards/per-market-ir-bonds.md. Post hoc.\n",
        "## Check P\n",
        f"- readings with B = 1 against the pooled bond IR95 / IR90 (0.401 / 0.352, 0.380 / "
        f"0.338, independent 0.429): largest gap {c['reading_gap']:.3g}",
        f"- pooled A / sqrt(V) x beta against each gate's DK t: largest rel. gap {c['t_gap']:.3g}",
        f"- Y_g against the years tally-5's IR map uses: largest gap {c['years_gap_max']:.3g}",
        f"- **{'passes' if c['ok'] else 'FAILS'}**\n",
        "## Per gate (at r 1%; r_A = r, identity horizon map)\n",
        "| Gate | DK lags | years | markets (used) | B | B / N | IR pooled | IR per market | "
        "k = IR per market / sqrt(s_A) | B all markets | B Y-weighted | B surrogate |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for n, g in js["per_gate"].items():
        kk = f"{g['k']:.2f}" + (" (level outcome: not comparable)" if g["level_outcome"] else "")
        out.append(
            f"| {n} | {g['lags']} | {g['years']:.1f} | {g['N']} ({g['n_used']}) | {g['B']:.2f} | "
            f"{g['B_over_N']:.2f} | {g['IR_r1']:.3f} | {g['IRpm_r1']:.3f} | {kk} | "
            f"{g['B_all']:.2f} | {g['B_weighted']:.2f} | {g['B_sur']:.2f} |"
        )
    out += ["", "## Readings (IR95 / IR90; per-market columns with the r-equivalent of IR95)\n",
            "| Reading | pooled | **per market** | r-equivalent | all markets | Y-weighted | "
            "surrogate |", "|---|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    rd = js["readings"]
    for k in rd["main"]:
        pl = rd["pooled"][k]
        cells = [f"{pm.f3(pl['IR95'])} / {pm.f3(pl['IR90'])}",
                 f"**{pm.f3(rd['main'][k]['IR95'])}** / {pm.f3(rd['main'][k]['IR90'])}",
                 pm.fp(pm.r_eq(rd["main"][k]["IR95"]))]  # fmt: skip
        cells += [pm.f3(rd[v][k]["IR95"]) for v in ("all markets", "Y-weighted", "surrogate")]
        out.append(f"| {k} | " + " | ".join(cells) + " |")
    out += ["", f"Bond J2 joint r yardstick (one-year outcomes, identity map): r95 "
            f"{pm.fp(js['r_ref']['r95'])}, r90 {pm.fp(js['r_ref']['r90'])}.", ""]  # fmt: skip
    return "\n".join(out) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    what = argv[0] if argv else "report"
    if what == "scales":
        run_scales()
    elif what == "report":
        md, js = report()
        (RESULTS / "per-market-ir-bonds.md").write_text(md)
        (RESULTS / "per-market-ir-bonds.json").write_text(json.dumps(js, default=float, indent=1))
        print(md)
    else:
        raise SystemExit(f"unknown: {what}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
