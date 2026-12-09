"""Lane tally-2: one joint simulation of the five quarterly-dose panel gates (W53, W54, W55, W56,
W59) under a common partial R^2 r (research/cards/tally-2.md; card pushed before this script's
first run).

Each joint draw stacks the five gates' real dose grids on their common quarterly calendar and
gives every column the same random Fourier phase per frequency (Prichard-Theiler across all five
gates, so cross-gate dose correlation is kept); each gate's part is rank-remapped and demeaned as
`paneldksize1.shared_phase` does. Each gate then runs panel-power-1's PS fitter unchanged
(`panelpower1.batch_stats`: real outcome as noise, planted lag-0 slope of partial R^2 r, full rule
(d)). P(all five fail | r) is counted per draw and combined with W38, W39 (panel-power-1 / tally-1
cached PS draws) and W57 (tally-1) into one F(r).

Descriptive only: nothing re-scored, no verdict or count change. Cached files are untrusted
downloads: run with `python -I`.

    uv run python -I research/lib/tally2.py check            # checks 2-3 (before any rate)
    uv run python -I research/lib/tally2.py run W55 0 40     # joint batches 0..39 -> cache
    uv run python -I research/lib/tally2.py report           # -> results/tally-2.md / .json

Pure functions are tested offline in tests/test_tally2.py.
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
SEED = 3622
JOINT = ("W53", "W54", "W55", "W56", "W59")
OUTSIDE = ("W38", "W39", "W57")
RANK_NEED = {"W57": 1}  # shifted rank needed; every other design 2 (of 41)
RECORDED_T = {"W53": -2.712, "W54": -1.201, "W55": -1.367, "W56": -2.238, "W59": -0.229}
R2 = (0.0, 0.0025, 0.005, 0.0075, 0.01, 0.0125, 0.015, 0.02, 0.03, 0.04)
R1 = pp.R_GRID  # the outside gates' cached grid (0, 0.25, 0.5, 1, 2, 4%)
R_FINE = tuple(round(0.0001 * i, 4) for i in range(401))  # 0 .. 4% by 0.01%
SHOW_R = (0.0, 0.005, 0.01, 0.02)
LEVELS = (0.10, 0.05)
N_BOOT = 2000
BATCH = pp.BATCH  # 25 joint draws per batch
# tally-1's rule (d) rates (%) at r 0 / 0.5 / 1 / 2% (results/tally-1.md on its branch, PR #362)
TALLY1 = {
    "W53": (3.6, 22.7, 35.8, 58.3),
    "W54": (1.5, 23.0, 39.1, 63.7),
    "W55": (1.6, 23.8, 43.2, 69.9),
    "W56": (3.1, 18.1, 31.5, 51.4),
    "W59": (2.7, 31.1, 53.8, 81.3),
}
# tally-1's rule (d) rates (0..1) of the five on its R grid (results/tally-1.json, PR #362)
TALLY1_D = {
    "W53": (0.036, 0.151, 0.227, 0.358, 0.583, 0.871),
    "W54": (0.015, 0.142, 0.23, 0.391, 0.637, 0.896),
    "W55": (0.016, 0.144, 0.238, 0.432, 0.699, 0.913),
    "W56": (0.031, 0.119, 0.181, 0.315, 0.514, 0.83),
    "W59": (0.027, 0.176, 0.311, 0.538, 0.813, 0.985),
}


# ------------------------------------------------------------------ pure pieces


def need(name: str) -> int:
    return RANK_NEED.get(name, 2)


def joint_phase(
    rng: np.random.Generator,
    grids: Sequence[np.ndarray],
    masks: Sequence[np.ndarray],
    offsets: Sequence[int],
    s: int,
    z: np.ndarray | None = None,
) -> list[np.ndarray]:
    """Joint shared-phase surrogates: gate i's grid (G_i, M_i) sits at rows offsets[i] ..
    offsets[i] + G_i of one calendar. Every market column of every gate, minus its mean and zero
    where undefined, gets one random Fourier phase per frequency common to all columns; each
    gate's part is read at its defined cells, rank-remapped per market to its own real values and
    demeaned by period over its own markets. Returns [(G_i, M_i, s)]. With one gate at offset 0
    this is `paneldksize1.shared_phase(rng, grid, mask, s)` on the same stream. z: a given
    stacked (G, sum M) input in place of the zero-filled one (post hoc variant J2, `fill_stack`)."""
    g = max(o + gr.shape[0] for o, gr in zip(offsets, grids, strict=True))
    cols = [gr.shape[1] for gr in grids]
    c0 = np.cumsum([0, *cols])
    if z is None:
        z = stack(grids, masks, offsets)[0]
    f = np.fft.rfft(z, axis=0)
    th = rng.uniform(0, 2 * np.pi, (f.shape[0], 1, s))
    th[0] = 0.0
    if g % 2 == 0:
        th[-1] = 0.0
    x = np.fft.irfft(f[:, :, None] * np.exp(1j * th), n=g, axis=0)  # (G, sum M, s)
    out = []
    for i, (gr, mk, o) in enumerate(zip(grids, masks, offsets, strict=True)):
        gi, nm = gr.shape
        xi = x[o : o + gi, c0[i] : c0[i] + nm, :]
        res = np.full((gi, nm, s), np.nan)
        for m in range(nm):
            idx = np.flatnonzero(mk[:, m])
            if not len(idx):
                continue
            srt = np.sort(gr[idx, m])
            order = np.argsort(xi[idx, m, :], axis=0)
            v = np.empty((len(idx), s))
            np.put_along_axis(v, order, np.broadcast_to(srt[:, None], (len(idx), s)), axis=0)
            res[idx, m, :] = v
        out.append(g5.demean_masked(res, mk))
    return out


def stack(
    grids: Sequence[np.ndarray], masks: Sequence[np.ndarray], offsets: Sequence[int]
) -> tuple[np.ndarray, np.ndarray]:
    """(z, defined): every gate's market columns side by side on one calendar, each minus its
    mean over its defined cells, zero where undefined; defined (G, sum M) booleans."""
    g = max(o + gr.shape[0] for o, gr in zip(offsets, grids, strict=True))
    cols = [gr.shape[1] for gr in grids]
    z = np.zeros((g, sum(cols)))
    dz = np.zeros((g, sum(cols)), dtype=bool)
    c0 = np.cumsum([0, *cols])
    for i, (gr, mk, o) in enumerate(zip(grids, masks, offsets, strict=True)):
        for m in range(gr.shape[1]):
            d = mk[:, m]
            if d.any():
                z[o + np.flatnonzero(d), c0[i] + m] = gr[d, m] - gr[d, m].mean()
                dz[o + np.flatnonzero(d), c0[i] + m] = True
    return z, dz


def fill_stack(
    z: np.ndarray, defined: np.ndarray, col_gate: Sequence[int], col_market: Sequence[str],
    corr: np.ndarray,
) -> np.ndarray:  # fmt: skip
    """Post hoc variant J2 (after check 3 failed, before any rate): each undefined cell of column
    c (gate i, market m) gets the best linear prediction of gate i's standardised dose from the
    other gates' standardised doses for market m defined at that period (coefficients from the
    real pooled gate correlation matrix `corr`), times c's own SD; zero where no other gate is
    defined. Defined cells are unchanged. Zero filling dilutes the cross-gate correlation where
    the gates' spans differ; the prediction keeps the cross-covariance in the filled cells."""
    out = z.copy()
    nc = z.shape[1]
    sd = np.array([z[defined[:, c], c].std() if defined[:, c].any() else 0.0 for c in range(nc)])
    by_m: dict[tuple[str, int], int] = {(col_market[c], col_gate[c]): c for c in range(nc)}
    coef_cache: dict[tuple[int, tuple[int, ...]], np.ndarray] = {}
    for c in range(nc):
        if sd[c] == 0:
            continue
        i, m = col_gate[c], col_market[c]
        others = [(j, by_m[(m, j)]) for j in sorted(set(col_gate)) if j != i and (m, j) in by_m]
        for t in np.flatnonzero(~defined[:, c]):
            av = [(j, cj) for j, cj in others if defined[t, cj] and sd[cj] > 0]
            if not av:
                continue
            key = (i, tuple(j for j, _ in av))
            if key not in coef_cache:
                ja = list(key[1])
                coef_cache[key] = np.linalg.solve(corr[np.ix_(ja, ja)], corr[ja, i])
            zz = np.array([z[t, cj] / sd[cj] for _, cj in av])
            out[t, c] = sd[c] * float(coef_cache[key] @ zz)
    return out


