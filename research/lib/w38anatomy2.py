"""Lane w38-anatomy-2 (research/cards/w38-anatomy-2.md; card pushed before any number).

Descriptive only, no gate, no re-scoring. Part 1 (next-steps 14(g3)): why W38's DK t is
oversized under shared-phase (S) nulls of its own dose: panel-snull-2's 1,000 S draws (regenerated
exactly) against synthetic outcomes (iid, AR(1), Gaussian common factor, the real outcome with
its own years shuffled or its calendar years permuted) and on rows without the war years, beside
a pseudo-episode benchmark. Part 2 (14(j3a)): an episode null: the largest share of b carried by
two calendar-adjacent outcome years (E2) in W38's true fit against lomo-null-1's matched null
pool.

Imports (no copies): `panelsnull2` (S draws, dose grid, pooled correlation), `paneldksize1`
(`shared_phase`), `lomonull1` (gate loader, pool, matching, cap sample), `w38sweden1` (W38 loader,
FWL residuals), `paneltdrop1` (design capture), `panelnull` (percentile), `jstgates1` (the fit).
No download: cached JST R6 only (untrusted download: run with `python -I`).

    uv run python -I research/lib/w38anatomy2.py     # -> research/results/w38-anatomy-2.md
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

OUT = HERE.parent / "results" / "w38-anatomy-2.md"
LANE_SEED = 2382
N_DRAWS = 1000
N_SETS = 200
AR_RHO = 0.5
AR_GRID = (1900, 1947)
LINE = 10.0  # % P(|t| >= 2): oversized at or above (panel-snull-2's line)
PCT_LO, PCT_HI = 10.0, 90.0
WAR = ((1914, 1920), (1939, 1946))
LEAK = 0.5
MIN_COMMON = 10
RECORD = (-1.88, 355)
S_RECORD = 18.8  # panel-snull-2: P(|t| >= 2) in % on W38's S draws
POOL_RECORD = (82, 60)  # lomo-null-1: matched, used

Panel = dict[str, dict[int, float]]
Row = tuple[str, int]


# ------------------------------------------------------------------ pure helpers


def oversized(p: float) -> bool:
    """The card's line: P(|t| >= 2) in % at or above 10.0."""
    return p >= LINE


def at_line(p: float, n: int) -> bool:
    """Within one Monte Carlo SE (at 10%) of the line."""
    return abs(p - LINE) < 100 * math.sqrt(0.1 * 0.9 / n)


def in_war(t: int) -> bool:
    return any(a <= t <= b for a, b in WAR)


def war_rows(rows: Sequence[Row], strict: bool) -> list[Row]:
    """Rows kept by N1 (outcome year t1 and dose year t1 - 1 outside the war spans) or N2 (also
    the Hamilton inputs t1-1, t1-3, t1-4 and the trailing-return years t1-3..t1-1)."""
    out = []
    for i, t1 in rows:
        yrs = {t1, t1 - 1}
        if strict:
            yrs |= {t1 - 3, t1 - 4, t1 - 2}
        if not any(in_war(u) for u in yrs):
            out.append((i, t1))
    return out


def adjacent_pairs(years: Sequence[int]) -> list[tuple[int, int]]:
    s = set(years)
    return [(t, t + 1) for t in sorted(s) if t + 1 in s]


def runs(years: Sequence[int], length: int) -> list[tuple[int, ...]]:
    """Runs of `length` consecutive calendar years, all in `years`."""
    s = set(years)
    return [
        tuple(range(t, t + length)) for t in sorted(s) if all(u in s for u in range(t, t + length))
    ]


def year_shares(keys: Sequence[Row], contrib: np.ndarray) -> dict[int, float]:
    """Share of b (= sum of contrib) per outcome year."""
    b = float(contrib.sum())
    out: dict[int, float] = {}
    for (_, t1), c in zip(keys, contrib, strict=True):
        out[t1] = out.get(t1, 0.0) + float(c) / b
    return out


