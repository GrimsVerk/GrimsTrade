"""Lane tally-bond-indep-1, part B: an INDEPENDENT re-computation of W70's rule (d) draws in
tally-3 / tally-6's joint bond draw J2 (research/cards/tally-bond-indep-1.md; card pushed before
this script's first run).

Written fresh from the definitions. It does not import or call the code under check
(`panelpower1`, `tally1`-`tally6`, `tallyjoint1`, `tallyjoint2*`, `gatenull5`, `paneldksize1`'s
statistics) for anything that carries a sign, a rank, a rule or a tally. What it shares with the
code path (sign-free inputs, so the comparison is per draw): W70's rows, outcome and dose from
the gate's own code (built as `zccurve1gate.main` builds them); the J2 filled stack of the five
bond doses (read from `tally3.BondJoint`, data only: the stack, its offsets and column blocks);
the IAAFT generator `gatenull6.iaaft_batch` and the shared-phase generator
`paneldksize1.shared_phase`, on the code path's seed streams. W70's J2 dose draw is rebuilt here
from the stack and must equal the code path's draw.

Conventions (all fresh): the outcome keeps the gate's own orientation (no flip); `side` is the
gate's predicted sign of b (W70: +1, research/zc-curve-1.md and zccurve1gate.py: "Predicted
b > 0"); the plant is y' = y + side sqrt(r / (1 - r)) (sd_y / sd_D) D at the row's own month;
rule (d) asks side b > 0, side t >= 2, shifted rank <= 2, IAAFT rank in 1..2, |t| above the
nested S 95% |t| quantile; ranks count placebos strictly beyond t on `side`.

    uv run python -I research/lib/tallybondindep1_indep.py real        # DK t against the gate's
    uv run python -I research/lib/tallybondindep1_indep.py run 0 40    # J2 batches -> cache

Pure functions are tested offline in tests/test_tallybondindep1.py. Cached files are untrusted
downloads: run with `python -I`.
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

# ------------------------------------------------------------------ settings (from the cards)

R_GRID = (0.0, 0.0025, 0.005, 0.0075, 0.01, 0.0125, 0.015, 0.02, 0.03, 0.04)  # tally-2's grid
FINE = tuple(round(0.0001 * i, 4) for i in range(401))  # 0 .. 4% by 0.01%
SIDE_W70 = 1  # W70 predicted b > 0 (research/zc-curve-1.md)
LAGS_W70 = 18  # inflmemxc1.LAGS
SHIFTS_W70 = tuple(range(25, 104, 2))  # earlier-dose calendars k = 25, 27, .., 103
N_IAAFT = 40
IAAFT_ROUNDS = 30
N_NESTED = 1000
RANK_NEED = 2
BATCH = 25
# the code path's seed streams (tally3: SEED 3623; joint draw [SEED, 50, batch]; W70 is gate
# index 5 of (W41, W41n, W50, W63, W66, W70, ...): IAAFT [SEED, 5, batch, 1], S [.., 2])
SEED_T3 = 3623
STREAM_JOINT = 50
GI_W70 = 5
DOSE_BLOCK = "W66"  # W70 uses W66's dose (zccurve1gate: "Dose: W66's, unchanged")


# ------------------------------------------------------------------ pure pieces: the statistic


def basis(c: np.ndarray) -> np.ndarray:
    """Orthonormal basis (n, p) of the columns of c (full column rank)."""
    q, _ = np.linalg.qr(c)
    out: np.ndarray = q
    return out


def resid(q: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Least-squares residual of v (n,) or (n, J) on the span of q."""
    out: np.ndarray = v - q @ (q.T @ v)
    return out


def period_sums(sc: np.ndarray, per: np.ndarray) -> np.ndarray:
    """(P, J) sums of the rows of sc (n, J) within each integer period, on the full calendar
    min(per) .. max(per) (zeros where a period has no row)."""
    p0 = np.asarray(per) - np.min(per)
    order = np.argsort(p0, kind="stable")
    ps = p0[order]
    starts = np.flatnonzero(np.r_[True, ps[1:] != ps[:-1]])
    g = np.zeros((int(ps[-1]) + 1, sc.shape[1]))
    g[ps[starts]] = np.add.reduceat(sc[order], starts, axis=0)
    return g


