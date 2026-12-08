# ruff: noqa: E501
"""Lane sentiment-joint-null-1: calibrated nulls for the two-dose regression of W114 (EC consumer
confidence) and W117 (EC industry confidence) (card: research/cards/sentiment-joint-null-1.md,
pushed before any number).

The regression is W117's cell 4: on the rows where both doses exist, pooled OLS of the mean French
local Mkt over m+1..m+12 on z industry, the five z controls, z consumer and country dummies, DK t
12 lags. Nulls (outcomes, controls, rows and dummies fixed):

  null 1  both doses redrawn jointly: shared-phase surrogates of a 22-column grid (11 industry,
          11 consumer), one random phase per frequency common to all columns, rank-remapped to
          each column's values (keeps each dose's spectrum, the cross-country and the cross-dose
          correlation at every lag); seed 8118.
  null 2I industry beyond consumer: industry = a_i + c_i consumer + u per country; u redrawn by
          shared phase across countries; real consumer kept; seed 8119.
  null 2C consumer beyond industry: the same with the roles swapped; seed 8120.

10,000 draws each, in 20 chunks of 500 (chunk seeds SeedSequence(seed).spawn(20)), checkpointed
under <cache>/sentiment-joint-null-1/2026-12-08/chunks/ (our own computed t values only).

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \\
        uv run python -I research/lib/sentimentjoint1.py [WORKERS]   # -> results/
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import sentimenteu1 as se  # noqa: E402

RESULTS = HERE.parent / "results"
N_DRAWS = 10_000
N_CHUNKS = 20
SEEDS = {"joint": 8118, "ind_beyond": 8119, "cons_beyond": 8120}
LAGS = 12
CTL4 = (*se.CTRL, "cci")
COL_I = 0  # z industry in sentimenteu1.design(rows, CTL4)
COL_C = 1 + len(se.CTRL)  # z consumer ("cci")

Mon = dict[int, float]


# ------------------------------------------------------------------ pure helpers


def dk_multi(
    x: np.ndarray, y: np.ndarray, period: np.ndarray, lags: int, cols: Sequence[int]
) -> list[tuple[float, float]]:
    """(coefficient, Driscoll-Kraay t) of each column in `cols`: gatepower.dk_fit's statistic
    computed once for several columns (no NaN rows, no all-zero columns expected)."""
    inv = np.linalg.inv(x.T @ x)
    b = inv @ (x.T @ y)
    e = y - x @ b
    p0 = (period - period.min()).astype(int)
    s = np.zeros((int(p0.max()) + 1, x.shape[1]))
    np.add.at(s, p0, x * e[:, None])
    meat = s.T @ s
    for lag in range(1, lags + 1):
        g = s[lag:].T @ s[:-lag]
        meat += (1 - lag / (lags + 1)) * (g + g.T)
    v = inv @ meat @ inv
    out = []
    for j in cols:
        var = float(v[j, j])
        out.append((float(b[j]), float(b[j] / math.sqrt(var)) if var > 0 else math.nan))
    return out


def build_grid(
    doses: Mapping[str, Mon], locs: Sequence[str], m0: int, m1: int
) -> tuple[np.ndarray, np.ndarray]:
    """(G, len(locs)) values (0 where missing) and mask on months m0..m1."""
    g = m1 - m0 + 1
    grid = np.zeros((g, len(locs)))
    mask = np.zeros((g, len(locs)), bool)
    for j, c in enumerate(locs):
        d = doses.get(c, {})
        for m in range(m0, m1 + 1):
            v = d.get(m)
            if v is not None:
                grid[m - m0, j], mask[m - m0, j] = v, True
    return grid, mask


def project(
    target: np.ndarray, other: np.ndarray, mask: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Per column OLS of target on [1, other] over the mask: (a, c, residual grid, 0 off mask)."""
    nc = target.shape[1]
    a, c = np.zeros(nc), np.zeros(nc)
    u = np.zeros_like(target)
    for j in range(nc):
        mk = mask[:, j]
        if mk.sum() < 3:
            continue
        xo, yt = other[mk, j], target[mk, j]
        cc = float(np.cov(xo, yt, ddof=1)[0, 1] / np.var(xo, ddof=1))
        aa = float(yt.mean() - cc * xo.mean())
        a[j], c[j] = aa, cc
        u[mk, j] = yt - aa - cc * xo
    return a, c, u