def rule_d(z: Mapping[str, np.ndarray], rank_need: int) -> np.ndarray:
    """Full adopted panel rule (d) per (r, draw), as tally-1's rule_pass(.., 'd', need)."""
    tt = (z["b"] < 0) & (z["t"] <= -2.0)
    sh = z["rS"] <= rank_need
    ia = (z["rI"] >= 1) & (z["rI"] <= 2)
    sk = np.abs(z["t"]) > np.where(np.isnan(z["s95"]), np.inf, z["s95"])
    out: np.ndarray = tt & sh & ia & sk
    return out


def on_fine(vals: Sequence[float], grid: Sequence[float],
            fine: Sequence[float] = R_FINE) -> np.ndarray:  # fmt: skip
    """Values on the fine r grid, linear in sqrt(r) between grid points."""
    out: np.ndarray = np.interp(np.sqrt(fine), np.sqrt(grid), np.asarray(vals, dtype=float))
    return out


def first_below(f: np.ndarray, level: float, fine: Sequence[float] = R_FINE) -> float:
    """Smallest r on the fine grid with f(r) < level (inf if never)."""
    idx = np.flatnonzero(f < level)
    return float(fine[idx[0]]) if len(idx) else math.inf


def combine(f5: np.ndarray, p_out: Mapping[str, np.ndarray], reading: str) -> np.ndarray:
    """F on the fine grid from the joint five's all-fail curve f5 and the outside gates' pass
    rates: 'main' all independent; 'S1' W57 Frechet-bounded with the five; 'S2' also W38 / W39
    bounded with each other."""
    q = {k: 1.0 - v for k, v in p_out.items()}
    if reading == "main":
        out: np.ndarray = f5 * q["W57"] * q["W38"] * q["W39"]
    elif reading == "S1":
        out = np.minimum(f5, q["W57"]) * q["W38"] * q["W39"]
    elif reading == "S2":
        out = np.minimum(f5, q["W57"]) * np.minimum(q["W38"], q["W39"])
    else:
        raise ValueError(reading)
    return out


