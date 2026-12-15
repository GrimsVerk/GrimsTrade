"""Lane panel-power-1: power of the adopted panel gate rule against a planted lag-0 slope on the
real designs of W39, W55, W56 (and W53) (research/cards/panel-power-1.md; card pushed before
this script's first run).

Every row (market i, period d) of every fit (k = 0, the 40 shifted calendars, the 40 IAAFT and
the nested S surrogate fits) gets y' = y + beta x D(i, d), D the planted dose of the draw at the
row's own period. By Frisch-Waugh the fit on y' has b(beta) = b_y + beta b_D and DK variance
A + 2 beta B + beta^2 C, so one pass per fit gives t at every beta (`dk_lin`, `t_at`). beta is
set per draw so the planted term has partial R^2 r against the real outcome net of the k = 0
controls and dummies.

Cells: PS = shared-phase surrogates of the real dose (the earlier lanes' seed streams), PI =
independent-phase surrogates, PB = the real dose after removing the real fit (one world).
Design loading is copied from shift-wave-2 (`research/lib/shiftwave2.py` on branch
`shift-wave-2`, PR #342), with W53 added. Methods study only: no strategy, no gate. Cached
files are untrusted: run with `python -I`.

    uv run python -I research/lib/panelpower1.py check            # code check -> results file
    uv run python -I research/lib/panelpower1.py time W56         # 5-draw timing, no rates
    uv run python -I research/lib/panelpower1.py run W56 PS 1000  # draws -> cache (checkpointed)
    uv run python -I research/lib/panelpower1.py pb W56           # anchor on the real dose
    uv run python -I research/lib/panelpower1.py report           # -> results/panel-power-1.md

Pure functions are tested offline in tests/test_panelpower1.py.
"""

from __future__ import annotations

import json
import math
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import paneldksize1 as pdk  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 9348
GATES = ("W39", "W55", "W56", "W53")
MAIN = ("W39", "W55", "W56")
R_GRID = (0.0, 0.0025, 0.005, 0.01, 0.02, 0.04)
PB_GRID = tuple(round(0.0005 * i, 4) for i in range(121))  # 0 .. 6%
BATCH = 25
N_SURR = 40
IAAFT_ROUNDS = 30
N_IN = 1000
RANK_NEED = 2
SIZE_LINE = 5.9
LEAK = 0.3
KEYS = ("b", "t", "rS", "rI", "s95", "rP")  # per draw and r: b, t, ranks, S 95% abs t, S rank


# ------------------------------------------------------------------ pure pieces


def info_ratio(r: float) -> float:
    """Annual information ratio of a linear one-year timing position whose correlation with
    the next one-year return is sqrt(r) (Gaussian: rho / sqrt(1 + rho^2))."""
    rho = math.sqrt(r)
    return rho / math.sqrt(1 + rho * rho)


def beta_for(r: float, sd_y: float, sd_w: np.ndarray, sign: int = -1) -> np.ndarray:
    """Planted slope giving the planted term partial R^2 r against residual SD sd_y."""
    if r <= 0:
        return np.zeros_like(sd_w)
    out: np.ndarray = sign * math.sqrt(r / (1 - r)) * sd_y / sd_w
    return out


def _cross(g: np.ndarray, h: np.ndarray, lags: int) -> np.ndarray:
    """Bartlett-weighted DK cross product of period score sums g, h (P, J):
    sum g h + sum_l w_l (g[l:] h[:-l] + h[l:] g[:-l]); (g, g) is the DK variance's sum."""
    v = (g * h).sum(axis=0)
    for lag in range(1, lags + 1):
        wl = 1 - lag / (lags + 1)
        v = v + wl * ((g[lag:] * h[:-lag]).sum(axis=0) + (h[lag:] * g[:-lag]).sum(axis=0))
    out: np.ndarray = v
    return out