def zcols(vals: np.ndarray, gidx: np.ndarray, ng: int) -> np.ndarray:
    """Z-score each column of vals (n, s) within group (gidx in 0..ng-1), ddof 1."""
    out = np.empty_like(vals, dtype=float)
    for k in range(ng):
        ix = gidx == k
        v = vals[ix]
        sd = v.std(axis=0, ddof=1)
        sd[sd == 0] = np.inf
        out[ix] = (v - v.mean(axis=0)) / sd
    return out


def percentile_le(null: np.ndarray, t: float) -> float:
    """One-sided P(t* <= t) (predicted sign b < 0), NaN draws dropped."""
    v = null[~np.isnan(null)]
    return float(np.mean(v <= t))


def null_summary(null: np.ndarray, t: float) -> dict[str, float]:
    v = null[~np.isnan(null)]
    return {
        "pct": percentile_le(v, t),
        "q05": float(np.quantile(v, 0.05)),
        "q95": float(np.quantile(v, 0.95)),
        "q95abs": float(np.quantile(np.abs(v), 0.95)),
        "sd": float(np.std(v, ddof=1)),
        "p_abs2": float(np.mean(np.abs(v) >= 2)),
        "median": float(np.median(v)),
        "n": float(len(v)),
    }


def reading(p: float) -> str:
    """The card's fixed threshold for an 'adds beyond' p."""
    if p <= 0.05:
        return "adds beyond the other"
    if p > 0.10:
        return "does not add beyond the other"
    return "unclear"


def outcome_letter(p_i: float, p_c: float) -> str:
    """The card's outcome table A-E."""
    if 0.05 < p_i <= 0.10 or 0.05 < p_c <= 0.10:
        return "E"
    if p_i <= 0.05 and p_c > 0.10:
        return "A"
    if p_c <= 0.05 and p_i > 0.10:
        return "B"
    if p_i > 0.10 and p_c > 0.10:
        return "C"
    return "D"


# ------------------------------------------------------------------ the simulation


class Panel:
    """Everything a draw needs: the fixed design, row indices into the month grid, both grids."""

    def __init__(self, rows: Sequence[se.Row]) -> None:
        self.rows = rows
        self.x, self.y, self.p = se.design(rows, CTL4)
        self.locs = sorted({r[0] for r in rows})
        self.m0 = min(r[1] for r in rows)
        self.m1 = max(r[1] for r in rows)
        self.ri = np.array([r[1] - self.m0 for r in rows])
        self.ci = np.array([self.locs.index(r[0]) for r in rows])
        self.ng = len(self.locs)
        others = [j for j in range(self.x.shape[1]) if j not in (COL_I, COL_C)]
        self.x_ind_only = self.x[:, [COL_I, *others]]
        self.x_cons_only = self.x[:, [COL_C, *others]]

    def fit_two(self, zi: np.ndarray, zc: np.ndarray) -> tuple[float, float]:
        xx = self.x.copy()
        xx[:, COL_I], xx[:, COL_C] = zi, zc
        (_, ti), (_, tc) = dk_multi(xx, self.y, self.p, LAGS, (COL_I, COL_C))
        return ti, tc

    def fit_one(self, which: str, z: np.ndarray) -> float:
        xx = (self.x_ind_only if which == "ind" else self.x_cons_only).copy()
        xx[:, 0] = z
        return dk_multi(xx, self.y, self.p, LAGS, (0,))[0][1]


def chunk_joint(
    panel: Panel, gi: np.ndarray, gc: np.ndarray, mi_: np.ndarray, mc: np.ndarray,
    seed: np.random.SeedSequence, n: int,
) -> np.ndarray:  # fmt: skip
    """Null 1: (n, 4) t values [two-dose t_I, two-dose t_C, t_I alone, t_C alone]."""
    from paneldksize1 import shared_phase

    nc = gi.shape[1]
    sur = shared_phase(
        np.random.default_rng(seed),
        np.hstack([gi, gc]),
        np.hstack([mi_, mc]),
        n,
        demeaned=False,
    )
    vi = zcols(sur[panel.ri, panel.ci, :], panel.ci, panel.ng)
    vc = zcols(sur[panel.ri, nc + panel.ci, :], panel.ci, panel.ng)
    out = np.empty((n, 4))
    for s in range(n):
        ti, tc = panel.fit_two(vi[:, s], vc[:, s])
        out[s] = ti, tc, panel.fit_one("ind", vi[:, s]), panel.fit_one("cons", vc[:, s])
    return out


