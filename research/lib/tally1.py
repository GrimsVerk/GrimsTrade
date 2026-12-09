"""Lane tally-1: evidence tally across the failed panel gates under a common-effect alternative
(research/cards/tally-1.md; card pushed before this script's first run).

Per design i of the set G (W38, W39, W53, W54, W55, W56, W57, W59) p_i(r) is the pass rate of
the full adopted panel rule (d) in panel-power-1's PS cell (planted lag-0 slope of partial R^2 r
on shared-phase surrogates of the gate's own dose, the real outcome as noise). W39, W53, W55,
W56: panel-power-1's cached draws, reused. W38, W54, W57, W59: new PS runs with
`panelpower1.batch_stats` unchanged, on the earlier lanes' S seed streams (r = 0 reproduces
their stored S t). F(r) = P(every gate fails | common r) under the card's readings.

Descriptive only: nothing re-scored, no verdict or count change. Cached files are untrusted
downloads: run with `python -I`.

    uv run python -I research/lib/tally1.py check            # reproduction (before any draw)
    uv run python -I research/lib/tally1.py run W54          # PS draws -> cache (checkpointed)
    uv run python -I research/lib/tally1.py report           # -> results/tally-1.md / .json

Pure functions are tested offline in tests/test_tally1.py.
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import panelpower1 as pp  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 3621
DESIGNS = ("W38", "W39", "W53", "W54", "W55", "W56", "W57", "W59")
CACHED = ("W39", "W53", "W55", "W56")  # panel-power-1's stored PS draws
NEW = ("W38", "W54", "W57", "W59")
RANK_NEED = {"W57": 1}  # shifted rank needed (of 21); every other design 2
CLUSTERS = {"P": ("W53", "W54", "W55", "W56", "W57", "W59"), "J": ("W38", "W39")}
OWN_RULE = {"W38": "b", "W39": "b"}  # own pre-#284 rule; the others (c)
OWN_PASS = ("W53",)  # passed its own rule ("both"), killed by R53
R_GRID = pp.R_GRID
R_FINE = tuple(round(0.0001 * i, 4) for i in range(401))  # 0 .. 4% by 0.01%
SHOW_R = (0.0, 0.005, 0.01, 0.02)
LEVELS = (0.10, 0.05)
N_BOOT = 2000
LEAK = pp.LEAK


# ------------------------------------------------------------------ pure pieces


def need(name: str) -> int:
    return RANK_NEED.get(name, 2)


def rule_pass(z: Mapping[str, np.ndarray], rule: str, rank_need: int) -> np.ndarray:
    """Booleans per (r, draw): (b) t + shifted rank, (c) + IAAFT rank, (d) + S kill; the shifted
    rank need is the design's own (panelpower1.rules with RANK_NEED per design)."""
    tt = (z["b"] < 0) & (z["t"] <= -2.0)
    sh = z["rS"] <= rank_need
    if rule == "b":
        out: np.ndarray = tt & sh
        return out
    ia = (z["rI"] >= 1) & (z["rI"] <= 2)
    if rule == "c":
        out = tt & sh & ia
        return out
    if rule == "d":
        sk = np.abs(z["t"]) > np.where(np.isnan(z["s95"]), np.inf, z["s95"])
        out = tt & sh & ia & sk
        return out
    raise ValueError(rule)


def on_fine(rates: Sequence[float], grid: Sequence[float] = R_GRID,
            fine: Sequence[float] = R_FINE) -> np.ndarray:  # fmt: skip
    """Rates (0..1) on the fine r grid, linear in sqrt(r) between grid points."""
    out: np.ndarray = np.interp(np.sqrt(fine), np.sqrt(grid), np.asarray(rates, dtype=float))
    return out


def all_fail(p: np.ndarray) -> np.ndarray:
    """p (n_gates, R): P(every gate fails), independent gates."""
    out: np.ndarray = np.prod(1.0 - p, axis=0)
    return out


def cluster_bound(p: np.ndarray, groups: Sequence[Sequence[int]]) -> np.ndarray:
    """Frechet upper bound within each cluster (min of 1 - p), independent across clusters."""
    out = np.ones(p.shape[1])
    for g in groups:
        out = out * np.min(1.0 - p[list(g)], axis=0)
    return out


def no_assumption(p: np.ndarray) -> np.ndarray:
    out: np.ndarray = np.min(1.0 - p, axis=0)
    return out