def calibrate(f5: np.ndarray, f5i: np.ndarray, p_t1: Sequence[np.ndarray]) -> np.ndarray:
    """Post hoc (after check 5 failed): the five's all-fail curve with tally-1's marginals,
    prod(1 - p_t1) times the simulated joint / independent ratio f5 / f5i (f5 where f5i is 0),
    capped at 1."""
    base = np.prod([1.0 - p for p in p_t1], axis=0)
    ratio = np.divide(f5, f5i, out=np.ones_like(f5), where=f5i > 0)
    out: np.ndarray = np.where(f5i > 0, np.minimum(base * ratio, 1.0), f5)
    return out


def pair_corr(a: np.ndarray, b: np.ndarray) -> float:
    """Pooled correlation of two (G, M) grids on cells defined in both, each market demeaned over
    the common cells (tally-1's pair_corr)."""
    num = sa = sb = 0.0
    for j in range(a.shape[1]):
        ok = ~np.isnan(a[:, j]) & ~np.isnan(b[:, j])
        if ok.sum() < 2:
            continue
        x = a[ok, j] - a[ok, j].mean()
        y = b[ok, j] - b[ok, j].mean()
        num += float(x @ y)
        sa += float(x @ x)
        sb += float(y @ y)
    return num / math.sqrt(sa * sb) if sa > 0 and sb > 0 else math.nan


# ------------------------------------------------------------------ the designs (need the cache)