@dataclass
class Lin:
    """Pieces of a DK fit on y + beta w: b = by + beta bw, V = A + 2 beta B + beta^2 C."""

    by: np.ndarray
    bw: np.ndarray
    sxx: np.ndarray
    a: np.ndarray
    b: np.ndarray
    c: np.ndarray

    def t(self, beta: np.ndarray | float) -> np.ndarray:
        bb = self.by + beta * self.bw
        v = self.a + 2 * beta * self.b + beta * beta * self.c
        out: np.ndarray = np.where(v > 0, bb * self.sxx / np.sqrt(np.where(v > 0, v, 1.0)), np.nan)
        return out

    def coef(self, beta: np.ndarray | float) -> np.ndarray:
        out: np.ndarray = self.by + beta * self.bw
        return out


def dk_lin(p: g5.Panel, k: int, x: np.ndarray, w: np.ndarray) -> Lin:
    """x (n_k, J) dose values on the rows kept at shift k; w (n_k, J) or (n_k, 1) the planted
    term per unit beta on the same rows. Same statistic as gatenull5.dk_t on y + beta w."""
    s = g5.sub(p, k)
    q = s.q
    y = p.y[s.keep][:, None]
    xt = x - q @ (q.T @ x)
    yt = y - q @ (q.T @ y)
    wt = w - q @ (q.T @ w)
    sxx = (xt * xt).sum(axis=0)
    by = (xt * yt).sum(axis=0) / sxx
    bw = (xt * wt).sum(axis=0) / sxx
    ay = xt * (yt - xt * by)
    aw = xt * (wt - xt * bw)
    gy = np.zeros((s.np_, ay.shape[1]))
    gw = np.zeros((s.np_, aw.shape[1]))
    np.add.at(gy, s.p0, ay)
    np.add.at(gw, s.p0, aw)
    return Lin(by, bw, sxx, _cross(gy, gy, p.lags), _cross(gy, gw, p.lags), _cross(gw, gw, p.lags))


def planted_rows(p: g5.Panel, dz: np.ndarray, k: int) -> np.ndarray:
    """The planted dose at the row's own period d for the rows kept at shift k: (n_k, S)."""
    s = g5.sub(p, k)
    out: np.ndarray = dz[p.d[s.keep] - p.q0, p.mk[s.keep]]
    return out


def resid_sd(p: g5.Panel, v: np.ndarray) -> np.ndarray:
    """RMS of v (n_0, J) residualised on the k = 0 controls and dummies."""
    q = g5.sub(p, 0).q
    vt = v - q @ (q.T @ v)
    out: np.ndarray = np.sqrt((vt * vt).mean(axis=0))
    return out


def rank_pred(t: np.ndarray, plac: np.ndarray, sign: int = -1) -> np.ndarray:
    """1 + placebos strictly beyond t on the predicted side; t (...), plac (..., K)."""
    if sign < 0:
        out: np.ndarray = 1 + (plac < t[..., None]).sum(axis=-1)
    else:
        out = 1 + (plac > t[..., None]).sum(axis=-1)
    return out


def rules(z: Mapping[str, np.ndarray], sign: int = -1) -> dict[str, np.ndarray]:
    """Booleans per (r, draw) for the card's rules (a)-(f). z: b, t, rS (shifted rank), rI
    (IAAFT rank, 0 = not computed), s95 (nested S 95% abs t, NaN = not computed), rP (rank
    among the first 40 nested S, 0 = not computed)."""
    tt = (z["b"] * sign > 0) & (z["t"] * sign >= 2.0)
    sh = z["rS"] <= RANK_NEED
    ia = (z["rI"] >= 1) & (z["rI"] <= RANK_NEED)
    sk = np.abs(z["t"]) > np.where(np.isnan(z["s95"]), np.inf, z["s95"])
    pr = (z["rP"] >= 1) & (z["rP"] <= RANK_NEED)
    return {
        "a": tt,
        "b": tt & sh,
        "c": tt & sh & ia,
        "d": tt & sh & ia & sk,
        "e": tt & sk,
        "f": tt & sh & pr,
    }