def chunk_beyond(
    panel: Panel, target: np.ndarray, other: np.ndarray, mboth: np.ndarray, which: str,
    seed: np.random.SeedSequence, n: int,
) -> np.ndarray:  # fmt: skip
    """Null 2: t of `which` ("ind" or "cons") in the two-dose fit when that dose's part beyond
    the other is redrawn by shared phase (other dose real)."""
    from paneldksize1 import shared_phase

    a, c, u = project(target, other, mboth)
    us = shared_phase(np.random.default_rng(seed), u, mboth, n, demeaned=False)
    fitted = a[panel.ci] + c[panel.ci] * other[panel.ri, panel.ci]
    vt = zcols(fitted[:, None] + us[panel.ri, panel.ci, :], panel.ci, panel.ng)
    zo = panel.x[:, COL_C if which == "ind" else COL_I]
    out = np.empty(n)
    for s in range(n):
        if which == "ind":
            out[s] = panel.fit_two(vt[:, s], zo)[0]
        else:
            out[s] = panel.fit_two(zo, vt[:, s])[1]
    return out


# ------------------------------------------------------------------ the run (cache)

_G: dict[str, object] = {}


def _work(task: tuple[str, int]) -> tuple[str, int]:  # pragma: no cover - forked worker
    name, i = task
    out_dir: Path = _G["dir"]  # type: ignore[assignment]
    f = out_dir / f"{name}-{i:02d}.npy"
    if f.exists():
        return name, i
    seed = np.random.SeedSequence(SEEDS[name]).spawn(N_CHUNKS)[i]
    n = N_DRAWS // N_CHUNKS
    panel: Panel = _G["panel"]  # type: ignore[assignment]
    gi, gc, mi_, mc, mb = (_G[k] for k in ("gi", "gc", "mi", "mc", "mb"))
    if name == "joint":
        arr = chunk_joint(panel, gi, gc, mi_, mc, seed, n)  # type: ignore[arg-type]
    elif name == "ind_beyond":
        arr = chunk_beyond(panel, gi, gc, mb, "ind", seed, n)  # type: ignore[arg-type]
    else:
        arr = chunk_beyond(panel, gc, gi, mb, "cons", seed, n)  # type: ignore[arg-type]
    tmp = f.with_suffix(".tmp.npy")
    np.save(tmp, arr)
    tmp.rename(f)
    return name, i


def main(workers: int) -> None:  # pragma: no cover - needs the cache
    import multiprocessing as mp

    import ecindustry1 as ei

    inp = ei.Inputs()
    rows = ei.rows_of(inp, ctrls=inp.ctrl_cci)
    panel = Panel(rows)
    gi, mi_ = build_grid(inp.dose, panel.locs, panel.m0, panel.m1)
    gc, mc = build_grid(inp.w.dose, panel.locs, panel.m0, panel.m1)
    mb = mi_ & mc
    out_dir = se.cache_root() / "sentiment-joint-null-1/2026-12-08/chunks"
    out_dir.mkdir(parents=True, exist_ok=True)
    _G.update(panel=panel, gi=gi, gc=gc, mi=mi_, mc=mc, mb=mb, dir=out_dir)
    tasks = [(n, i) for i in range(N_CHUNKS) for n in SEEDS]
    with mp.get_context("fork").Pool(workers) as pool:
        for name, i in pool.imap_unordered(_work, tasks):
            print(f"done {name} {i}", flush=True)
    text = report(panel, inp, gi, gc, mb, out_dir)
    print(text)
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "sentiment-joint-null-1.md").write_text(
        "# sentiment-joint-null-1: results (calibrated nulls for the two-dose regression)\n\n"
        "Card: `research/cards/sentiment-joint-null-1.md`. Code: `research/lib/sentimentjoint1.py`. "
        "Statistics only; no data rows.\n\n" + text + "\n"
    )