class Joint:  # pragma: no cover - needs the cache
    """The five designs, their calendar offsets and market columns on the 21-market union."""

    def __init__(self) -> None:
        import hhcredit1 as hc
        import paneldksize1 as pdk

        self.designs: dict[str, pp.Design] = {}
        self.markets: dict[str, list[str]] = {}
        q0s = {}
        for name in JOINT:
            gp = pdk.load_gate(name)
            gi = pdk.GATES.index(name)
            cd = hc.cache() / "panel-dk-size-1"
            sf, sif = cd / f"{name}-S.npz", cd / f"{name}-SI.npz"
            d = pp.Design(name, gp.p, gp.grid, True, tuple(gp.shifts), [pdk.SEED, gi, 1], sf,
                          [pdk.SEED, gi, 4], sif)  # fmt: skip
            d.real_t = float(g5.dk_t(d.p, 0, pp.row0(d, d.grid[:, :, None]))[1][0])
            self.designs[name] = d
            self.markets[name] = list(gp.p.markets)
            q0s[name] = gp.p.q0
        self.q0 = min(q0s.values())
        self.offsets = [q0s[n] - self.q0 for n in JOINT]
        self.union = sorted({m for v in self.markets.values() for m in v})

    def real_corr(self) -> np.ndarray:
        """Pooled real dose correlation of the five (tally-1's reading 4 matrix)."""
        real = {n: self.on_union(n, self.designs[n].grid) for n in JOINT}
        c = np.eye(len(JOINT))
        for i, a in enumerate(JOINT):
            for k, b in enumerate(JOINT):
                if i < k:
                    c[i, k] = c[k, i] = pair_corr(real[a], real[b])
        return c

    def filled(self) -> np.ndarray:
        if not hasattr(self, "_filled"):
            ds = [self.designs[n] for n in JOINT]
            z, dfd = stack([d.grid for d in ds], [d.p.mask for d in ds], self.offsets)
            cg = [i for i, n in enumerate(JOINT) for _ in self.markets[n]]
            cm = [m for n in JOINT for m in self.markets[n]]
            self._filled = fill_stack(z, dfd, cg, cm, self.real_corr())
        return self._filled

    def batch(self, bi: int, s: int = BATCH, variant: str = "J") -> dict[str, np.ndarray]:
        """Joint doses of batch bi; variant 'J' (card: zero fill) or 'J2' (post hoc: filled);
        both on the same phase stream (paired)."""
        rng = np.random.default_rng([SEED, 1, bi])
        ds = [self.designs[n] for n in JOINT]
        z = self.filled() if variant == "J2" else None
        out = joint_phase(rng, [d.grid for d in ds], [d.p.mask for d in ds], self.offsets, s, z)
        return dict(zip(JOINT, out, strict=True))

    def on_union(self, name: str, x: np.ndarray) -> np.ndarray:
        """(G_i, M_i) -> (G, 21) on the common calendar and market list, NaN elsewhere."""
        d = self.designs[name]
        g = max(o + self.designs[n].grid.shape[0] for o, n in zip(self.offsets, JOINT, strict=True))
        z = np.full((g, len(self.union)), np.nan)
        o = self.offsets[JOINT.index(name)]
        for j, m in enumerate(self.markets[name]):
            z[o : o + d.grid.shape[0], self.union.index(m)] = np.where(
                d.p.mask[:, j], x[:, j], np.nan
            )
        return z


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-2"
    c.mkdir(parents=True, exist_ok=True)
    return c