def dk_t(
    xt: np.ndarray, yt: np.ndarray, per: np.ndarray, lags: int
) -> tuple[np.ndarray, np.ndarray]:
    """(b, t) of y on x with controls absorbed (xt, yt already residualised on them), with a
    Driscoll-Kraay variance: per-period sums of the scores xt e, Bartlett weights 1 - l/(L+1).
    xt, yt: (n, J) (broadcast against each other)."""
    x2 = xt if xt.ndim == 2 else xt[:, None]
    y2 = yt if yt.ndim == 2 else yt[:, None]
    x2, y2 = np.broadcast_arrays(x2, y2)
    sxx = (x2 * x2).sum(axis=0)
    b = (x2 * y2).sum(axis=0) / sxx
    g = period_sums(x2 * (y2 - x2 * b), per)
    v = (g * g).sum(axis=0)
    for lag in range(1, lags + 1):
        v = v + 2.0 * (1.0 - lag / (lags + 1)) * (g[lag:] * g[:-lag]).sum(axis=0)
    se = np.sqrt(np.where(v > 0, v, np.nan)) / sxx
    return b, b / se


def plant_beta(r: float, sd_y: float, sd_d: np.ndarray, side: int) -> np.ndarray:
    """Planted slope with partial R^2 r against residual SD sd_y, on the predicted side."""
    if r <= 0:
        return np.zeros_like(np.asarray(sd_d, dtype=float))
    out: np.ndarray = side * math.sqrt(r / (1.0 - r)) * sd_y / np.asarray(sd_d, dtype=float)
    return out


def beyond(t: np.ndarray, plac: np.ndarray, side: int) -> np.ndarray:
    """1 + number of placebos (last axis) strictly beyond t on the predicted side."""
    tt = np.asarray(t)[..., None]
    out: np.ndarray = 1 + ((plac * side) > (tt * side)).sum(axis=-1)
    return out


def rule_d(
    b: np.ndarray, t: np.ndarray, r_s: np.ndarray, r_i: np.ndarray, s95: np.ndarray,
    side: int, need: int,
) -> np.ndarray:  # fmt: skip
    """Adopted panel rule (d) on the predicted side; r_i 0 and s95 NaN mean not computed."""
    tt = (side * b > 0) & (side * t >= 2.0)
    sh = r_s <= need
    ia = (r_i >= 1) & (r_i <= RANK_NEED)
    sk = np.abs(t) > np.where(np.isnan(s95), np.inf, s95)
    out: np.ndarray = tt & sh & ia & sk
    return out


# ------------------------------------------------------------------ pure pieces: the tally


def all_fail_share(passes: Sequence[np.ndarray]) -> np.ndarray:
    """Share of draws in which every gate fails, per r: passes are (R, N) booleans on the same
    joint draws."""
    fail = np.ones_like(passes[0], dtype=bool)
    for p in passes:
        fail = fail & ~np.asarray(p, dtype=bool)
    out: np.ndarray = fail.mean(axis=1)
    return out


def to_fine(vals: Sequence[float], grid: Sequence[float]) -> np.ndarray:
    """Values on the fine grid, linear in sqrt(r) between grid points (flat beyond the end)."""
    sq = [math.sqrt(g) for g in grid]
    out = []
    for f in FINE:
        s = math.sqrt(f)
        if s <= sq[0]:
            out.append(float(vals[0]))
            continue
        if s >= sq[-1]:
            out.append(float(vals[-1]))
            continue
        i = next(j for j in range(1, len(sq)) if sq[j] >= s)
        w = (s - sq[i - 1]) / (sq[i] - sq[i - 1])
        out.append(float(vals[i - 1] + w * (vals[i] - vals[i - 1])))
    return np.array(out)


def first_under(f: Sequence[float], level: float) -> float:
    """First fine r with f below level; inf if none."""
    for r, v in zip(FINE, f, strict=True):
        if v < level:
            return float(r)
    return math.inf


# ------------------------------------------------------------------ pure pieces: the J2 draw


def phase_draw(rng: np.random.Generator, z: np.ndarray, s: int) -> np.ndarray:
    """(G, C, s): every column of the stacked, centred z (G, C) with one uniform random phase per
    Fourier frequency shared by all columns (0 at frequency 0 and, for even G, Nyquist)."""
    g = z.shape[0]
    f = np.fft.rfft(z, axis=0)
    th = rng.uniform(0, 2 * np.pi, (f.shape[0], 1, s))
    th[0] = 0.0
    if g % 2 == 0:
        th[-1] = 0.0
    out: np.ndarray = np.fft.irfft(f[:, :, None] * np.exp(1j * th), n=g, axis=0)
    return out