def interp_r(rates: Sequence[float], grid: Sequence[float], level: float) -> float:
    """Smallest r at which the rate reaches `level`, linear in sqrt(r) between grid points;
    inf if never reached; 0 if reached at the first point."""
    if rates[0] >= level:
        return float(grid[0])
    for i in range(1, len(grid)):
        if rates[i] >= level:
            x0, x1 = math.sqrt(grid[i - 1]), math.sqrt(grid[i])
            f = (level - rates[i - 1]) / (rates[i] - rates[i - 1])
            return float((x0 + f * (x1 - x0)) ** 2)
    return math.inf


def rate(x: np.ndarray) -> tuple[float, float]:
    p = float(np.mean(x))
    return 100 * p, 100 * math.sqrt(max(p * (1 - p), 0.0) / len(x))


def paired(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    d = 100 * (a.astype(float) - b.astype(float))
    return float(d.mean()), float(d.std(ddof=1) / math.sqrt(len(d)))


def first_stable(passes: Sequence[bool], grid: Sequence[float]) -> float:
    """Smallest grid value from which every later value passes (inf if the last fails)."""
    out = math.inf
    for v, ok in zip(reversed(grid), reversed(passes), strict=True):
        if not ok:
            break
        out = v
    return float(out)


# ------------------------------------------------------------------ the designs (need the cache)


@dataclass
class Design:
    name: str
    p: g5.Panel
    grid: np.ndarray  # (G, M) real dose
    demeaned: bool
    shifts: tuple[int, ...]
    s_seed: list[int]
    s_file: Path
    si_seed: list[int]
    si_file: Path | None
    real_t: float = math.nan


def load(name: str) -> Design:  # pragma: no cover - needs the cache
    """shiftwave2.load (shift-wave-2, PR #342), with W53 and the SI streams added."""
    import hhcredit1 as hc
    import panelsnull2 as ps2

    if name == "W39":
        import dksmallt1 as dks

        dd = dks.load_design("W39")
        g = ps2.load_gate("W39")
        d = Design(name, dd.p, dd.grid, False, tuple(g.shifts), [ps2.SEED, 1, 1],
                   ps2.cache_dir() / "W39-S.npz", [SEED, 39, 4], None)  # fmt: skip
    else:
        gp = pdk.load_gate(name)
        gi = pdk.GATES.index(name)
        cd = hc.cache() / "panel-dk-size-1"
        d = Design(name, gp.p, gp.grid, True, tuple(hc.SHIFTS), [pdk.SEED, gi, 1],
                   cd / f"{name}-S.npz", [pdk.SEED, gi, 4], cd / f"{name}-SI.npz")  # fmt: skip
    x = row0(d, d.grid[:, :, None])
    d.real_t = float(g5.dk_t(d.p, 0, x)[1][0])
    return d


def row0(d: Design, dz: np.ndarray) -> np.ndarray:
    return g5.row_values(d.p, dz, 0)


def outer_batches(d: Design, cell: str, n: int) -> list[np.ndarray]:  # pragma: no cover
    rng = np.random.default_rng(d.s_seed if cell == "PS" else d.si_seed)
    return [
        pdk.shared_phase(
            rng, d.grid, d.p.mask, min(BATCH, n - a), demeaned=d.demeaned, shared=cell == "PS"
        )  # fmt: skip
        for a in range(0, n, BATCH)
    ]


def sd_y(d: Design) -> float:
    return float(resid_sd(d.p, d.p.y[g5.sub(d.p, 0).keep][:, None])[0])


def batch_stats(
    d: Design, dz: np.ndarray, betas: np.ndarray, rng_i: np.random.Generator,
    rng_s: np.random.Generator, n_in: int, need_all: bool = False,
) -> dict[str, np.ndarray]:  # fmt: skip
    """Per (r, draw) summaries for one batch of planted doses dz (G, M, s); betas (R, s) are
    the planted slopes on the draws' own beta scale (y' = y + beta x D)."""
    p = d.p
    s = dz.shape[2]
    nr = betas.shape[0]
    w0 = row0(d, dz)
    l0 = dk_lin(p, 0, w0, w0)
    t0 = l0.t(betas)  # (R, s)
    b0 = l0.coef(betas)
    sh = np.empty((nr, s, len(d.shifts)))
    for i, k in enumerate(d.shifts):
        lk = dk_lin(p, k, g5.row_values(p, dz, k), planted_rows(p, dz, k))
        sh[:, :, i] = lk.t(betas)
    out = {
        "b": b0,
        "t": t0,
        "rS": rank_pred(t0, sh),
        "rI": np.zeros((nr, s), dtype=int),
        "s95": np.full((nr, s), np.nan),
        "rP": np.zeros((nr, s), dtype=int),
    }
    passes = (b0 < 0) & (t0 <= -2.0)
    need = np.arange(s) if need_all else np.flatnonzero(passes.any(axis=0))
    if len(need):
        sur = pdk.surrogate_rows(rng_i, p, dz[:, :, need], N_SURR, IAAFT_ROUNDS)
        keep = g5.sub(p, 0).keep
        xs = sur[keep].reshape(len(keep), len(need) * N_SURR)
        li = dk_lin(p, 0, xs, np.repeat(w0[:, need], N_SURR, axis=1))
        bt = np.repeat(betas[:, need], N_SURR, axis=1)
        ti = li.t(bt).reshape(nr, len(need), N_SURR)
        out["rI"][:, need] = rank_pred(t0[:, need], ti)
        for j in need:
            gj = np.where(p.mask, dz[:, :, j], np.nan)
            ns = pdk.shared_phase(rng_s, gj, p.mask, n_in, demeaned=d.demeaned)
            ln = dk_lin(p, 0, row0(d, ns), w0[:, j : j + 1])
            tn = ln.t(betas[:, j : j + 1])  # (R, n_in)
            out["s95"][:, j] = np.quantile(np.abs(tn), 0.95, axis=1)
            out["rP"][:, j] = rank_pred(t0[:, j], tn[:, :N_SURR])
    return out


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "panel-power-1"
    c.mkdir(parents=True, exist_ok=True)
    return c


def run(name: str, cell: str, n: int, n_in: int = N_IN, tag: str = "") -> None:  # pragma: no cover
    d = load(name)
    gi = GATES.index(name)
    ci = {"PS": 1, "PI": 2}[cell]
    sy = sd_y(d)
    xr = row0(d, d.grid[:, :, None])[:, 0]
    out = cache_dir()
    t0 = time.time()
    for bi, dz in enumerate(outer_batches(d, cell, n)):
        f = out / f"{name}-{cell}{tag}-{bi:03d}.npz"
        if f.exists():
            continue
        w0 = row0(d, dz)
        sw = resid_sd(d.p, w0)
        betas = np.vstack([beta_for(r, sy, sw) for r in R_GRID])
        rng_i = np.random.default_rng([SEED, gi, ci, bi, 1])
        rng_s = np.random.default_rng([SEED, gi, ci, bi, 2])
        z = batch_stats(d, dz, betas, rng_i, rng_s, n_in)
        corr = np.array([np.corrcoef(w0[:, j], xr)[0, 1] for j in range(w0.shape[1])])
        np.savez(f, betas=betas, sd_w=sw, corr=corr, **z)
        print(f"{name} {cell} batch {bi} {time.time() - t0:.0f}s", flush=True)


def load_cell(name: str, cell: str, tag: str = "") -> dict[str, np.ndarray]:  # pragma: no cover
    fs = sorted(cache_dir().glob(f"{name}-{cell}{tag}-[0-9][0-9][0-9].npz"))
    zs = [np.load(p8_guard(f)) for f in fs]
    if not zs:
        return {}
    out = {}
    for k in zs[0].files:
        ax = 0 if zs[0][k].ndim == 1 else 1
        out[k] = np.concatenate([z[k] for z in zs], axis=ax)
    return out


def pb(name: str) -> dict[str, Any]:  # pragma: no cover - needs the cache
    """Anchor: the real dose, real fit removed, beta_r x D planted on a fine grid."""
    d = load(name)
    gi = GATES.index(name)
    dz = d.grid[:, :, None]
    w0 = row0(d, dz)
    b_hat = float(dk_lin(d.p, 0, w0, w0).by[0])
    sw = resid_sd(d.p, w0)
    sy0 = sd_y(d)
    # the outcome after removing the real fit: its residual SD (for beta) is sd(y~ - b_hat x~)
    q = g5.sub(d.p, 0).q
    yt = d.p.y[g5.sub(d.p, 0).keep] - b_hat * w0[:, 0]
    yt = yt - q @ (q.T @ yt)
    sy = float(np.sqrt((yt * yt).mean()))
    br = np.array([beta_for(r, sy, sw)[0] for r in PB_GRID])
    betas = (br - b_hat)[:, None]
    rng_i = np.random.default_rng([SEED, gi, 9, 1])
    z = _pb_stats(d, dz, betas, rng_i)
    rl = rules(z)
    real_r = float(b_hat**2 * sw[0] ** 2 / sy0**2)
    res = {
        "b_hat": b_hat, "real_t": d.real_t, "sd_y": sy0, "sd_y0": sy, "sd_d": float(sw[0]),
        "real_partial_r2": real_r,
        "grid": list(PB_GRID), "t": z["t"][:, 0].tolist(), "rS": z["rS"][:, 0].tolist(),
        "rI": z["rI"][:, 0].tolist(), "s95": z["s95"][:, 0].tolist(),
        "rP": z["rP"][:, 0].tolist(),
        "first": {k: first_stable(list(v[:, 0]), PB_GRID) for k, v in rl.items()},
    }  # fmt: skip
    (cache_dir() / f"{name}-PB.json").write_text(json.dumps(res, indent=1))
    return res


def _pb_stats(
    d: Design, dz: np.ndarray, betas: np.ndarray, rng_i: np.random.Generator
) -> dict[str, np.ndarray]:  # pragma: no cover - needs the cache
    """batch_stats for the real dose, with the nested S drawn on the earlier lanes' stream
    (1,000 S draws of the real dose, batches of 25, as stored)."""
    p = d.p
    nr = betas.shape[0]
    w0 = row0(d, dz)
    l0 = dk_lin(p, 0, w0, w0)
    t0, b0 = l0.t(betas), l0.coef(betas)
    sh = np.empty((nr, 1, len(d.shifts)))
    for i, k in enumerate(d.shifts):
        lk = dk_lin(p, k, g5.row_values(p, dz, k), planted_rows(p, dz, k))
        sh[:, :, i] = lk.t(betas)
    sur = pdk.surrogate_rows(rng_i, p, dz, N_SURR, IAAFT_ROUNDS)
    keep = g5.sub(p, 0).keep
    li = dk_lin(p, 0, sur[keep].reshape(len(keep), N_SURR), np.repeat(w0, N_SURR, axis=1))
    ti = li.t(np.repeat(betas, N_SURR, axis=1)).reshape(nr, 1, N_SURR)
    ns = np.concatenate(outer_batches(d, "PS", N_IN), axis=2)
    ln = dk_lin(p, 0, row0(d, ns), w0)
    tn = ln.t(betas)  # (R, N_IN)
    return {
        "b": b0, "t": t0, "rS": rank_pred(t0, sh), "rI": rank_pred(t0, ti),
        "s95": np.quantile(np.abs(tn), 0.95, axis=1)[:, None],
        "rP": rank_pred(t0, tn[:, None, :N_SURR]),
    }  # fmt: skip


def check() -> str:  # pragma: no cover - needs the cache
    lines = [
        f"# panel-power-1: code check (before any draw), {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
        "| Gate | real t (vectorised) | linear t at beta 0 = dk_t, k 0 and 40 shifts (max abs "
        "diff) | planted t = dk_t on explicit y' (max abs diff) | first 1,000 S t = stored | "
        "first 500 SI t = stored | passes |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    ok_all = True
    for name in GATES:
        d = load(name)
        p = d.p
        dz = np.concatenate(outer_batches(d, "PS", 1000), axis=2)
        st = dk_lin(p, 0, row0(d, dz), row0(d, dz)).t(0.0)
        sd = float(np.max(np.abs(st - np.load(p8_guard(d.s_file))["t"][:1000])))
        if d.si_file is not None and d.si_file.exists():
            dzi = np.concatenate(outer_batches(d, "PI", 500), axis=2)
            sti = dk_lin(p, 0, row0(d, dzi), row0(d, dzi)).t(0.0)
            si = float(np.max(np.abs(sti - np.load(p8_guard(d.si_file))["t"][:500])))
        else:
            si = math.nan
        # linear form against dk_t, at beta 0 and on an explicit planted outcome
        x5 = dz[:, :, :5]
        diff0 = 0.0
        diffp = 0.0
        beta = -0.7
        for k in (0, *d.shifts):
            xk = g5.row_values(p, x5, k)
            wk = planted_rows(p, x5, k)
            lk = dk_lin(p, k, xk, wk)
            diff0 = max(diff0, float(np.max(np.abs(lk.t(0.0) - g5.dk_t(p, k, xk)[1]))))
            yk = p.y[g5.sub(p, k).keep][:, None] + beta * wk
            diffp = max(diffp, float(np.max(np.abs(lk.t(beta) - g5.dk_t(p, k, xk, yk)[1]))))
        ok = sd < 1e-8 and diff0 < 1e-9 and diffp < 1e-9 and (math.isnan(si) or si < 1e-8)
        ok_all &= ok
        lines.append(
            f"| {name} | {d.real_t:+.4f} | {diff0:.1e} | {diffp:.1e} | {sd:.1e} | "
            f"{'-' if math.isnan(si) else f'{si:.1e}'} | **{'yes' if ok else 'NO'}** |"
        )
    lines += ["", f"All pass: **{'yes' if ok_all else 'NO'}**."]
    return "\n".join(lines) + "\n"


def timing(name: str) -> None:  # pragma: no cover - needs the cache
    d = load(name)
    dz = outer_batches(d, "PS", 5)[0]
    sy = sd_y(d)
    sw = resid_sd(d.p, row0(d, dz))
    betas = np.vstack([beta_for(r, sy, sw) for r in R_GRID])
    for n_in in (500, 1000):
        t0 = time.time()
        batch_stats(d, dz, betas, np.random.default_rng(1), np.random.default_rng(2), n_in,
                    need_all=True)  # fmt: skip
        print(f"{name} N_IN {n_in}: {(time.time() - t0) / 5:.2f} s per draw (all nested)")


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[0]
    if cmd == "check":
        (RESULTS / "panel-power-1-check.md").write_text(check())
        print((RESULTS / "panel-power-1-check.md").read_text())
    elif cmd == "time":
        timing(argv[1])
    elif cmd == "run":
        run(argv[1], argv[2], int(argv[3]), int(argv[4]) if len(argv) > 4 else N_IN)
    elif cmd == "pb":
        print(json.dumps(pb(argv[1])["first"]))
    elif cmd == "report":
        import panelpower1_report as rep

        (RESULTS / "panel-power-1.md").write_text(rep.report())
    else:
        raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
