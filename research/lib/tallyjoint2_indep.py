"""Lane tally-joint-2, part B: an INDEPENDENT re-computation of W41n's J3s8 rule (d) draws and of
the J3s8 tally (research/cards/tally-joint-2.md; card pushed before this script's first run).

Written fresh from the definitions. It does not import or call the code under check
(`panelpower1`, `tally1`, `tally2`, `tally3`, `tally6`, `tallyjoint1`, `gatenull5`'s statistics)
for anything that carries a sign or a tally. What it shares with the code path (sign-free inputs,
so the comparison is per draw): W41n's rows, outcome and dose from the gate's own code (built as
`panelsnull2.load_gate("W41n")` builds them); the J3s8 union stack of the JST cluster (read from
`tallyjoint1.Cluster`, data only: the stack, its offsets and column blocks); the IAAFT generator
`gatenull6.iaaft_batch` and the shared-phase generator `paneldksize1.shared_phase`, on the code
path's seed streams. W41n's J3s8 outer dose draw is rebuilt here from the union stack and must
equal the code path's draw exactly.

Conventions (all fresh): the outcome keeps the gate's own orientation (no flip); `side` is the
gate's predicted sign of b (W41n: -1, from research/w41-neg-1.md, "the sign fixed in advance
(b < 0)"); the plant is y' = y + side sqrt(r / (1 - r)) (sd_y / sd_D) D at the row's own year;
rule (d) asks side b > 0, side t >= 2, shifted rank <= 2, IAAFT rank in 1..2, |t| above the
nested S 95% |t| quantile; ranks count placebos strictly beyond t on `side`.

    uv run python -I research/lib/tallyjoint2_indep.py real        # DK t against the gate's own
    uv run python -I research/lib/tallyjoint2_indep.py run 0 20    # J3s8 batches -> cache

Pure functions are tested offline in tests/test_tallyjoint2.py. Cached files are untrusted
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
SIDE_W41N = -1  # W41n predicted b < 0 (research/w41-neg-1.md)
LAGS_W41N = 2  # w41neg1.LAGS
SHIFTS_W41N = tuple(range(2, 22))  # w41neg1.SHIFTS: earlier-dose calendars k = 2..21
N_IAAFT = 40
IAAFT_ROUNDS = 30
N_NESTED = 1000
RANK_NEED = 2
BATCH = 25
# the code path's seed streams (tallyjoint1: SEED 3625, W41n's gate index 7 + 50, J3s8 phases)
SEED_TJ = 3625
GI_W41N = 57
H_J3S8 = 8.0


# ------------------------------------------------------------------ pure pieces: the statistic


def resid_maker(c: np.ndarray) -> np.ndarray:
    """M = I - C C^+ (n, n): residuals of any column on the columns of c (least squares)."""
    n = c.shape[0]
    out: np.ndarray = np.eye(n) - c @ np.linalg.pinv(c)
    return out


def dk_t(
    x: np.ndarray, y: np.ndarray, m: np.ndarray, period: np.ndarray, lags: int
) -> tuple[np.ndarray, np.ndarray]:
    """(b, t) of the coefficient on x in y ~ x + C (C absorbed in m = resid_maker(C)), with a
    Driscoll-Kraay variance: per-period sums of the scores x~ e, Bartlett weights 1 - l/(L+1).
    x, y: (n,) or (n, J) (broadcast against each other); period: (n,) integers."""
    x2 = x if x.ndim == 2 else x[:, None]
    y2 = y if y.ndim == 2 else y[:, None]
    xt = m @ x2
    yt = m @ y2
    sxx = (xt * xt).sum(axis=0)
    b = (xt * yt).sum(axis=0) / sxx
    e = yt - xt * b
    sc = xt * e
    per = np.asarray(period) - np.min(period)
    g = np.zeros((int(per.max()) + 1, sc.shape[1]))
    np.add.at(g, per, sc)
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


def fail_rate(p: np.ndarray) -> np.ndarray:
    out: np.ndarray = 1.0 - np.asarray(p, dtype=bool).mean(axis=1)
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


# ------------------------------------------------------------------ pure pieces: J3s8 dose draw


def own_centered(grid: np.ndarray, mask: np.ndarray) -> np.ndarray:
    z = np.zeros(grid.shape)
    for m in range(grid.shape[1]):
        k = mask[:, m]
        if k.any():
            z[k, m] = grid[k, m] - grid[k, m].mean()
    return z


def smoothed_phases(rng: np.random.Generator, g: int, s: int, h: float) -> np.ndarray:
    """J3s(h) union phases (nf, s): arg of complex white noise smoothed by a Gaussian kernel of
    SD h bins, reflected at the ends; 0 at frequency 0 and (even g) Nyquist."""
    nf = g // 2 + 1
    re = rng.normal(size=(nf, s))
    im = rng.normal(size=(nf, s))
    w = re + 1j * im
    half = int(math.ceil(4 * h))
    ker = np.exp(-0.5 * (np.arange(-half, half + 1) / h) ** 2)
    pad = np.pad(w, ((half, half), (0, 0)), mode="reflect")
    sm = np.empty((nf, s), dtype=complex)
    for j in range(s):
        sm[:, j] = np.convolve(pad[:, j], ker, mode="valid")
    th = np.angle(sm)
    th[0] = 0.0
    if g % 2 == 0:
        th[-1] = 0.0
    return th


def j3_draw(
    stack: np.ndarray, th_u: np.ndarray, off: int, col0: int, grid: np.ndarray, mask: np.ndarray
) -> np.ndarray:  # fmt: skip
    """One gate's J3 draw (G_i, M_i, s): the union series with phases th_u, cut to the gate's
    span and columns, its own phase per own frequency = arg sum_m Xhat_m conj(F_m), then the
    gate's own centred dose with those phases, rank-remapped per market to its real values."""
    fu = np.fft.rfft(stack, axis=0)
    xu = np.fft.irfft(fu[:, :, None] * np.exp(1j * th_u[:, None, :]), n=stack.shape[0], axis=0)
    gi, mi = grid.shape
    xr = xu[off : off + gi, col0 : col0 + mi, :]
    z = own_centered(grid, mask)
    fz = np.fft.rfft(z, axis=0)
    xh = np.fft.rfft(xr, axis=0)
    th = np.angle((xh * np.conj(fz)[:, :, None]).sum(axis=1))
    th[0] = 0.0
    if gi % 2 == 0:
        th[-1] = 0.0
    x = np.fft.irfft(fz[:, :, None] * np.exp(1j * th[:, None, :]), n=gi, axis=0)
    out = np.full(x.shape, np.nan)
    for m in range(mi):
        rows = np.flatnonzero(mask[:, m])
        if not len(rows):
            continue
        vals = np.sort(grid[rows, m])
        for j in range(x.shape[2]):
            out[rows[np.argsort(x[rows, m, j], kind="quicksort")], m, j] = vals
    return out