def remap_demean(x: np.ndarray, grid: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """x (G, M, s) read at each market's defined periods, rank-remapped to its real values
    (grid), then each period minus the mean over the markets defined in it; NaN elsewhere."""
    gi, nm, s = x.shape
    out = np.full((gi, nm, s), np.nan)
    for m in range(nm):
        rows = np.flatnonzero(mask[:, m])
        if not len(rows):
            continue
        vals = np.sort(grid[rows, m])
        for j in range(s):
            out[rows[np.argsort(x[rows, m, j], kind="quicksort")], m, j] = vals
    cnt = mask.sum(axis=1)
    tot = np.where(mask[:, :, None], out, 0.0).sum(axis=1)
    mean = tot / np.maximum(cnt, 1)[:, None]
    res: np.ndarray = np.where(mask[:, :, None], out - mean[:, None, :], np.nan)
    return res


# ------------------------------------------------------------------ the gate (needs the cache)


@dataclass
class Gate:
    countries: list[str]  # dose grid columns (sorted, with a dose)
    m0: int  # first dose month (grid row 0)
    grid: np.ndarray  # (G, M) real dose, NaN where undefined
    mask: np.ndarray
    ci: np.ndarray  # (n,) grid column of each row
    m: np.ndarray  # (n,) row month (dose month at k = 0 and DK period)
    y: np.ndarray  # (n,) 12-month relative trade excess, gate's own orientation
    ctrl: np.ndarray  # (n, 2) c12, c36
    rows: list[tuple[str, int, float, float, float]]
    dose: dict[str, dict[int, float]]


def gate_from(rows: Sequence[Sequence[object]], dose: Mapping[str, Mapping[int, float]]) -> Gate:
    """Arrays of a gate built by inflmemxc1.rows_for: rows (i, m, y, c12, c36), dose D(i, m)."""
    countries = sorted(c for c in dose if dose[c])
    ms = [m for c in countries for m in dose[c]]
    m0, m1 = min(ms), max(ms)
    grid = np.full((m1 - m0 + 1, len(countries)), np.nan)
    for j, c in enumerate(countries):
        for m, v in dose[c].items():
            grid[m - m0, j] = v
    col = {c: j for j, c in enumerate(countries)}
    rs = [(str(r[0]), int(str(r[1])), float(str(r[2])), float(str(r[3])), float(str(r[4])))
          for r in rows]  # fmt: skip
    return Gate(
        countries=countries, m0=m0, grid=grid, mask=~np.isnan(grid),
        ci=np.array([col[r[0]] for r in rs]), m=np.array([r[1] for r in rs]),
        y=np.array([r[2] for r in rs]), ctrl=np.array([[r[3], r[4]] for r in rs]),
        rows=rs, dose={c: dict(v) for c, v in dose.items()},
    )  # fmt: skip


def load_gate() -> Gate:  # pragma: no cover - needs the cache
    """W70 built by the gate's own code, as zccurve1gate.main builds it."""
    import inflmemxc1 as ix
    import wide39 as w39
    import zccurve1 as zc
    import zccurve1gate as zg
    from wide30 import detrend

    cpi, _ex, _ly, sr = ix.load()
    curves = {c: zc.curve(c) for c in zg.WITH_US}
    own = {c: detrend(w39.country_unc(cpi[c])) for c in zg.WITH_US}
    dose = ix.demean(own, zg.GATE)
    loc = zg.trade_panel(curves, sr, zg.WITH_US)
    rel = ix.relative(loc, zg.GATE)
    rows = ix.rows_for(rel, dose, *zg.ROWS)
    return gate_from(rows, dose)


@dataclass
class Shift:
    keep: np.ndarray  # rows kept (dose at m - k defined)
    gidx: np.ndarray  # grid row of the regressor (m - k - m0) for kept rows
    q: np.ndarray  # orthonormal basis of [controls, dummies] of the kept rows
    per: np.ndarray


def shift_of(g: Gate, k: int) -> Shift:
    gi = g.m - k - g.m0
    ok = (gi >= 0) & (gi < g.grid.shape[0])
    ok[ok] = g.mask[gi[ok], g.ci[ok]]
    keep = np.flatnonzero(ok)
    cs = g.ci[keep]
    dums = (cs[:, None] == np.unique(cs)[None, :]).astype(float)
    return Shift(keep, gi[keep], basis(np.column_stack([g.ctrl[keep], dums])), g.m[keep])


def fit_real(g: Gate, k: int, lags: int = LAGS_W70) -> tuple[float, float, int]:
    """(b, t, rows) of the real dose at shift k, fresh."""
    sk = shift_of(g, k)
    x = g.grid[sk.gidx, g.ci[sk.keep]]
    b, t = dk_t(resid(sk.q, x), resid(sk.q, g.y[sk.keep]), sk.per, lags)
    return float(b[0]), float(t[0]), len(sk.keep)


def batch_stats(
    g: Gate, dz: np.ndarray, side: int, shifts: Sequence[int], lags: int,
    rng_i: np.random.Generator, rng_s: np.random.Generator, n_nested: int = N_NESTED,
) -> dict[str, np.ndarray]:  # fmt: skip
    """Per (r, draw): b, t, shifted rank, IAAFT rank, nested S 95% |t| for drawn doses dz
    (G, M, s) planted on `side`; plus sd_d and betas."""
    s = dz.shape[2]
    nr = len(R_GRID)
    s0 = shift_of(g, 0)
    rgi = g.m[s0.keep] - g.m0
    rci = g.ci[s0.keep]
    own = dz[rgi, rci, :]  # (n, s) drawn dose at the row's own month
    own_t = resid(s0.q, own)
    y_t = resid(s0.q, g.y[s0.keep])
    sd_y = float(np.sqrt((y_t**2).mean()))
    sd_d = np.sqrt((own_t**2).mean(axis=0))
    betas = np.vstack([plant_beta(r, sd_y, sd_d, side) for r in R_GRID])  # (R, s)
    b0 = np.empty((nr, s))
    t0 = np.empty((nr, s))
    for ri in range(nr):
        b0[ri], t0[ri] = dk_t(own_t, y_t[:, None] + betas[ri][None] * own_t, s0.per, lags)
    plac = np.empty((nr, s, len(shifts)))
    for si, k in enumerate(shifts):
        sk = shift_of(g, k)
        xk = resid(sk.q, dz[sk.gidx, g.ci[sk.keep], :])
        wk = resid(sk.q, dz[g.m[sk.keep] - g.m0, g.ci[sk.keep], :])
        yk = resid(sk.q, g.y[sk.keep])
        for ri in range(nr):
            plac[ri, :, si] = dk_t(xk, yk[:, None] + betas[ri][None] * wk, sk.per, lags)[1]
    out = {"b": b0, "t": t0, "rS": beyond(t0, plac, side), "rI": np.zeros((nr, s), dtype=int),
           "s95": np.full((nr, s), np.nan), "sd_d": sd_d, "betas": betas}  # fmt: skip
    cand = ((side * b0 > 0) & (side * t0 >= 2.0)).any(axis=0)
    need = np.flatnonzero(cand)
    if len(need):
        import gatenull6  # generator only
        import paneldksize1 as pdk  # generator only (shared_phase)

        # IAAFT of each market's drawn dose over its defined months, read at the k = 0 rows
        n = len(s0.keep)
        sur = np.empty((n, len(need), N_IAAFT))
        for m in range(g.grid.shape[1]):
            rr = np.flatnonzero(rci == m)
            if not len(rr):
                continue
            idx = np.flatnonzero(g.mask[:, m])
            sv, _ = gatenull6.iaaft_batch(rng_i, dz[idx, m, :][:, need], N_IAAFT, IAAFT_ROUNDS)
            sur[rr] = sv[np.searchsorted(idx, rgi[rr])]
        for a, j in enumerate(need):
            xs = resid(s0.q, sur[:, a, :])
            ti = np.vstack([dk_t(xs, (y_t + betas[ri, j] * own_t[:, j])[:, None], s0.per,
                                 lags)[1] for ri in range(nr)])  # fmt: skip
            out["rI"][:, j] = beyond(t0[:, j], ti, side)
        for j in need:
            gj = np.where(g.mask, dz[:, :, j], np.nan)
            ns = pdk.shared_phase(rng_s, gj, g.mask, n_nested, demeaned=True)
            xn = resid(s0.q, ns[rgi, rci, :])
            tn = np.vstack([dk_t(xn, (y_t + betas[ri, j] * own_t[:, j])[:, None], s0.per,
                                 lags)[1] for ri in range(nr)])  # fmt: skip
            out["s95"][:, j] = np.quantile(np.abs(tn), 0.95, axis=1)
    return out


# ------------------------------------------------------------------ runs (need the cache)


def cache() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-bond-indep-1" / "indep"
    c.mkdir(parents=True, exist_ok=True)
    return c


class Joint:  # pragma: no cover - needs the cache
    """The J2 filled stack of the five bond doses (data only) and W70's block in it."""

    def __init__(self) -> None:
        import tally3 as t3  # data only: the filled stack, offsets and column blocks

        jt = t3.BondJoint(t3.BOND)
        self.z = jt.filled()
        i = jt.doses.index(DOSE_BLOCK)
        self.off = jt.offsets[i]
        self.col0 = int(sum(jt.grid[k].shape[1] for k in jt.doses[:i]))
        self.grid = jt.grid[DOSE_BLOCK]
        self.mask = jt.mask[DOSE_BLOCK]
        self._jt = jt

    def draw(self, bi: int, g: Gate) -> np.ndarray:
        rng = np.random.default_rng([SEED_T3, STREAM_JOINT, bi])
        x = phase_draw(rng, self.z, BATCH)
        gi, nm = g.grid.shape
        return remap_demean(x[self.off : self.off + gi, self.col0 : self.col0 + nm, :],
                            g.grid, g.mask)  # fmt: skip

    def code_path_draw(self, bi: int) -> np.ndarray:
        out: np.ndarray = self._jt.batch(bi, "J2")[DOSE_BLOCK]
        return out


def real_check() -> str:  # pragma: no cover - needs the cache
    """Fresh DK t on the real dose against the gate's own fit, k = 0 and every shift."""
    import inflmemxc1 as ix

    g = load_gate()
    lines = ["| k | rows | fresh b | fresh t | gate's own b | gate's own t | gap t |",
             "|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    worst = 0.0
    for k in (0, *SHIFTS_W70):
        b, t, n = fit_real(g, k)
        fb, ft, fn = ix.fit(g.rows, g.dose, k)
        if n != fn:
            raise RuntimeError(f"k {k}: rows {n} against the gate's {fn}")
        worst = max(worst, abs(t - ft), abs(b - fb) / max(abs(fb), 1.0))
        lines.append(f"| {k} | {n} | {b:+.4f} | {t:+.4f} | {fb:+.4f} | {ft:+.4f} | "
                     f"{abs(t - ft):.1e} |")  # fmt: skip
    return "\n".join(lines) + f"\n\nLargest gap {worst:.1e}.\n"


def run(b0: int, b1: int) -> None:  # pragma: no cover - needs the cache
    g = load_gate()
    u = Joint()
    if not (np.array_equal(u.mask, g.mask) and np.array_equal(u.grid[u.mask], g.grid[g.mask])):
        raise RuntimeError("W70's dose grid differs from the joint draw's W66 block")
    out = cache()
    t0 = time.time()
    for bi in range(b0, b1):
        f = out / f"W70-J2-{bi:03d}.npz"
        if f.exists():
            continue
        dz = u.draw(bi, g)
        ref = u.code_path_draw(bi)
        gap = float(np.nanmax(np.abs(dz - ref)))
        same_nan = bool(np.array_equal(np.isnan(dz), np.isnan(ref)))
        z = batch_stats(g, dz, SIDE_W70, SHIFTS_W70, LAGS_W70,
                        np.random.default_rng([SEED_T3, GI_W70, bi, 1]),
                        np.random.default_rng([SEED_T3, GI_W70, bi, 2]))  # fmt: skip
        z["dose_gap"] = np.array([gap])
        z["dose_nan_same"] = np.array([same_nan])
        np.savez(f, **z)  # type: ignore[arg-type]
        print(f"indep W70 J2 batch {bi} dose gap {gap:.1e} {time.time() - t0:.0f}s", flush=True)


def rule_d_of(z: Mapping[str, np.ndarray], side: int, need: int) -> np.ndarray:
    """rule_d from a stored per-draw summary (keys b, t, rS, rI, s95)."""
    return rule_d(z["b"], z["t"], z["rS"], z["rI"], z["s95"], side, need)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "real":
        print(real_check())
    elif argv[0] == "run":
        run(int(argv[1]), int(argv[2]))
    else:
        raise SystemExit(f"unknown command {argv[0]}")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