def check(variant: str = "J") -> str:  # pragma: no cover - needs the cache
    """Checks 2 (real t) and 3 (dependence kept on the first 200 joint draws)."""
    jt = Joint()
    L = [f"# tally-2: checks before any rate ({variant}), {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
         "",
         "## Check 2: real t of each loaded design against the recorded t", "",
         "| Design | rows | first quarter offset | real t (vectorised) | recorded | ok |",
         "|---|---:|---:|---:|---:|---|"]  # fmt: skip
    ok_all = True
    for name, o in zip(JOINT, jt.offsets, strict=True):
        d = jt.designs[name]
        ok = abs(d.real_t - RECORDED_T[name]) < 1e-3
        ok_all &= ok
        L.append(f"| {name} | {len(d.p.y):,} | {o} | {d.real_t:+.4f} | {RECORDED_T[name]:+.3f} | "
                 f"{'yes' if ok else 'NO'} |")  # fmt: skip
    real = {n: jt.on_union(n, jt.designs[n].grid) for n in JOINT}
    draws: dict[str, list[np.ndarray]] = {n: [] for n in JOINT}
    for bi in range(8):
        b = jt.batch(bi, variant=variant)
        for n in JOINT:
            draws[n].append(b[n])
    dz = {n: np.concatenate(v, axis=2) for n, v in draws.items()}
    L += ["", "## Check 3: pooled dose correlation, real against the mean of 200 joint draws "
          "(5-95%)", "", "| Pair | real | joint draws mean | 5-95% | abs diff <= 0.10 |",
          "|---|---:|---:|---|---|"]  # fmt: skip
    pairs = {}
    for i, a in enumerate(JOINT):
        for b_ in JOINT[i + 1 :]:
            rr = pair_corr(real[a], real[b_])
            sim = np.array([pair_corr(jt.on_union(a, dz[a][:, :, k]),
                                      jt.on_union(b_, dz[b_][:, :, k]))
                            for k in range(dz[a].shape[2])])  # fmt: skip
            ok = abs(sim.mean() - rr) <= 0.10
            ok_all &= ok
            pairs[f"{a}-{b_}"] = [rr, float(sim.mean())]
            L.append(f"| {a}-{b_} | {rr:+.3f} | {sim.mean():+.3f} | {np.quantile(sim, 0.05):+.2f} "
                     f"to {np.quantile(sim, 0.95):+.2f} | {'yes' if ok else 'NO'} |")  # fmt: skip
    L += ["", f"All pass: **{'yes' if ok_all else 'NO'}**."]
    (cache_dir() / f"check-pairs-{variant}.json").write_text(json.dumps(pairs, indent=1))
    return "\n".join(L) + "\n"