def at_most(p: np.ndarray, k: int) -> np.ndarray:
    """Poisson-binomial P(at most k passes) per column of p (n_gates, R)."""
    dist = np.zeros((k + 2, p.shape[1]))
    dist[0] = 1.0
    for pi in p:
        new = dist * (1 - pi)
        new[1:] += dist[:-1] * pi
        dist = new
    out: np.ndarray = dist[: k + 1].sum(axis=0)
    return out


def first_below(f: np.ndarray, level: float, fine: Sequence[float] = R_FINE) -> float:
    """Smallest r on the fine grid with f(r) < level (inf if never); f is not assumed monotone,
    so the first crossing is reported."""
    idx = np.flatnonzero(f < level)
    return float(fine[idx[0]]) if len(idx) else math.inf


def max_real(p_r: np.ndarray, p_0: np.ndarray, level: float) -> int:
    """Largest m such that the m gates with the lowest power p_r carrying the effect and the rest
    null (p_0) leave the all-fail run a probability >= level (independent)."""
    order = np.argsort(p_r, kind="stable")
    best = -1
    for m in range(len(p_r) + 1):
        eff = order[:m]
        rest = order[m:]
        prob = float(np.prod(1 - p_r[eff]) * np.prod(1 - p_0[rest]))
        if prob >= level:
            best = m
    return best


def n_eff(corr: np.ndarray) -> float:
    """sum(lambda)^2 / sum(lambda^2) of a correlation matrix."""
    lam = np.linalg.eigvalsh(corr)
    return float(lam.sum() ** 2 / (lam * lam).sum())


def pair_corr(a: np.ndarray, b: np.ndarray) -> tuple[float, int]:
    """Pooled correlation of two (G, M) grids on cells defined in both, each market's values
    demeaned over the common cells (NaN = undefined)."""
    num = sa = sb = 0.0
    n = 0
    for j in range(a.shape[1]):
        ok = ~np.isnan(a[:, j]) & ~np.isnan(b[:, j])
        if ok.sum() < 2:
            continue
        x = a[ok, j] - a[ok, j].mean()
        y = b[ok, j] - b[ok, j].mean()
        num += float(x @ y)
        sa += float(x @ x)
        sb += float(y @ y)
        n += int(ok.sum())
    return (num / math.sqrt(sa * sb) if sa > 0 and sb > 0 else math.nan), n


# ------------------------------------------------------------------ the designs (need the cache)


def load(name: str) -> pp.Design:  # pragma: no cover - needs the cache
    """panelpower1.load for W39 / W53 / W55 / W56; W54 / W57 / W59 from paneldksize1 with each
    gate's own shifts; W38 from dksmallt1.load_design with panel-snull-2's shifts and S stream."""
    import hhcredit1 as hc
    import paneldksize1 as pdk
    import panelsnull2 as ps2

    if name in CACHED:
        return pp.load(name)
    if name == "W38":
        import dksmallt1 as dks

        dd = dks.load_design("W38")
        g = ps2.load_gate("W38")
        d = pp.Design(name, dd.p, dd.grid, False, tuple(g.shifts), list(dd.s_seed), dd.s_file,
                      [SEED, 38, 4], None)  # fmt: skip
    else:
        gp = pdk.load_gate(name)
        gi = pdk.GATES.index(name)
        cd = hc.cache() / "panel-dk-size-1"
        d = pp.Design(name, gp.p, gp.grid, True, tuple(gp.shifts), [pdk.SEED, gi, 1],
                      cd / f"{name}-S.npz", [pdk.SEED, gi, 4], cd / f"{name}-SI.npz")  # fmt: skip
    d.real_t = float(g5.dk_t(d.p, 0, pp.row0(d, d.grid[:, :, None]))[1][0])
    return d


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-1"
    c.mkdir(parents=True, exist_ok=True)
    return c