def report(
    panel: Panel, inp: object, gi: np.ndarray, gc: np.ndarray, mb: np.ndarray, out_dir: Path
) -> str:  # pragma: no cover - needs the cache
    (bi, ti), (bc, tc) = dk_multi(panel.x, panel.y, panel.p, LAGS, (COL_I, COL_C))
    ti1 = dk_multi(panel.x_ind_only, panel.y, panel.p, LAGS, (0,))[0]
    tc1 = dk_multi(panel.x_cons_only, panel.y, panel.p, LAGS, (0,))[0]
    j = np.vstack([np.load(out_dir / f"joint-{i:02d}.npy") for i in range(N_CHUNKS)])
    ib = np.concatenate([np.load(out_dir / f"ind_beyond-{i:02d}.npy") for i in range(N_CHUNKS)])
    cb = np.concatenate([np.load(out_dir / f"cons_beyond-{i:02d}.npy") for i in range(N_CHUNKS)])
    zi, zc = panel.x[:, COL_I], panel.x[:, COL_C]
    out = [
        "## Real fit (W117 cell 4 re-run)",
        "",
        f"Rows {len(panel.rows)}, months {se.m_label(panel.m0)}..{se.m_label(panel.m1)}, {panel.ng} countries; "
        f"pooled corr(z industry, z consumer) {np.corrcoef(zi, zc)[0, 1]:+.3f}.",
        "",
        "| Fit | b per SD | DK t |",
        "|---|---:|---:|",
        f"| Industry alone | {ti1[0]:+.3f} | {ti1[1]:+.2f} |",
        f"| Consumer alone | {tc1[0]:+.3f} | {tc1[1]:+.2f} |",
        f"| Both: industry | {bi:+.3f} | {ti:+.2f} |",
        f"| Both: consumer | {bc:+.3f} | {tc:+.2f} |",
        "",
        f"## Null 1: joint shared-phase null of both doses ({len(j):,} draws, seed {SEEDS['joint']})",
        "",
        "| Statistic | real t | percentile P(t* <= t) | null 5% | null 95% | 95% abs t | SD | P(abs t* >= 2) | median |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for lab, col, t in (("Two-dose: industry", 0, ti), ("Two-dose: consumer", 1, tc),
                        ("Industry alone", 2, ti1[1]), ("Consumer alone", 3, tc1[1])):  # fmt: skip
        s = null_summary(j[:, col], t)
        out.append(f"| {lab} | {t:+.2f} | {100 * s['pct']:.2f}% | {s['q05']:+.2f} | {s['q95']:+.2f} | "
                   f"{s['q95abs']:.2f} | {s['sd']:.2f} | {s['p_abs2']:.3f} | {s['median']:+.2f} |")  # fmt: skip
    both_le = float(np.mean((j[:, 0] <= ti) & (j[:, 1] <= tc)))
    corr_tt = float(np.corrcoef(j[:, 0], j[:, 1])[0, 1])
    out += [
        "",
        f"Share of draws with both t*_I <= t_I and t*_C <= t_C: {100 * both_le:.2f}%. "
        f"Correlation of t*_I and t*_C across draws: {corr_tt:+.3f}. NaN draws: {int(np.isnan(j).sum())}.",
        "",
        "## Null 2: 'adds beyond' conditional nulls",
        "",
        "Per-country projection (months where both doses exist, gate grid): slope c_i of the target "
        "dose on the other, residual acf1, corr of the two doses.",
        "",
        "| Country | c (industry on consumer) | resid acf1 | c (consumer on industry) | resid acf1 | corr |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    _, c_i, u_i = project(gi, gc, mb)
    _, c_c, u_c = project(gc, gi, mb)
    for k, loc in enumerate(panel.locs):
        mk = mb[:, k]
        ra = se.acf1({m: u_i[m, k] for m in np.flatnonzero(mk)})
        rb = se.acf1({m: u_c[m, k] for m in np.flatnonzero(mk)})
        cr = float(np.corrcoef(gi[mk, k], gc[mk, k])[0, 1])
        out.append(f"| {loc} | {c_i[k]:+.3f} | {ra:.3f} | {c_c[k]:+.3f} | {rb:.3f} | {cr:+.3f} |")
    si, sc = null_summary(ib, ti), null_summary(cb, tc)
    p_i, p_c = si["pct"], sc["pct"]
    out += [
        "",
        "| Test | real t | p = P(t* <= t) | null 5% | null median | null SD | P(abs t* >= 2) | reading (card threshold) |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
        f"| Industry beyond consumer ({len(ib):,} draws, seed {SEEDS['ind_beyond']}) | {ti:+.2f} | {p_i:.4f} | "
        f"{si['q05']:+.2f} | {si['median']:+.2f} | {si['sd']:.2f} | {si['p_abs2']:.3f} | {reading(p_i)} |",
        f"| Consumer beyond industry ({len(cb):,} draws, seed {SEEDS['cons_beyond']}) | {tc:+.2f} | {p_c:.4f} | "
        f"{sc['q05']:+.2f} | {sc['median']:+.2f} | {sc['sd']:.2f} | {sc['p_abs2']:.3f} | {reading(p_c)} |",
        "",
        f"Monte Carlo SE of p (binomial): industry {math.sqrt(p_i * (1 - p_i) / len(ib)):.4f}, "
        f"consumer {math.sqrt(p_c * (1 - p_c) / len(cb)):.4f}.",
        "",
        f"**Card outcome: {outcome_letter(p_i, p_c)}.**",
    ]
    return "\n".join(out)


if __name__ == "__main__":  # pragma: no cover
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 8)