# ------------------------------------------------------------------ the gate (needs the cache)


@dataclass
class Gate:
    countries: list[str]  # dose grid columns (sorted, with a dose)
    y0: int  # first dose year (grid row 0)
    grid: np.ndarray  # (G, M) real dose, NaN where undefined
    mask: np.ndarray
    ci: np.ndarray  # (n,) grid column of each row
    t: np.ndarray  # (n,) dose year at k = 0 (t1 - 1)
    t1: np.ndarray  # (n,) outcome year (DK period)
    y: np.ndarray  # (n,) 100 x demeaned excess return at t1, gate's own orientation
    ctrl: np.ndarray  # (n, 2) d(t), d(t-2) + d(t-1) + d(t)
    rows: list[tuple[str, int]]
    dpanel: dict[str, dict[int, float]]
    dose: dict[str, dict[int, float]]


def load_gate() -> Gate:  # pragma: no cover - needs the cache
    """W41n built by the gate's own code, as panelsnull2.load_gate('W41n') builds it."""
    import jstgates1 as jg
    import w41neg1 as wn
    import wide25 as w25

    cabs = w25.load_cabs()
    evs = w25.events(cabs)
    first = {i: k // 12 for i, k in w25.first_start(cabs).items()}
    starts: dict[str, list[int]] = {}
    for c in evs:
        starts.setdefault(c.country, []).append(c.start.year)
    z = wn.dose_years(starts, first, wn.COUNTRIES)
    jst = jg.load_jst()
    xr = jg.excess(jst["eq_tr"], jst["bill_rate"])
    hyper = {i: jg.hyper_years(jst["cpi"].get(i, {})) for i in wn.COUNTRIES}
    x = {
        i: {t: v for t, v in xr.get(i, {}).items() if not jg.dropped(i, t, hyper[i])}
        for i in wn.COUNTRIES
    }
    d = wn.demean(x, wn.COUNTRIES)
    rows = wn.rows_for(d, z, wn.COUNTRIES, wn.YEARS)
    countries = sorted(c for c in z if z[c])
    years = [t for c in countries for t in z[c]]
    y0, y1 = min(years), max(years)
    grid = np.full((y1 - y0 + 1, len(countries)), np.nan)
    for j, c in enumerate(countries):
        for t, v in z[c].items():
            grid[t - y0, j] = v
    rs = [(i, t1) for i, t1 in rows if t1 - 1 in z.get(i, {})]
    col = {c: j for j, c in enumerate(countries)}
    return Gate(
        countries=countries, y0=y0, grid=grid, mask=~np.isnan(grid),
        ci=np.array([col[i] for i, _ in rs]), t=np.array([t1 - 1 for _, t1 in rs]),
        t1=np.array([t1 for _, t1 in rs]), y=np.array([100.0 * d[i][t1] for i, t1 in rs]),
        ctrl=np.array([[d[i][t1 - 1], d[i][t1 - 3] + d[i][t1 - 2] + d[i][t1 - 1]]
                       for i, t1 in rs]),
        rows=rs, dpanel=d, dose=z,
    )  # fmt: skip


@dataclass
class Shift:
    keep: np.ndarray  # rows kept (dose at t - k defined)
    gidx: np.ndarray  # grid row of the regressor (t - k - y0) for kept rows
    m: np.ndarray  # residual maker on [controls, dummies] of the kept rows
    per: np.ndarray


def shift_of(g: Gate, k: int) -> Shift:
    gi = g.t - k - g.y0
    ok = (gi >= 0) & (gi < g.grid.shape[0])
    ok[ok] = g.mask[gi[ok], g.ci[ok]]
    keep = np.flatnonzero(ok)
    cs = g.ci[keep]
    dums = (cs[:, None] == np.unique(cs)[None, :]).astype(float)
    c = np.column_stack([g.ctrl[keep], dums])
    return Shift(keep, gi[keep], resid_maker(c), g.t1[keep])


def batch_stats(
    g: Gate, dz: np.ndarray, side: int, shifts: Sequence[int], lags: int,
    rng_i: np.random.Generator, rng_s: np.random.Generator,
) -> dict[str, np.ndarray]:  # fmt: skip
    """Per (r, draw): b, t, shifted rank, IAAFT rank, nested S 95% |t| for drawn doses dz
    (G, M, s) planted on `side`; plus sd_d and betas."""
    s = dz.shape[2]
    nr = len(R_GRID)
    s0 = shift_of(g, 0)
    own = dz[g.t[s0.keep] - g.y0, g.ci[s0.keep], :]  # (n, s) dose at the row's own year
    sd_y = float(np.sqrt(((s0.m @ g.y[s0.keep]) ** 2).mean()))
    sd_d = np.sqrt(((s0.m @ own) ** 2).mean(axis=0))
    betas = np.vstack([plant_beta(r, sd_y, sd_d, side) for r in R_GRID])  # (R, s)
    yk = g.y[s0.keep]
    b0 = np.empty((nr, s))
    t0 = np.empty((nr, s))
    for ri in range(nr):
        b0[ri], t0[ri] = dk_t(own, yk[:, None] + betas[ri][None] * own, s0.m, s0.per, lags)
    plac = np.empty((nr, s, len(shifts)))
    for si, k in enumerate(shifts):
        sk = shift_of(g, k)
        xk = dz[sk.gidx, g.ci[sk.keep], :]
        wk = dz[g.t[sk.keep] - g.y0, g.ci[sk.keep], :]
        for ri in range(nr):
            plac[ri, :, si] = dk_t(xk, g.y[sk.keep][:, None] + betas[ri][None] * wk, sk.m,
                                   sk.per, lags)[1]  # fmt: skip
    out = {"b": b0, "t": t0, "rS": beyond(t0, plac, side), "rI": np.zeros((nr, s), dtype=int),
           "s95": np.full((nr, s), np.nan), "sd_d": sd_d, "betas": betas}  # fmt: skip
    cand = ((side * b0 > 0) & (side * t0 >= 2.0)).any(axis=0)
    need = np.flatnonzero(cand)
    if len(need):
        import gatenull6
        import paneldksize1 as pdk

        # IAAFT of each market's drawn dose over its defined years, read at the k = 0 rows
        n = len(s0.keep)
        sur = np.empty((n, len(need), N_IAAFT))
        rci = g.ci[s0.keep]
        rgi = g.t[s0.keep] - g.y0
        for m in range(g.grid.shape[1]):
            rr = np.flatnonzero(rci == m)
            if not len(rr):
                continue
            idx = np.flatnonzero(g.mask[:, m])
            sv, _ = gatenull6.iaaft_batch(rng_i, dz[idx, m, :][:, need], N_IAAFT, IAAFT_ROUNDS)
            sur[rr] = sv[np.searchsorted(idx, rgi[rr])]
        for a, j in enumerate(need):
            xs = sur[:, a, :]
            ti = np.vstack([dk_t(xs, (yk + betas[ri, j] * own[:, j])[:, None], s0.m, s0.per,
                                 lags)[1] for ri in range(nr)])  # fmt: skip
            out["rI"][:, j] = beyond(t0[:, j], ti, side)
        for j in need:
            gj = np.where(g.mask, dz[:, :, j], np.nan)
            ns = pdk.shared_phase(rng_s, gj, g.mask, N_NESTED, demeaned=False)
            xn = ns[rgi, rci, :]
            tn = np.vstack([dk_t(xn, (yk + betas[ri, j] * own[:, j])[:, None], s0.m, s0.per,
                                 lags)[1] for ri in range(nr)])  # fmt: skip
            out["s95"][:, j] = np.quantile(np.abs(tn), 0.95, axis=1)
    return out


# ------------------------------------------------------------------ runs (need the cache)


def cache() -> Path:  # pragma: no cover - needs the cache
    import hhcredit1 as hc

    c = hc.cache() / "tally-joint-2" / "indep"
    c.mkdir(parents=True, exist_ok=True)
    return c


class Union:  # pragma: no cover - needs the cache
    """The JST cluster's union stack (data only) and W41n's place in it."""

    def __init__(self) -> None:
        import tallyjoint1 as tj  # data only: the stack, offsets and column blocks

        cl = tj.Cluster("J")
        self.stack = cl.filled()
        self.g = cl.g
        i = cl.names.index("W41n")
        self.off = cl.offsets[i]
        self.col0 = int(sum(cl.designs[n].grid.shape[1] for n in cl.names[:i]))
        self.grid = cl.designs["W41n"].grid
        self.mask = cl.designs["W41n"].p.mask
        self._cl = cl

    def outer(self, bi: int) -> np.ndarray:
        rng = np.random.default_rng([SEED_TJ, 60, int(H_J3S8), bi])
        th = smoothed_phases(rng, self.g, BATCH, H_J3S8)
        return j3_draw(self.stack, th, self.off, self.col0, self.grid, self.mask)

    def code_path_outer(self, bi: int) -> np.ndarray:
        out: np.ndarray = self._cl.batch(bi, "J3s8")["W41n"]
        return out


def real_check() -> str:  # pragma: no cover - needs the cache
    """Fresh DK t on the real dose against the gate's own fit, k = 0 and every shift."""
    import w41neg1 as wn

    g = load_gate()
    lines = ["| k | rows | fresh b | fresh t | gate's own b | gate's own t | gap t |",
             "|---:|---:|---:|---:|---:|---:|---:|"]  # fmt: skip
    worst = 0.0
    for k in (0, *SHIFTS_W41N):
        sk = shift_of(g, k)
        x = g.grid[sk.gidx, g.ci[sk.keep]]
        b, t = dk_t(x, g.y[sk.keep], sk.m, sk.per, LAGS_W41N)
        f = wn.fit(g.dpanel, g.dose, g.rows, k)
        worst = max(worst, abs(float(t[0]) - f.t))
        lines.append(f"| {k} | {len(sk.keep)} | {b[0]:+.4f} | {t[0]:+.4f} | {f.b:+.4f} | "
                     f"{f.t:+.4f} | {abs(float(t[0]) - f.t):.1e} |")  # fmt: skip
    return "\n".join(lines) + f"\n\nLargest gap {worst:.1e}.\n"


def run(b0: int, b1: int) -> None:  # pragma: no cover - needs the cache
    g = load_gate()
    u = Union()
    if not (np.array_equal(u.mask, g.mask) and np.allclose(u.grid[u.mask], g.grid[g.mask])):
        raise RuntimeError("W41n's dose grid differs from the cluster's")
    out = cache()
    t0 = time.time()
    for bi in range(b0, b1):
        f = out / f"W41n-J3s8-{bi:03d}.npz"
        if f.exists():
            continue
        dz = u.outer(bi)
        ref = u.code_path_outer(bi)
        gap = float(np.nanmax(np.abs(dz - ref)))
        same_nan = bool(np.array_equal(np.isnan(dz), np.isnan(ref)))
        z = batch_stats(g, dz, SIDE_W41N, SHIFTS_W41N, LAGS_W41N,
                        np.random.default_rng([SEED_TJ, GI_W41N, bi, 1]),
                        np.random.default_rng([SEED_TJ, GI_W41N, bi, 2]))  # fmt: skip
        np.savez(f, dose_gap=np.array([gap]), dose_nan_same=np.array([same_nan]), **z)
        print(f"indep W41n J3s8 batch {bi} dose gap {gap:.1e} {time.time() - t0:.0f}s",
              flush=True)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "real":
        print(real_check())
    elif argv[0] == "run":
        run(int(argv[1]), int(argv[2]))
    else:
        raise SystemExit(f"unknown command {argv[0]}")


def rule_d_of(z: Mapping[str, np.ndarray], side: int, need: int) -> np.ndarray:
    """rule_d from a stored per-draw summary (keys b, t, rS, rI, s95)."""
    return rule_d(z["b"], z["t"], z["rS"], z["rI"], z["s95"], side, need)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