def check() -> str:  # pragma: no cover - needs the cache
    """Before any draw: real t, shifts, and r = 0 t of the first 1,000 PS draws = stored S t."""
    lines = [
        f"# tally-1: reproduction (before any draw), {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "| Design | rows | DK lags | real t (vectorised) | shifts (rank need) | first 1,000 S t = "
        "stored (max abs diff) | passes |",
        "|---|---:|---:|---:|---|---:|---|",
    ]
    ok_all = True
    for name in NEW:
        d = load(name)
        dz = np.concatenate(pp.outer_batches(d, "PS", 1000), axis=2)
        st = pp.dk_lin(d.p, 0, pp.row0(d, dz), pp.row0(d, dz)).t(0.0)
        sd = float(np.max(np.abs(st - np.load(p8_guard(d.s_file))["t"][:1000])))
        ok = sd < 1e-8 and (name != "W38" or abs(d.real_t + 1.875289) < 1e-6)
        ok_all &= ok
        lines.append(
            f"| {name} | {len(d.p.y):,} | {d.p.lags} | {d.real_t:+.6f} | {len(d.shifts)} "
            f"(k {min(d.shifts)}..{max(d.shifts)}; {need(name)} of {len(d.shifts) + 1}) | "
            f"{sd:.1e} | **{'yes' if ok else 'NO'}** |"
        )
    lines += ["", f"All pass: **{'yes' if ok_all else 'NO'}**."]
    return "\n".join(lines) + "\n"