def run(name: str, b0: int, b1: int, variant: str = "J") -> None:  # pragma: no cover
    """Joint batches b0 .. b1 - 1 for one gate (each batch's joint doses regenerated here); the
    IAAFT and nested S streams are the same for both variants (paired)."""
    jt = Joint()
    d = jt.designs[name]
    gi = JOINT.index(name)
    sy = pp.sd_y(d)
    out = cache_dir()
    t0 = time.time()
    for bi in range(b0, b1):
        f = out / f"{name}-{variant}-{bi:03d}.npz"
        if f.exists():
            continue
        dz = jt.batch(bi, variant=variant)[name]
        w0 = pp.row0(d, dz)
        sw = pp.resid_sd(d.p, w0)
        betas = np.vstack([pp.beta_for(r, sy, sw) for r in R2])
        rng_i = np.random.default_rng([SEED, gi, bi, 1])
        rng_s = np.random.default_rng([SEED, gi, bi, 2])
        z = pp.batch_stats(d, dz, betas, rng_i, rng_s, pp.N_IN)
        np.savez(f, betas=betas, sd_w=sw, **z)
        print(f"{name} {variant} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_joint(name: str, variant: str = "J") -> dict[str, np.ndarray]:  # pragma: no cover
    p8_guard(f"{name}-{variant}.npz")  # refuse P8-gate draws before touching the cache
    fs = sorted(cache_dir().glob(f"{name}-{variant}-[0-9][0-9][0-9].npz"))
    zs = [np.load(p8_guard(f)) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


def load_outside(name: str) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    """W39: panel-power-1's PS draws; W38, W57: tally-1's PS draws (local cache)."""
    if name == "W39":
        return pp.load_cell("W39", "PS")
    import hhcredit1 as hc

    fs = sorted((hc.cache() / "tally-1").glob(f"{name}-PS-[0-9][0-9][0-9].npz"))
    zs = [np.load(p8_guard(f)) for f in fs]
    return {k: np.concatenate([z[k] for z in zs], axis=1 if zs[0][k].ndim > 1 else 0)
            for k in zs[0].files}  # fmt: skip


# ------------------------------------------------------------------ the report


def readings(pj: Mapping[str, np.ndarray], po: Mapping[str, np.ndarray]) -> dict[str, Any]:
    """pj: joint designs' rule (d) booleans (len R2, N) on common draws; po: outside designs'
    booleans (len R1, n_i)."""
    allf = np.ones_like(next(iter(pj.values())), dtype=bool)
    for v in pj.values():
        allf &= ~v
    f5 = allf.mean(axis=1)
    f5i = np.prod([1 - v.mean(axis=1) for v in pj.values()], axis=0)
    f5_fine, f5i_fine = on_fine(f5, R2), on_fine(f5i, R2)
    p_out = {k: on_fine(v.mean(axis=1), R1) for k, v in po.items()}
    out: dict[str, Any] = {"F5": f5, "F5_ind": f5i, "curves": {}}
    for lab, f in (("main", combine(f5_fine, p_out, "main")),
                   ("S1", combine(f5_fine, p_out, "S1")),
                   ("S2", combine(f5_fine, p_out, "S2")),
                   ("five joint", f5_fine), ("five independent", f5i_fine),
                   ("main with five independent", combine(f5i_fine, p_out, "main"))):  # fmt: skip
        out["curves"][lab] = f
        out[lab] = {f"r{int(100 * (1 - lv))}": first_below(f, lv) for lv in LEVELS}
    return out


def boot(pj: Mapping[str, np.ndarray], po: Mapping[str, np.ndarray]) -> dict[str, list[float]]:
    rng = np.random.default_rng([SEED, 99])
    n = next(iter(pj.values())).shape[1]
    res: dict[str, list[float]] = {f"{k}_{t}": [] for k in ("main", "S2") for t in ("r90", "r95")}
    for _ in range(N_BOOT):
        idx = rng.integers(0, n, n)
        bj = {k: v[:, idx] for k, v in pj.items()}
        bo = {k: v[:, rng.integers(0, v.shape[1], v.shape[1])] for k, v in po.items()}
        rd = readings(bj, bo)
        for k in ("main", "S2"):
            for t in ("r90", "r95"):
                res[f"{k}_{t}"].append(rd[k][t])
    return {k: [float(np.quantile(v, q)) for q in (0.05, 0.5, 0.95)] for k, v in res.items()}


def fmt_r(r: float) -> str:
    return "> 4%" if math.isinf(r) else f"{100 * r:.2f}%"


def report_variant(variant: str) -> tuple[list[str], dict[str, Any]]:  # pragma: no cover
    cells = {n: load_joint(n, variant) for n in JOINT}
    ns = {n: c["t"].shape[1] for n, c in cells.items()}
    nmin = min(ns.values())
    cells = {n: {k: (v[:, :nmin] if v.ndim > 1 else v) for k, v in c.items()}
             for n, c in cells.items()}  # fmt: skip
    pj = {n: rule_d(c, need(n)) for n, c in cells.items()}
    oc = {n: load_outside(n) for n in OUTSIDE}
    po = {n: rule_d(c, need(n)) for n, c in oc.items()}
    rd = readings(pj, po)
    j: dict[str, Any] = {"joint": list(JOINT), "n_joint": nmin, "r2": list(R2), "r1": list(R1)}
    L = [f"## Variant {variant}", "",
         f"{nmin:,} joint draws of the five quarterly doses "
         "(one Fourier phase per frequency across all five gates), panel-power-1's PS fitter per "
         "gate, full rule (d). Rates in %.", "",
         "### Marginal rule (d) power per gate on the joint draws (tally-1's in brackets)", "",
         "| Design | " + " | ".join(f"r {100 * r:g}%" for r in R2) + " |",
         "|---|" + "---:|" * len(R2)]  # fmt: skip
    j["rates"] = {}
    for n in JOINT:
        rt = 100 * pj[n].mean(axis=1)
        j["rates"][n] = rt.tolist()
        cellsx = []
        for k, r in enumerate(R2):
            s = f"{rt[k]:.1f}"
            if r in SHOW_R:
                s += f" ({TALLY1[n][SHOW_R.index(r)]:.1f})"
            cellsx.append(s)
        L.append(f"| {n} | " + " | ".join(cellsx) + " |")
    # check 5: marginals vs tally-1 (difference SE from both binomials, n 1,000 each)
    L += ["", "Check 5 (marginals equal tally-1's within 3 SE of the difference at r 0.5 / 1 "
          "/ 2%): "]  # fmt: skip
    bad = []
    for n in JOINT:
        for r in SHOW_R[1:]:
            a = pj[n][R2.index(r)].mean()
            b = TALLY1[n][SHOW_R.index(r)] / 100
            se = math.sqrt(a * (1 - a) / nmin + b * (1 - b) / 1000)
            if abs(a - b) > 3 * se:
                bad.append(f"{n} at {100 * r:g}%: {100 * a:.1f} vs {100 * b:.1f}")
    L[-1] += "all within." if not bad else "outside: " + "; ".join(bad) + "."
    j["check5_outside"] = bad
    # size
    any0 = np.zeros(nmin, dtype=bool)
    for v in pj.values():
        any0 |= v[0]
    L += ["", "Size at r 0 (check 4): per gate " + ", ".join(
        f"{n} {100 * pj[n][0].mean():.1f}" for n in JOINT)
        + f"; P(at least one of the five passes | r 0) {100 * any0.mean():.1f}% "
        f"(independent would be {100 * (1 - rd['F5_ind'][0]):.1f}%)."]  # fmt: skip
    j["any_pass_r0"] = float(any0.mean())
    # dependence of t and passes
    L += ["", "### Dependence across the five (pairwise correlation across draws)", "",
          "| Pair | t at r 0 | t at r 1% | pass (d) at r 1% |", "|---|---:|---:|---:|"]  # fmt: skip
    i1 = R2.index(0.01)
    j["dep"] = {}
    for a_i, a in enumerate(JOINT):
        for b in JOINT[a_i + 1 :]:
            c0 = float(np.corrcoef(cells[a]["t"][0], cells[b]["t"][0])[0, 1])
            c1 = float(np.corrcoef(cells[a]["t"][i1], cells[b]["t"][i1])[0, 1])
            cp = float(np.corrcoef(pj[a][i1], pj[b][i1])[0, 1])
            j["dep"][f"{a}-{b}"] = [c0, c1, cp]
            L.append(f"| {a}-{b} | {c0:+.2f} | {c1:+.2f} | {cp:+.2f} |")
    # F5
    L += ["", "### The five: P(all five fail | r), joint against independent", "",
          "| | " + " | ".join(f"r {100 * r:g}%" for r in R2) + " |",
          "|---|" + "---:|" * len(R2),
          "| F5 joint (counted) | " + " | ".join(f"{x:.4f}" for x in rd["F5"]) + " |",
          "| F5 independent (product of marginals) | "
          + " | ".join(f"{x:.4f}" for x in rd["F5_ind"]) + " |",
          "| ratio joint / independent | "
          + " | ".join(f"{a / b:.2f}" if b > 0 else "-" for a, b in zip(rd["F5"], rd["F5_ind"],
                                                                         strict=True))
          + " |"]  # fmt: skip
    j["F5"], j["F5_ind"] = rd["F5"].tolist(), rd["F5_ind"].tolist()
    # readings
    L += ["", "### F(r) over all eight and r90 / r95", "",
          "| Reading | " + " | ".join(f"r {100 * r:g}%" for r in SHOW_R) + " | r90 | r95 |",
          "|---|" + "---:|" * len(SHOW_R) + "---:|---:|"]  # fmt: skip
    labels = {
        "main": "**main: five joint, W38 / W39 / W57 independent**",
        "S1": "S1: W57 bounded with the five (Frechet)",
        "S2": "S2: W57 bounded, W38 / W39 bounded with each other",
        "main with five independent": "reference: all eight independent (tally-1 reading 1)",
        "five joint": "S3: the five alone, joint",
        "five independent": "S3: the five alone, independent",
    }
    j["readings"] = {}
    for k, lab in labels.items():
        f = rd["curves"][k]
        vals = [float(f[R_FINE.index(r)]) for r in SHOW_R]
        L.append(f"| {lab} | " + " | ".join(f"{x:.4f}" for x in vals)
                 + f" | {fmt_r(rd[k]['r90'])} | {fmt_r(rd[k]['r95'])} |")  # fmt: skip
        j["readings"][k] = {"F": vals, **rd[k]}
    # post hoc (after check 5): marginals calibrated to tally-1's
    p_out = {k: on_fine(v.mean(axis=1), R1) for k, v in po.items()}
    cal = calibrate(on_fine(rd["F5"], R2), on_fine(rd["F5_ind"], R2),
                    [on_fine(TALLY1_D[n], R1) for n in JOINT])  # fmt: skip
    L += ["", "### Post hoc (after check 5 failed): the five's marginals calibrated to tally-1's",
          "", "tally-1's five marginals, times this variant's simulated joint / independent "
          "ratio of P(all five fail); no bootstrap.", "",
          "| Reading | " + " | ".join(f"r {100 * r:g}%" for r in SHOW_R) + " | r90 | r95 |",
          "|---|" + "---:|" * len(SHOW_R) + "---:|---:|"]  # fmt: skip
    j["calibrated"] = {}
    cal_rows = (
        ("five alone, calibrated", cal),
        ("main, calibrated", combine(cal, p_out, "main")),
        ("S2, calibrated", combine(cal, p_out, "S2")),
    )
    for k, f in cal_rows:
        vals = [float(f[R_FINE.index(r)]) for r in SHOW_R]
        r90, r95 = first_below(f, 0.10), first_below(f, 0.05)
        L.append(f"| {k} | " + " | ".join(f"{x:.4f}" for x in vals)
                 + f" | {fmt_r(r90)} | {fmt_r(r95)} |")  # fmt: skip
        j["calibrated"][k] = {"F": vals, "r90": r90, "r95": r95}
    b = boot(pj, po)
    j["boot"] = b
    L += ["", f"### S4: Monte Carlo error ({N_BOOT:,} bootstrap resamples; whole joint draws "
          "resampled; 5 / 50 / 95%)", "", "| Reading | r90 | r95 | r95 5-95% width |",
          "|---|---|---|---:|"]  # fmt: skip
    for k in ("main", "S2"):
        w = b[f"{k}_r95"][2] - b[f"{k}_r95"][0]
        r90s = " / ".join(fmt_r(x) for x in b[f"{k}_r90"])
        r95s = " / ".join(fmt_r(x) for x in b[f"{k}_r95"])
        L.append(f"| {k} | {r90s} | {r95s} | {100 * w:.2f} pts |")
    w = b["main_r95"][2] - b["main_r95"][0]
    L += ["", f"MC error target (main r95 5-95% width <= 0.20 points): "
          f"**{'met' if w <= 0.002 + 1e-12 else 'NOT met'}** ({100 * w:.2f})."]  # fmt: skip
    j["target_met"] = bool(w <= 0.002 + 1e-12)
    return L, j


def report() -> tuple[str, dict[str, Any]]:  # pragma: no cover - needs the cache
    L = [f"# tally-2: results, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", "",
         "Card `research/cards/tally-2.md` (with its addendum). J2 = post hoc filled joint draw "
         "(passes check 3; the headline if checks 4 and 5 pass), J = the card's zero-filled joint "
         "draw (check 3 failed: dilutes W55-W56 and W53-W56). Paired: same phase, IAAFT and "
         "nested-S streams.", ""]  # fmt: skip
    j: dict[str, Any] = {}
    for v in ("J2", "J"):
        lv, jv = report_variant(v)
        L += [*lv, ""]
        j[v] = jv
    return "\n".join(L) + "\n", j


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        v = argv[1] if len(argv) > 1 else "J"
        f = RESULTS / ("tally-2-check.md" if v == "J" else f"tally-2-check-{v}.md")
        f.write_text(check(v))
        print(f.read_text())
    elif cmd == "run":
        run(argv[1], int(argv[2]), int(argv[3]), argv[4] if len(argv) > 4 else "J")
    elif cmd == "report":
        text, j = report()
        (RESULTS / "tally-2.md").write_text(text)
        (RESULTS / "tally-2.json").write_text(json.dumps(j, indent=1, default=str) + "\n")
        print(text)
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