def e2(shares: dict[int, float]) -> tuple[float, tuple[int, int] | None]:
    """The largest share of b carried by two calendar-adjacent outcome years."""
    best, arg = -math.inf, None
    for a, b in adjacent_pairs(list(shares)):
        v = shares[a] + shares[b]
        if v > best:
            best, arg = v, (a, b)
    return (best if arg is not None else math.nan), arg


def top2(shares: dict[int, float]) -> float:
    v = sorted(shares.values(), reverse=True)
    return v[0] + v[1] if len(v) >= 2 else math.nan


def derangement(rng: np.random.Generator, n: int) -> np.ndarray:
    """A uniform random permutation with no fixed point (rejection)."""
    if n < 2:
        raise ValueError("no derangement of fewer than 2 items")
    while True:
        p = rng.permutation(n)
        if not (p == np.arange(n)).any():
            return p


def gauss_remap(x: np.ndarray, grid: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Sg: each market's values in x (G, M, S) replaced, rank for rank, by normal scores with
    the market's real mean and SD (over its defined periods)."""
    out = np.full_like(x, np.nan)
    for m in range(grid.shape[1]):
        idx = np.flatnonzero(mask[:, m])
        n = len(idx)
        if n < 2:
            continue
        real = grid[idx, m]
        q = norm.ppf((np.arange(1, n + 1) - 0.5) / n)
        q = (q - q.mean()) / q.std() * real.std() + real.mean()
        order = np.argsort(x[idx, m, :], axis=0)
        v = np.empty((n, x.shape[2]))
        np.put_along_axis(v, order, np.broadcast_to(q[:, None], v.shape), axis=0)
        out[idx, m, :] = v
    return out


def episode_sets(
    years: Sequence[int],
    length: int,
    n: int,
    rng: np.random.Generator,
    exclude: frozenset[int],
) -> list[frozenset[int]]:
    """Up to n distinct random sets of one run of `length` consecutive outcome years plus one
    other outcome year (not in the run); the set `exclude` is never drawn."""
    allsets: set[frozenset[int]] = set()
    for r in runs(years, length):
        for t in years:
            if t not in r:
                allsets.add(frozenset(r) | {t})
    allsets.discard(exclude)
    cand = sorted(allsets, key=lambda s: tuple(sorted(s)))
    if len(cand) <= n:
        return cand
    pick = rng.choice(len(cand), size=n, replace=False)
    return [cand[int(j)] for j in sorted(pick)]


def mean_pair_corr(y: Panel, rows: Sequence[Row], min_common: int = MIN_COMMON) -> float:
    """Mean pairwise correlation of the outcome over the row years (pairs with >= min_common
    common row years)."""
    by: dict[str, dict[int, float]] = {}
    for i, t1 in rows:
        by.setdefault(i, {})[t1] = y[i][t1]
    cs = sorted(by)
    vals = []
    for a in range(len(cs)):
        for b in range(a + 1, len(cs)):
            com = sorted(set(by[cs[a]]) & set(by[cs[b]]))
            if len(com) >= min_common:
                u = np.array([by[cs[a]][t] for t in com])
                v = np.array([by[cs[b]][t] for t in com])
                vals.append(float(np.corrcoef(u, v)[0, 1]))
    return float(np.mean(vals))


def label1(r1: bool, r2: bool) -> str:
    if r1:
        return "dose driven"
    if r2:
        return "war-panel driven"
    return "outcome-panel driven, not the war rows alone"


def label2(pct: float) -> str:
    if pct > PCT_HI:
        return "unusual (more episode-concentrated than its null)"
    if pct < PCT_LO:
        return "less concentrated than its null"
    return "ordinary"


def p2(ts: np.ndarray) -> float:
    a = np.asarray(ts, dtype=float)
    a = a[np.isfinite(a)]
    return 100.0 * float((np.abs(a) >= 2).mean())


def percentile(v: float, draws: Sequence[float]) -> float:
    import panelnull as pn

    return float(pn.percentile(v, list(draws)))


# ------------------------------------------------------------------ W38 (needs the cache)


@dataclass
class Ctx:
    w: Any  # w38sweden1.W38
    rows: list[Row]
    years: list[int]


def fit(
    c: Ctx, z: Panel, rows: Sequence[Row] | None = None, out_y: Panel | None = None, k: int = 0
) -> tuple[float, float, int]:  # pragma: no cover - needs the cache
    import jstgates1 as jg

    r = jg.stat(c.w.des, c.w.y, z, k, rows=list(rows if rows is not None else c.rows), out_y=out_y)
    return r.b, r.t, r.n


def contributions(
    c: Ctx, z: Panel, k: int = 0, rows: Sequence[Row] | None = None
) -> tuple[list[Row], np.ndarray, float, float]:  # pragma: no cover - needs the cache
    """(row keys in the fit's order, c_r, b, t) of W38's fit with dose z at shift k."""
    import jstgates1 as jg
    import paneltdrop1 as pt
    import w38sweden1 as ws

    rr = list(rows if rows is not None else c.rows)
    keys = [(i, t1) for i, t1 in rr if t1 - 1 - k in z.get(i, {}) and t1 in c.w.y.get(i, {})]
    res: list[Any] = []
    x, yy, j = pt.capture_design(lambda: res.append(jg.stat(c.w.des, c.w.y, z, k, rows=rr)))
    xr, yr, ok = ws.fwl_resid(x, yy, j)
    if not ok.all() or len(keys) != len(x):
        raise RuntimeError("row bookkeeping mismatch")
    cr = xr * yr / float(xr @ xr)
    assert abs(float(cr.sum()) - res[0].b) < 1e-8 * max(1.0, abs(res[0].b))
    return keys, cr, res[0].b, res[0].t


def s_doses(c: Ctx) -> tuple[np.ndarray, list[Panel], Any]:  # pragma: no cover - cache
    """panel-snull-2's 1,000 S draws of W38, regenerated (x (G, M, S), dicts, grid info)."""
    import paneldksize1 as pdk
    import panelsnull2 as ps2

    mk, p0, grid, mask = ps2.dose_grid(c.w.z)
    rng = np.random.default_rng([ps2.SEED, 0, 1])
    xs = []
    for a in range(0, N_DRAWS, ps2.BATCH):
        xs.append(pdk.shared_phase(rng, grid, mask, min(ps2.BATCH, N_DRAWS - a), demeaned=False))
    x = np.concatenate(xs, axis=2)
    return x, ps2.grid_doses(mk, p0, x, mask), (mk, p0, grid, mask)


def outcomes(
    c: Ctx, rng: np.random.Generator, cc: float
) -> dict[str, list[Panel]]:  # pragma: no cover
    """Per outcome cell, N_DRAWS outcome panels keyed by the rows (O0: None-equivalent real)."""
    y = c.w.y
    rows = c.rows
    cs = sorted({i for i, _ in rows})
    own = {i: [t for j, t in rows if j == i] for i in cs}
    yrs = c.years
    out: dict[str, list[Panel]] = {k: [] for k in ("O1", "O2", "O3", "O4", "O5")}
    g0, g1 = AR_GRID
    ng = g1 - g0 + 1
    for _ in range(N_DRAWS):
        out["O1"].append({i: {t: float(rng.standard_normal()) for t in own[i]} for i in cs})
        o2: Panel = {}
        for i in cs:
            e = rng.standard_normal(ng)
            u = np.empty(ng)
            u[0] = e[0] / math.sqrt(1 - AR_RHO**2)
            for t in range(1, ng):
                u[t] = AR_RHO * u[t - 1] + e[t]
            o2[i] = {t: float(u[t - g0]) for t in own[i]}
        out["O2"].append(o2)
        f = {t: float(rng.standard_normal()) for t in yrs}
        out["O3"].append(
            {
                i: {
                    t: math.sqrt(cc) * f[t] + math.sqrt(1 - cc) * float(rng.standard_normal())
                    for t in own[i]
                }
                for i in cs
            }
        )
        o4: Panel = {}
        for i in cs:
            p = derangement(rng, len(own[i]))
            o4[i] = {t: y[i][own[i][int(p[j])]] for j, t in enumerate(own[i])}
        out["O4"].append(o4)
        p = derangement(rng, len(yrs))
        pi = {t: yrs[int(p[j])] for j, t in enumerate(yrs)}
        o5: Panel = {}
        for i in cs:
            have = set(own[i])
            o5[i] = {t: y[i][pi[t]] for t in own[i] if pi[t] in have}
        out["O5"].append(o5)
    return out


def ts_of(
    c: Ctx, doses: Sequence[Panel], outs: Sequence[Panel | None], rows: Sequence[Row] | None = None
) -> tuple[np.ndarray, list[int]]:  # pragma: no cover - needs the cache
    ts, ns = [], []
    for d, o in zip(doses, outs, strict=True):
        _, t, n = fit(c, d, rows, o)
        ts.append(t)
        ns.append(n)
    return np.array(ts), ns


def cell_txt(ts: np.ndarray, ns: Sequence[int]) -> str:
    n = int(np.isfinite(ts).sum())
    p = p2(ts)
    se = 100 * math.sqrt(p / 100 * (1 - p / 100) / n)
    a = np.abs(ts[np.isfinite(ts)])
    flag = " (at the line)" if at_line(p, n) else ""
    rr = f"{min(ns)}" if min(ns) == max(ns) else f"{min(ns)}-{max(ns)}"
    return (
        f"{'**' if oversized(p) else ''}{p:.1f}{'**' if oversized(p) else ''} ({se:.1f}){flag}; "
        f"SD {np.std(ts[np.isfinite(ts)], ddof=1):.2f}; 95% {np.quantile(a, 0.95):.2f}; rows {rr}"
    )


def part1(c: Ctx, L: list[str]) -> dict[str, Any]:  # pragma: no cover - needs the cache
    import paneldksize1 as pdk
    import panelsnull2 as ps2

    t0 = time.time()
    x, sd, (mk, p0, grid, mask) = s_doses(c)
    ts_s, ns_s = ts_of(c, sd, [None] * N_DRAWS)
    stored = np.load(ps2.cache_dir() / "W38-S.npz")["t"]
    same = bool(np.allclose(ts_s, stored, rtol=0, atol=1e-12))
    ps = p2(ts_s)
    L += [
        "## Part 1 (g3): why is W38's DK t oversized under S?\n",
        f"Reproduction: S x O0 P(|t| >= 2) {ps:.1f}% (panel-snull-2 {S_RECORD}%); regenerated "
        f"t's equal the stored ones: **{'yes' if same else 'NO'}**.\n",
    ]
    if not same or abs(ps - S_RECORD) > 0.05:
        L.append("Not reproduced: Part 1 not run (card).\n")
        return {"ok": False}
    cc = mean_pair_corr(c.w.y, c.rows)
    si_x = pdk.shared_phase(np.random.default_rng([LANE_SEED, 1]), grid, mask, N_DRAWS,
                            demeaned=False, shared=False)  # fmt: skip
    si = ps2.grid_doses(mk, p0, si_x, mask)
    sg = ps2.grid_doses(mk, p0, gauss_remap(x, grid, mask), mask)
    rng_i = np.random.default_rng([LANE_SEED, 4])
    iid: list[Panel] = [
        {i: {t1 - 1: float(rng_i.standard_normal()) for j, t1 in c.rows if j == i}
         for i in sorted({j for j, _ in c.rows})}
        for _ in range(N_DRAWS)
    ]  # fmt: skip
    outs = outcomes(c, np.random.default_rng([LANE_SEED, 2]), cc)
    cols = {"S": sd, "SI": si, "Sg": sg}
    res: dict[tuple[str, str], tuple[np.ndarray, list[int]]] = {("S", "O0"): (ts_s, ns_s)}
    names = {
        "O0": "O0 real",
        "O1": "O1 iid",
        "O2": f"O2 AR(1) {AR_RHO}",
        "O3": f"O3 Gaussian common factor (c {cc:.2f})",
        "O4": "O4 own years shuffled",
        "O5": "O5 calendar years permuted",
    }
    for o in names:
        ol: Sequence[Panel | None] = [None] * N_DRAWS if o == "O0" else outs[o]
        for dn, dd in cols.items():
            if (dn, o) not in res:
                res[(dn, o)] = ts_of(c, dd, ol)
    for o in ("O0", "O1"):
        ol = [None] * N_DRAWS if o == "O0" else outs[o]
        res[("iid", o)] = ts_of(c, iid, ol)
    L += [
        f"1,000 draws per cell; draw j of each dose column meets outcome draw j. Cell: P(|t| >= "
        f"2) in % (Monte Carlo SE); SD of t; 95% |t|; rows per draw. Bold: oversized (>= "
        f"{LINE:.0f}%). O3's c = the real outcome's mean pairwise correlation over the row years "
        f"({cc:.3f}).\n",
        "| outcome | S | SI (shown) | Sg (shown) | iid dose (shown) |",
        "|---|---|---|---|---|",
    ]
    for o, nm in names.items():
        cells = [cell_txt(*res[(d, o)]) for d in ("S", "SI", "Sg")]
        cells.append(cell_txt(*res[("iid", o)]) if ("iid", o) in res else "-")
        L.append(f"| {nm} | " + " | ".join(cells) + " |")
    L.append("")
    # war rows
    yrs = c.years
    war_out: dict[str, Any] = {}
    for tag, strict, length, seed in (("N1", False, 2, 5), ("N2", True, 5, 6)):
        kept = war_rows(c.rows, strict)
        gone = frozenset(sorted({t for _, t in c.rows} - {t for _, t in kept}))
        tw, nw = ts_of(c, sd, [None] * N_DRAWS, kept)
        sets = episode_sets(yrs, length, N_SETS, np.random.default_rng([LANE_SEED, seed]), gone)
        bench = []
        for s in sets:
            rr = [r for r in c.rows if r[1] not in s]
            bench.append(p2(ts_of(c, sd, [None] * N_DRAWS, rr)[0]))
        pw = p2(tw)
        pct = percentile(pw, bench)
        war_out[tag] = (pw, pct, bench, gone, tw, nw, len(sets))
    L += [
        "War-row cells (S doses, real outcome) and their pseudo-episode benchmark (P(|t| >= 2) "
        "over the same 1,000 S draws after dropping each random set of outcome years of the "
        "same shape):\n",
        "| cell | outcome years dropped | P(abs t >= 2) | benchmark sets | benchmark 10/50/90% | "
        "cell's percentile in the benchmark |",
        "|---|---|---|---:|---|---:|",
    ]
    for tag, lab in (("N1", "N1 direct (read)"), ("N2", "N2 strict (shown)")):
        pw, pct, bench, gone, tw, nw, ns = war_out[tag]
        q = np.quantile(bench, [0.1, 0.5, 0.9])
        L.append(
            f"| {lab} | {', '.join(map(str, sorted(gone)))} | {cell_txt(tw, nw)} | {ns} | "
            f"{q[0]:.1f} / {q[1]:.1f} / {q[2]:.1f} | {pct:.1f} |"
        )
    p_iid = p2(res[("S", "O1")][0])
    r1 = oversized(p_iid)
    pw1, pct1 = war_out["N1"][0], war_out["N1"][1]
    r2 = (not oversized(pw1)) and pct1 < PCT_LO
    lab = label1(r1, r2)
    sec = [names[o] for o in ("O2", "O3", "O4", "O5") if oversized(p2(res[("S", o)][0]))]
    desc = []
    if oversized(p2(res[("S", "O5")][0])) and not oversized(p2(res[("S", "O4")][0])):
        desc.append("common shocks")
    if oversized(p2(res[("S", "O4")][0])):
        desc.append("per-country tails")
    if oversized(p2(res[("S", "O2")][0])):
        desc.append("persistence")
    L += [
        "",
        f"R1 (S x O1 oversized): {p_iid:.1f}% -> **{'yes' if r1 else 'no'}**. R2 (N1 < "
        f"{LINE:.0f}% and below the benchmark's 10th percentile): {pw1:.1f}%, percentile "
        f"{pct1:.1f} -> **{'yes' if r2 else 'no'}**.\n",
        f"**Card's label: {lab}.**\n",
        f"Secondary (no label rests on it): oversized with S doses: "
        f"{', '.join(sec) or 'none of O2-O5'}; description: {', '.join(desc) or 'none fires'}; "
        f"SI on O0 {p2(res[('SI', 'O0')][0]):.1f}%, Sg on O0 {p2(res[('Sg', 'O0')][0]):.1f}%.\n",
        f"Part 1 run time {time.time() - t0:.0f} s.\n",
    ]
    return {"ok": True, "sd": sd, "ts": ts_s, "label": lab, "res": res, "war": war_out, "cc": cc}


def part2(c: Ctx, L: list[str]) -> dict[str, Any]:  # pragma: no cover - needs the cache
    import lomonull1 as ln
    import panelsnull2 as ps2

    t0 = time.time()
    g = ln.load_gate("W38")
    assert list(g.rows) == c.rows, "lomonull1 and w38sweden1 rows differ"
    keys, cr, b0, tt = contributions(c, c.w.z)
    sh0 = year_shares(keys, cr)
    e0, pair0 = e2(sh0)
    pool: list[tuple[str, Panel, int]] = [(f"k{k}", g.dose, k) for k in g.shifts]
    pool += [(f"own{j}", s, 0) for j, s in enumerate(g.surr(ln.N_OWN, g.own_seed))]
    pool += [(f"x{j}", s, 0) for j, s in enumerate(g.surr(ln.N_EXTRA, ln.SEED))]
    assert all(k >= 4 for _, _, k in pool[: len(g.shifts)])
    pts = [fit(c, d, k=k)[1] for _, d, k in pool]
    m_all = ln.matched(pts, tt)
    pick = ln.cap_sample(m_all)
    ok = (len(m_all), len(pick)) == POOL_RECORD
    L += [
        "## Part 2 (j3a): is W38 resting on 1920-1921 unusual? (episode null)\n",
        f"True fit: t {tt:+.3f}, b {b0:+.5f}, {len(keys)} rows. Largest adjacent pair: "
        f"{pair0}, E2 {100 * e0:.1f}% of b; 1920 + 1921: "
        f"{100 * (sh0.get(1920, 0) + sh0.get(1921, 0)):.1f}%; top-2 years {100 * top2(sh0):.1f}%."
        f"\n",
        f"Pool (lomo-null-1's): {len(g.shifts)} shifts (k {g.shifts[0]}..{g.shifts[-1]}), "
        f"{ln.N_OWN} own surrogates (seed {g.own_seed}), {ln.N_EXTRA} extra (seed {ln.SEED}); "
        f"matched {len(m_all)}, used {len(pick)}: reproduces lomo-null-1's {POOL_RECORD}: "
        f"**{'yes' if ok else 'NO'}**.\n",
    ]
    if not ok:
        L.append("Not reproduced: Part 2 not run (card).\n")
        return {"ok": False}
    mk, p0, grid, mask = ps2.dose_grid(c.w.z)

    def corr_real(d: Panel) -> float:
        xs = np.full(grid.shape, np.nan)
        for j, m in enumerate(mk):
            for p, v in d.get(m, {}).items():
                xs[p - p0, j] = v
        m2 = mask & ~np.isnan(xs)
        return float(ps2.pooled_corr(np.nan_to_num(xs)[:, :, None], grid, m2)[0])

    stats: list[dict[str, Any]] = []
    for j in m_all:
        lab, d, k = pool[j]
        kk, cc, bb, tj = contributions(c, d, k)
        sh = year_shares(kk, cc)
        v, pr = e2(sh)
        stats.append(
            {
                "j": j,
                "lab": lab,
                "t": tj,
                "e2": v,
                "pair": pr,
                "top2": top2(sh),
                "y2021": sh.get(1920, 0.0) + sh.get(1921, 0.0),
                "corr": math.nan if k else corr_real(d),
                "used": j in pick,
            }
        )
    used = [s for s in stats if s["used"]]
    e_used = [s["e2"] for s in used]
    pct = percentile(e0, e_used)
    lab2 = label2(pct)
    ge = float(np.mean([v >= e0 for v in e_used]))
    nb = sum(v < e0 for v in e_used)
    q = np.quantile(e_used, [0.5, 0.9])

    def row(
        name: str, ss: Sequence[dict[str, Any]], true: float, key: str, read: bool = True
    ) -> str:
        if not ss:
            return f"| {name} | 0 | | | | |"
        v = [s[key] for s in ss]
        qq = np.quantile(v, [0.1, 0.5, 0.9])
        return (
            f"| {name} | {len(ss)} | {100 * qq[0]:.0f} / {100 * qq[1]:.0f} / {100 * qq[2]:.0f}% "
            f"| {100 * float(np.mean([x >= true for x in v])):.0f}% | "
            f"{percentile(true, v):.1f} | {label2(percentile(true, v)) if read else '-'} |"
        )

    sh_u = [s for s in used if s["lab"].startswith("k")]
    su_u = [s for s in used if not s["lab"].startswith("k")]
    clean = [s for s in used if not (abs(s["corr"]) > LEAK)]
    y2 = sh0.get(1920, 0.0) + sh0.get(1921, 0.0)
    pairs: dict[tuple[int, int], int] = {}
    for s in used:
        if s["pair"] is not None:
            pairs[s["pair"]] = pairs.get(s["pair"], 0) + 1
    common_pairs = sorted(pairs.items(), key=lambda kv: -kv[1])[:5]
    cors = [s["corr"] for s in su_u]
    L += [
        f"**Card's read (60 used fits): true E2 {100 * e0:.1f}%; null E2 50% / 90% "
        f"{100 * q[0]:.0f}% / {100 * q[1]:.0f}%; {nb} of {len(e_used)} null fits strictly "
        f"below; share of null fits with E2 >= the true E2 {100 * ge:.0f}%; percentile "
        f"{pct:.1f}: {lab2}.**\n",
        "| null set | fits | statistic 10/50/90% | share >= true | true pct | label by the card's "
        "lines |",
        "|---|---:|---|---:|---:|---|",
        row("E2, 60 used (read)", used, e0, "e2"),
        row("E2, all matched (shown)", stats, e0, "e2"),
        row("E2, used shifts (shown)", sh_u, e0, "e2"),
        row("E2, used surrogates (shown)", su_u, e0, "e2"),
        row(f"E2, used without abs corr > {LEAK} (shown)", clean, e0, "e2"),
        row("top-2 years, 60 used (shown)", used, top2(sh0), "top2"),
        row(
            "share on 1920 + 1921, 60 used (shown; years chosen from the true fit)",
            used,
            y2,
            "y2021",
            False,
        ),
        "",
        "Null fits' largest adjacent pair (60 used): "
        + ", ".join(f"{a}-{b} {n}" for (a, b), n in common_pairs)
        + f". Null fits putting >= 1/3 of b on 1920 + 1921: "
        f"{sum(s['y2021'] >= 1 / 3 for s in used)} of {len(used)}.\n",
        f"Leak check (used surrogates): pooled correlation with the real dose median "
        f"{np.median(cors):+.2f}, min / max {min(cors):+.2f} / {max(cors):+.2f}; abs > {LEAK}: "
        f"{sum(abs(v) > LEAK for v in cors)}.\n",
        f"Part 2 run time {time.time() - t0:.0f} s.\n",
    ]
    return {"ok": True, "e0": e0, "pct": pct, "label": lab2, "ge": ge}


def bridge(c: Ctx, p1: dict[str, Any], L: list[str]) -> None:  # pragma: no cover - cache
    """Shown: E2 of every S draw on the real outcome, against |t| >= 2."""
    es = []
    for d in p1["sd"]:
        kk, cc, _, _ = contributions(c, d)
        es.append(e2(year_shares(kk, cc))[0])
    e = np.array(es)
    big = np.abs(p1["ts"]) >= 2
    cut = np.quantile(e, [1 / 3, 2 / 3])
    terc = np.digitize(e, cut)
    L += [
        "## Bridge (shown): E2 of the S draws on the real outcome\n",
        f"Median E2: draws with |t| >= 2 {100 * np.median(e[big]):.0f}%, with |t| < 2 "
        f"{100 * np.median(e[~big]):.0f}%. P(|t| >= 2) by E2 tercile (low / mid / high): "
        + " / ".join(f"{p2(p1['ts'][terc == k]):.1f}%" for k in range(3))
        + f" (tercile cuts {100 * cut[0]:.0f}%, {100 * cut[1]:.0f}%).\n",
    ]


def posthoc(c: Ctx) -> list[str]:  # pragma: no cover - needs the cache
    """Post hoc (after the card's run, not carded): the bridge's E2 is against each draw's own
    b, unstable when b is near 0; here a matched version: S draws on the real outcome with |t|
    within lomo-null-1's x1.25 window of the true |t|, as a second episode null."""
    import lomonull1 as ln

    keys, cr, _, tt = contributions(c, c.w.z)
    e0 = e2(year_shares(keys, cr))[0]
    _, sd, _ = s_doses(c)
    ts = np.array([fit(c, d)[1] for d in sd])
    idx = ln.matched(ts.tolist(), tt)
    es, y2 = [], []
    for j in idx:
        kk, cc, _, _ = contributions(c, sd[j])
        sh = year_shares(kk, cc)
        es.append(e2(sh)[0])
        y2.append(sh.get(1920, 0.0) + sh.get(1921, 0.0))
    pct = percentile(e0, es)
    q = np.quantile(es, [0.1, 0.5, 0.9])
    return [
        "# w38-anatomy-2 post hoc: a matched episode null from the S draws (not carded)\n",
        f"Generated by `research/lib/w38anatomy2.py posthoc` "
        f"({datetime.now(UTC):%Y-%m-%d %H:%M} UTC), after the card's run. The card's bridge "
        "compares E2 (share of b on the best calendar-adjacent pair of outcome years, against "
        "each draw's own b) across all S draws; for draws with b near 0 such shares are "
        "unstable, so the bridge's medians are not read. Here: panel-snull-2's 1,000 S draws "
        "on the real outcome with |t| within x1.25 of the true |t| (lomo-null-1's window), "
        "W38's own fit and rows. Descriptive, no label rests on it.\n",
        f"Matched S draws: {len(idx)} of 1,000. True E2 {100 * e0:.1f}%; matched S E2 10/50/90% "
        f"{100 * q[0]:.0f} / {100 * q[1]:.0f} / {100 * q[2]:.0f}%; share >= true "
        f"{100 * float(np.mean([v >= e0 for v in es])):.0f}%; true percentile {pct:.1f} "
        f"(card's lines would read: {label2(pct)}). Matched S draws with >= 1/3 of b on "
        f"1920 + 1921: {sum(v >= 1 / 3 for v in y2)} of {len(y2)}.\n",
    ]


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    import w38sweden1 as ws

    t0 = time.time()
    w = ws.load()
    c = Ctx(w, list(w.rows), sorted({t for _, t in w.rows}))
    if argv[:1] == ["posthoc"]:
        txt = "\n".join(posthoc(c)) + "\n"
        (OUT.parent / "w38-anatomy-2-posthoc.md").write_text(txt)
        print(txt)
        return
    b, t, n = fit(c, w.z)
    ok = abs(t - RECORD[0]) < 0.006 and n == RECORD[1]
    L = [
        "# w38-anatomy-2 results (descriptive; card `research/cards/w38-anatomy-2.md`)\n",
        f"Generated by `research/lib/w38anatomy2.py` ({datetime.now(UTC):%Y-%m-%d %H:%M} UTC). "
        "Statistics only (JST R6, CC BY-NC-SA 4.0; Jorda, Schularick and Taylor 2017). No "
        "verdict or count changes: W38 stays failed.\n",
        f"Reproduction: t {t:+.4f} (record {RECORD[0]}), rows {n} ({RECORD[1]}), b {b:+.5f}: "
        f"**{'reproduced' if ok else 'NOT reproduced: no cell run'}**.\n",
    ]
    if ok:
        p1 = part1(c, L)
        OUT.write_text("\n".join(L) + "\n")
        part2(c, L)
        OUT.write_text("\n".join(L) + "\n")
        if p1.get("ok"):
            bridge(c, p1, L)
    L.append(f"Total run time {time.time() - t0:.0f} s; no download.\n")
    OUT.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