def run(name: str, n: int = 1000) -> None:  # pragma: no cover - needs the cache
    """panelpower1.run for a new design (own seeds for the IAAFT and nested S streams)."""
    d = load(name)
    gi = DESIGNS.index(name)
    sy = pp.sd_y(d)
    xr = pp.row0(d, d.grid[:, :, None])[:, 0]
    out = cache_dir()
    t0 = time.time()
    for bi, dz in enumerate(pp.outer_batches(d, "PS", n)):
        f = out / f"{name}-PS-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in R_GRID])
        rng_i = np.random.default_rng([SEED, gi, 1, bi, 1])
        rng_s = np.random.default_rng([SEED, gi, 1, bi, 2])
        z = pp.batch_stats(d, dz, betas, rng_i, rng_s, pp.N_IN)
        corr = np.array([np.corrcoef(w0[:, j], xr)[0, 1] for j in range(w0.shape[1])])
        np.savez(f, betas=betas, sd_w=sw, corr=corr, **z)
        print(f"{name} PS batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_cell(name: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    if name in CACHED:
        return pp.load_cell(name, "PS")
    fs = sorted(cache_dir().glob(f"{name}-PS-[0-9][0-9][0-9].npz"))
    zs = [np.load(p8_guard(f)) for f in fs]
    out = {}
    for k in zs[0].files:
        ax = 0 if zs[0][k].ndim == 1 else 1
        out[k] = np.concatenate([z[k] for z in zs], axis=ax)
    return out


# ------------------------------------------------------------------ the tally


def passes(
    cells: Mapping[str, Mapping[str, np.ndarray]], own: bool = False
) -> dict[str, np.ndarray]:
    """Per design: booleans (R, draws) of rule (d), or of the gate's own rule."""
    return {
        n: rule_pass(z, OWN_RULE.get(n, "c") if own else "d", need(n)) for n, z in cells.items()
    }


def tally(pb: Mapping[str, np.ndarray], masks: Mapping[str, np.ndarray] | None = None
          ) -> dict[str, Any]:  # fmt: skip
    """All readings from per-design pass booleans (R, draws)."""
    names = list(pb)
    rates = np.array(
        [pb[n][:, masks[n]].mean(axis=1) if masks else pb[n].mean(axis=1) for n in names]
    )
    fine = np.vstack([on_fine(r) for r in rates])
    groups = [[names.index(n) for n in CLUSTERS[c] if n in names] for c in CLUSTERS]
    f_ind = all_fail(fine)
    f_cl = cluster_bound(fine, groups)
    f_na = no_assumption(fine)
    out: dict[str, Any] = {"names": names, "rates": rates, "fine": fine,
                           "F": f_ind, "Fc": f_cl, "Fna": f_na}  # fmt: skip
    for key, f in (("ind", f_ind), ("cl", f_cl), ("na", f_na)):
        for lv in LEVELS:
            out[f"r_{key}_{int(100 * (1 - lv))}"] = first_below(f, lv)
    return out


def boot(pb: Mapping[str, np.ndarray], own_k: int | None = None) -> dict[str, list[float]]:
    """S3: resample each design's draws; 5 / 50 / 95% of r90 and r95 (main, cluster)."""
    rng = np.random.default_rng([SEED, 99])
    names = list(pb)
    groups = [[names.index(n) for n in CLUSTERS[c] if n in names] for c in CLUSTERS]
    res: dict[str, list[float]] = {"ind_90": [], "ind_95": [], "cl_90": [], "cl_95": []}
    for _ in range(N_BOOT):
        rates = []
        for n in names:
            m = pb[n].shape[1]
            idx = rng.integers(0, m, m)
            rates.append(pb[n][:, idx].mean(axis=1))
        fine = np.vstack([on_fine(r) for r in rates])
        f_i = all_fail(fine) if own_k is None else at_most(fine, own_k)
        f_c = cluster_bound(fine, groups)
        for lv, tag in ((0.10, "90"), (0.05, "95")):
            res[f"ind_{tag}"].append(first_below(f_i, lv))
            res[f"cl_{tag}"].append(first_below(f_c, lv))
    return {k: [float(np.quantile(v, q)) for q in (0.05, 0.5, 0.95)] for k, v in res.items()}


def dose_corr() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Reading 4: pairwise pooled correlation of the real quarterly doses in cluster P (W57 is
    annual: no common cells with the quarterly grids)."""
    import paneldksize1 as pdk

    names = ("W53", "W54", "W55", "W56", "W59")
    grids = {}
    for n in names:
        gp = pdk.load_gate(n)
        grids[n] = (gp.p.markets, gp.p.q0, gp.grid)
    mk = sorted({m for v in grids.values() for m in v[0]})
    q0 = min(v[1] for v in grids.values())
    q1 = max(v[1] + v[2].shape[0] for v in grids.values())
    full = {}
    for n, (ms, a, g) in grids.items():
        z = np.full((q1 - q0, len(mk)), np.nan)
        for j, m in enumerate(ms):
            z[a - q0 : a - q0 + g.shape[0], mk.index(m)] = g[:, j]
        full[n] = z
    c = np.eye(len(names))
    cells = np.zeros((len(names), len(names)), dtype=int)
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            if i < j:
                r, nn = pair_corr(full[a], full[b])
                c[i, j] = c[j, i] = r
                cells[i, j] = cells[j, i] = nn
    return {"names": list(names), "corr": c.tolist(), "cells": cells.tolist(), "n_eff": n_eff(c)}


def fmt_r(r: float) -> str:
    return "> 4%" if math.isinf(r) else f"{100 * r:.2f}%"


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    cells = {n: load_cell(n) for n in DESIGNS}
    pd_ = passes(cells)
    po = passes(cells, own=True)
    main = tally(pd_)
    own = tally(po)
    masks = {n: np.abs(z["corr"]) < LEAK for n, z in cells.items()}
    lf = tally(pd_, masks)
    ri = [R_FINE.index(r) for r in SHOW_R]
    names = main["names"]
    j: dict[str, Any] = {"designs": names, "r_grid": list(R_GRID)}
    L = [
        f"# tally-1: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "Card `research/cards/tally-1.md`. Rates in % of 1,000 PS draws per design "
        "(panel-power-1's "
        "planted lag-0 slope, partial R^2 r). Rule (d) = the full adopted panel rule with each "
        "design's own shifted rank need. F(r) = P(all eight fail given a common r).",
        "",
        "## Power per design, rule (d) (and own rule)",
        "",
        "| Design | cluster | n draws | "
        + " | ".join(f"r {100 * r:g}%" for r in R_GRID)
        + " | own rule at r 0 / 1% | leak-free n | leak-free (d) at 1% |",
        "|---|---|---:|" + "---:|" * len(R_GRID) + "---|---:|---:|",
    ]
    i1 = list(R_GRID).index(0.01)
    for i, n in enumerate(names):
        cl = next(c for c, v in CLUSTERS.items() if n in v)
        L.append(
            f"| {n} | {cl} | {pd_[n].shape[1]} | "
            + " | ".join(f"{100 * x:.1f}" for x in main["rates"][i])
            + f" | ({OWN_RULE.get(n, 'c')}) {100 * own['rates'][i][0]:.1f} / "
            f"{100 * own['rates'][i][i1]:.1f} | {int(masks[n].sum())} | "
            f"{100 * lf['rates'][i][i1]:.1f} |"
        )
    j["rates_d"] = main["rates"].tolist()
    j["rates_own"] = own["rates"].tolist()
    j["rates_leakfree_d"] = lf["rates"].tolist()

    # main and bounds
    own_f = at_most(own["fine"], len(OWN_PASS))
    s2 = at_most(main["fine"], 1)
    L += ["", "## F(r): probability of the observed run", "",
          "| Reading | " + " | ".join(f"r {100 * r:g}%" for r in SHOW_R)
          + " | LR at 0.5 / 1 / 2% (vs r 0) | r90 | r95 |",
          "|---|" + "---:|" * len(SHOW_R) + "---|---:|---:|"]  # fmt: skip
    rows = [
        ("1 main, independent: all fail (d)", main["F"]),
        ("2 cluster bound (P, J)", main["Fc"]),
        ("3 no assumption (min)", main["Fna"]),
        ("S1 own rules: at most 1 pass (W53 passed)", own_f),
        ("S2 rule (d), W73 as a pass: at most 1 pass in G", s2),
        ("S4 leak-free draws, independent", lf["F"]),
        ("S4 leak-free draws, cluster bound", lf["Fc"]),
    ]
    j["readings"] = {}
    for lab, f in rows:
        lr = " / ".join(f"{f[R_FINE.index(r)] / f[0]:.3f}" for r in SHOW_R[1:])
        r90, r95 = first_below(f, 0.10), first_below(f, 0.05)
        L.append(
            f"| {lab} | "
            + " | ".join(f"{f[k]:.4f}" for k in ri)
            + f" | {lr} | {fmt_r(r90)} | {fmt_r(r95)} |"
        )
        j["readings"][lab] = {"F": [float(f[k]) for k in ri], "r90": r90, "r95": r95}

    # S3 bootstrap
    b_main = boot(pd_)
    b_own = boot(po, own_k=len(OWN_PASS))
    L += ["", "## S3: Monte Carlo error (2,000 bootstrap resamples of the draws; 5 / 50 / 95%)", "",
          "| Reading | r90 | r95 |", "|---|---|---|"]  # fmt: skip
    for lab, b, kk in (("main, independent", b_main, "ind"), ("cluster bound", b_main, "cl"),
                       ("S1 own rules (at most 1)", b_own, "ind")):  # fmt: skip
        L.append(
            f"| {lab} | "
            + " / ".join(fmt_r(x) for x in b[f"{kk}_90"])
            + " | "
            + " / ".join(fmt_r(x) for x in b[f"{kk}_95"])
            + " |"
        )
    j["boot_main"], j["boot_own"] = b_main, b_own

    # reading 5
    L += ["", "## Reading 5: how many of the eight could carry r (rest null), independent", "",
          "| r | largest m with P(all fail) >= 10% | >= 5% | the m lowest-power designs |",
          "|---|---:|---:|---|"]  # fmt: skip
    j["reading5"] = {}
    p0 = main["rates"][:, 0]
    for r in (0.01, 0.02):
        pr = main["rates"][:, list(R_GRID).index(r)]
        m10, m5 = max_real(pr, p0, 0.10), max_real(pr, p0, 0.05)
        low = [names[k] for k in np.argsort(pr, kind="stable")[:m5]]
        L.append(f"| {100 * r:g}% | {m10} | {m5} | {', '.join(low) or '-'} |")
        j["reading5"][str(r)] = {"m10": m10, "m5": m5, "lowest": low}

    # reading 4
    dc = dose_corr()
    j["dose_corr"] = dc
    L += ["", "## Reading 4: real dose correlation within cluster P (quarterly; W57 annual, "
          "left out)", "", "| | " + " | ".join(dc["names"]) + " |",
          "|---|" + "---:|" * len(dc["names"])]  # fmt: skip
    for i, n in enumerate(dc["names"]):
        L.append(
            f"| {n} | "
            + " | ".join(
                "1" if i == k else f"{dc['corr'][i][k]:+.2f} ({dc['cells'][i][k]:,})"
                for k in range(len(dc["names"]))
            )
            + " |"
        )
    L += ["", f"Effective number of independent doses (sum lambda)^2 / sum lambda^2: "
          f"**{dc['n_eff']:.2f}** of {len(dc['names'])}."]  # fmt: skip
    return "\n".join(L) + "\n", j


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        (RESULTS / "tally-1-check.md").write_text(check())
        print((RESULTS / "tally-1-check.md").read_text())
    elif cmd == "run":
        run(argv[1], int(argv[2]) if len(argv) > 2 else 1000)
    elif cmd == "report":
        text, j = report()
        (RESULTS / "tally-1.md").write_text(text)
        (RESULTS / "tally-1.json").write_text(json.dumps(j, indent=1, default=str) + "\n")
        print(text)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
