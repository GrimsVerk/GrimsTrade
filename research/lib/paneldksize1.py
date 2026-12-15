"""Lane panel-dk-size-1: the size of a panel gate's Driscoll-Kraay t and of its full rule under
null doses resampled from the gate's own dose (research/cards/panel-dk-size-1.md; card pushed
before this script's first run).

Gates W53-W56 and W59 (quarterly, 6 DK lags, shifts k = 13..52, rank <= 2 of 41) and W57
(annual, 1 DK lag, shifts k = 2..21, rank 1 of 21); each on its own real rows. Null doses:

- S: shared-phase surrogates (one random phase per frequency for all markets on a common
  zero-filled grid), rank-remapped to each market's own values, demeaned by period;
- Y: calendar-year permutation (one random order of years, each market's complete years
  relabelled in it), demeaned by period;
- F / F0: pooled within-market AR(2) of D with innovations gamma . (own relative return in
  periods d .. d - L) + noise (F0: gamma = 0, same noise, same dose variance).

Per draw: true b and t, the shifted t's, 40 IAAFT surrogates per market (batched, <= 30
rounds). Methods study only: no strategy, no gate. Cached files are untrusted: run with
`python -I`.

    uv run python -I research/lib/paneldksize1.py real            # reproduce + dose checks
    uv run python -I research/lib/paneldksize1.py run W53 S 1000  # draws -> cache npz
    uv run python -I research/lib/paneldksize1.py report          # -> results/panel-dk-size-1.md

Pure functions are tested offline in tests/test_paneldksize1.py.
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull5 as g5  # noqa: E402
import gatenull6  # noqa: E402
import hhcredit1 as hc  # noqa: E402
from snaps import p8_guard  # noqa: E402  (P8-origin draws: reproduction only, p8-slip-2)
from wide25 import mi, wsum  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SEED = 7474
N_SURR = 40
IAAFT_ROUNDS = 30
BATCH = 25
GATES = ("W53", "W54", "W55", "W56", "W57", "W59")
CELLS = ("S", "Y", "F", "F0", "SI", "Fs", "F0s")  # SI, Fs, F0s: post hoc (after the card's run)

Dose = Mapping[str, Mapping[int, float]]


# ------------------------------------------------------------------ the gate as arrays


@dataclass
class GatePanel:
    name: str
    p: g5.Panel  # rows, controls, mask (may have gaps), lags
    shifts: tuple[int, ...]
    rank_need: int  # 2 (of 41) or 1 (of 21)
    per_year: int  # 4 quarterly, 1 annual
    grid: np.ndarray  # (G, M) real D, NaN where undefined
    ret: np.ndarray  # (G, M) 100 x relative log return of the period, NaN where missing
    real_b: float = math.nan
    real_t: float = math.nan


def build_panel(
    rows: Sequence[Sequence[object]],
    dose: Dose,
    lags: int,
    ret: Mapping[str, Mapping[int, float]] | None = None,
    months: int = 3,
    month_of_end: object = None,
) -> tuple[g5.Panel, np.ndarray, np.ndarray]:
    """(Panel, real dose grid (G, M), period-return grid (G, M)) from a gate's rows and dose;
    unlike gatenull5.panel_from_rows the defined periods may have gaps. ret: the gate's monthly
    relative log-return panel; period d's return is the sum over its `months` months ending at
    month_of_end(d) (callable; default hhcredit1.qend_month)."""
    markets = sorted(dose)
    mi_ = {c: j for j, c in enumerate(markets)}
    q0 = min(min(s) for s in dose.values() if s)
    q1 = max(max(s) for s in dose.values() if s)
    g = q1 - q0 + 1
    mask = np.zeros((g, len(markets)), dtype=bool)
    grid = np.full((g, len(markets)), np.nan)
    for c, s in dose.items():
        for q, v in s.items():
            mask[q - q0, mi_[c]] = True
            grid[q - q0, mi_[c]] = v
    rgrid = np.full((g, len(markets)), np.nan)
    if ret is not None:
        end = month_of_end if callable(month_of_end) else hc.qend_month
        for c in markets:
            ec = ret.get(c, {})
            for q in range(q0, q1 + 1):
                m = int(end(q))
                rgrid[q - q0, mi_[c]] = 100.0 * wsum(ec, m - months + 1, m)
    p = g5.Panel(
        markets=markets,
        mk=np.array([mi_[str(r[0])] for r in rows]),
        d=np.array([int(r[1]) for r in rows]),  # type: ignore[call-overload]
        y=np.array([100.0 * float(r[2]) for r in rows]),  # type: ignore[arg-type]
        ctrl=np.array([[float(r[3]), float(r[4])] for r in rows]),  # type: ignore[arg-type]
        lags=lags,
        q0=q0,
        mask=mask,
    )
    return p, grid, rgrid


def demean(x: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """(G, M, S): minus the mean over the markets defined in each period; NaN where undefined."""
    return g5.demean_masked(x, mask)


# ------------------------------------------------------------------ dose-only diagnostics


def pooled_acf(x: np.ndarray, mask: np.ndarray, lag: int) -> np.ndarray:
    """Pooled within-market lag-`lag` autocorrelation per draw (x (G, M, S)), as
    hhcredit1.pooled_acf: each market demeaned over its defined periods; pairs only where both
    periods are defined."""
    num = np.zeros(x.shape[2])
    den = np.zeros(x.shape[2])
    for m in range(x.shape[1]):
        mk = mask[:, m]
        if mk.sum() < 3:
            continue
        v = x[:, m, :] - x[mk, m, :].mean(axis=0)
        v = np.where(mk[:, None], v, 0.0)
        both = mk[lag:] & mk[:-lag]
        num += (v[lag:] * v[:-lag] * both[:, None]).sum(axis=0)
        den += (v * v).sum(axis=0)
    out: np.ndarray = num / den
    return out


def cross_corr(x: np.ndarray, mask: np.ndarray, min_common: int = 20) -> np.ndarray:
    """Mean over market pairs (>= min_common common periods) of the contemporaneous correlation
    of D, per draw."""
    nm = x.shape[1]
    tot = np.zeros(x.shape[2])
    cnt = 0
    for a in range(nm):
        for b in range(a + 1, nm):
            both = mask[:, a] & mask[:, b]
            if both.sum() < min_common:
                continue
            u = x[both, a, :] - x[both, a, :].mean(axis=0)
            w = x[both, b, :] - x[both, b, :].mean(axis=0)
            tot += (u * w).sum(axis=0) / np.sqrt((u * u).sum(axis=0) * (w * w).sum(axis=0))
            cnt += 1
    out: np.ndarray = tot / max(cnt, 1)
    return out


# ------------------------------------------------------------------ null doses


def shared_phase(
    rng: np.random.Generator,
    grid: np.ndarray,
    mask: np.ndarray,
    s: int,
    demeaned: bool = True,
    shared: bool = True,
) -> np.ndarray:
    """S: (G, M, s). Each market's D minus its mean, zero where undefined, Fourier phases
    shifted by one random phase per frequency common to all markets (Prichard-Theiler), back-
    transformed, read at the market's defined periods, rank-remapped to its own real values,
    then demeaned by period."""
    g, nm = grid.shape
    z = np.zeros((g, nm))
    for m in range(nm):
        mk = mask[:, m]
        if mk.any():
            z[mk, m] = grid[mk, m] - grid[mk, m].mean()
    f = np.fft.rfft(z, axis=0)  # (nf, M)
    th = rng.uniform(0, 2 * np.pi, (f.shape[0], nm if not shared else 1, s))
    th[0] = 0.0
    if g % 2 == 0:
        th[-1] = 0.0
    x = np.fft.irfft(f[:, :, None] * np.exp(1j * th), n=g, axis=0)  # (G, M, s)
    out = np.full((g, nm, s), np.nan)
    for m in range(nm):
        mk = np.flatnonzero(mask[:, m])
        if not len(mk):
            continue
        srt = np.sort(grid[mk, m])
        order = np.argsort(x[mk, m, :], axis=0)  # (n, s)
        v = np.empty((len(mk), s))
        np.put_along_axis(v, order, np.broadcast_to(srt[:, None], (len(mk), s)), axis=0)
        out[mk, m, :] = v
    return demean(out, mask) if demeaned else out


def complete_years(mask_col: np.ndarray, q0: int, per_year: int) -> list[int]:
    """Calendar years (period // per_year) whose per_year periods are all defined."""
    idx = np.flatnonzero(mask_col) + q0
    years = sorted({int(q) // per_year for q in idx})
    have = set(idx.tolist())
    return [y for y in years if all(y * per_year + j in have for j in range(per_year))]


def year_perm(
    rng: np.random.Generator,
    grid: np.ndarray,
    mask: np.ndarray,
    q0: int,
    per_year: int,
    s: int,
    demeaned: bool = True,
) -> np.ndarray:
    """Y: (G, M, s). Per draw one random key per calendar year; each market's complete years,
    in calendar order, take the values (period order kept) of its complete years sorted by key;
    other periods stay; then demeaned by period."""
    g, nm = grid.shape
    y0 = q0 // per_year
    ny = (q0 + g - 1) // per_year - y0 + 1
    keys = rng.random((ny, s))
    out = np.repeat(grid[:, :, None], s, axis=2)
    for m in range(nm):
        yrs = complete_years(mask[:, m], q0, per_year)
        if len(yrs) < 2:
            continue
        ya = np.array(yrs)
        for j in range(s):
            src = ya[np.argsort(keys[ya - y0, j], kind="stable")]
            for tgt, sy in zip(ya, src, strict=True):
                a, b = tgt * per_year - q0, sy * per_year - q0
                out[a : a + per_year, m, j] = grid[b : b + per_year, m]
    return demean(out, mask) if demeaned else out


@dataclass(frozen=True)
class Feedback:
    a1: float
    a2: float
    gamma: tuple[float, ...]  # return lags 0..L
    gamma_t: tuple[float, ...]  # OLS t (iid, descriptive)
    sigma: float  # residual SD with returns
    sigma0: float  # innovation SD of F0 (same dose variance as F's innovations)
    r2_gain: float  # R^2 of the full fit minus R^2 of the AR(2) alone
    n: int


def _lagged(a: np.ndarray, lag: int) -> np.ndarray:
    out = np.full_like(a, np.nan)
    out[lag:] = a[:-lag] if lag else a
    return out


def fit_feedback(grid: np.ndarray, ret: np.ndarray, n_ret: int) -> Feedback:
    """Pooled within-market OLS of D_t on D_{t-1}, D_{t-2}, r_t .. r_{t-n_ret+1} (rows where all
    are defined; each variable demeaned per market over those rows)."""
    cols_x: list[np.ndarray] = []
    cols_y: list[np.ndarray] = []
    for m in range(grid.shape[1]):
        d = grid[:, m]
        r = ret[:, m]
        z = np.column_stack(
            [_lagged(d, 1), _lagged(d, 2), *[_lagged(r, j) for j in range(n_ret)], d]
        )
        z = z[~np.isnan(z).any(axis=1)]
        if len(z) < 8:
            continue
        z = z - z.mean(axis=0)
        cols_x.append(z[:, :-1])
        cols_y.append(z[:, -1])
    x = np.vstack(cols_x)
    y = np.concatenate(cols_y)
    b, *_ = np.linalg.lstsq(x, y, rcond=None)
    e = y - x @ b
    dof = len(y) - x.shape[1] - len(cols_x)
    s2 = float(e @ e) / dof
    se = np.sqrt(np.diag(np.linalg.inv(x.T @ x)) * s2)
    b0, *_ = np.linalg.lstsq(x[:, :2], y, rcond=None)
    e0 = y - x[:, :2] @ b0
    tss = float(y @ y)
    r2, r20 = 1 - float(e @ e) / tss, 1 - float(e0 @ e0) / tss
    fb = x[:, 2:] @ b[2:]
    return Feedback(
        a1=float(b[0]),
        a2=float(b[1]),
        gamma=tuple(float(v) for v in b[2:]),
        gamma_t=tuple(float(v) for v in b[2:] / se[2:]),
        sigma=math.sqrt(s2),
        sigma0=math.sqrt(s2 + float(fb.var())),
        r2_gain=r2 - r20,
        n=len(y),
    )


def feedback_doses(
    rng: np.random.Generator,
    grid: np.ndarray,
    mask: np.ndarray,
    ret: np.ndarray,
    fb: Feedback,
    s: int,
    with_returns: bool = True,
    stationary_start: bool = False,
) -> np.ndarray:
    """F (with_returns) or F0: (G, M, s). On each market's defined periods, segment by segment
    (a gap restarts), x_t = a1 x_{t-1} + a2 x_{t-2} + innovation, started at the segment's first
    two real values (minus the market mean); innovation gamma . r(t .. t-L) + sigma eps (F; a
    missing return counts 0) or sigma0 eps (F0). The same eps for F and F0 given the same rng
    state. Then demeaned by period."""
    g, nm = grid.shape
    eps = rng.standard_normal((g, nm, s))
    z0 = rng.standard_normal((2, nm, s))
    v = fb.sigma0**2 * g5.ar2_var(fb.a1, fb.a2)
    r1 = fb.a1 / (1 - fb.a2)
    out = np.full((g, nm, s), np.nan)
    gam = np.array(fb.gamma)
    for m in range(nm):
        idx = np.flatnonzero(mask[:, m])
        if len(idx) < 3:
            continue
        mu = grid[idx, m].mean()
        r = np.nan_to_num(ret[:, m])
        push = np.zeros(g)
        for j, gj in enumerate(gam):
            push[j:] += gj * r[: g - j] if j else gj * r
        segs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
        for sg in segs:
            if stationary_start:  # post hoc: a draw from the AR(2)'s stationary law (F0's SD)
                out[sg[0], m] = math.sqrt(v) * z0[0, m]
                if len(sg) > 1:
                    out[sg[1], m] = r1 * out[sg[0], m] + math.sqrt(v * (1 - r1 * r1)) * z0[1, m]
            else:
                out[sg[0], m] = grid[sg[0], m] - mu
                if len(sg) > 1:
                    out[sg[1], m] = grid[sg[1], m] - mu
            for t in sg[2:]:
                inn = push[t] + fb.sigma * eps[t, m] if with_returns else fb.sigma0 * eps[t, m]
                out[t, m] = fb.a1 * out[t - 1, m] + fb.a2 * out[t - 2, m] + inn
    return demean(out, mask)


# ------------------------------------------------------------------ statistics per draw


def surrogate_rows(
    rng: np.random.Generator, p: g5.Panel, dz: np.ndarray, m: int, rounds: int
) -> np.ndarray:
    """(n, s, m): IAAFT surrogates of each market's null dose over its defined periods (time
    order, gaps skipped, as hhcredit1.surrogates), independent across markets, not re-demeaned,
    read at the true rows."""
    n, s = len(p.d), dz.shape[2]
    out = np.empty((n, s, m))
    for j in range(p.mask.shape[1]):
        rows = np.flatnonzero(p.mk == j)
        if not len(rows):
            continue
        idx = np.flatnonzero(p.mask[:, j])
        pos = np.searchsorted(idx, p.d[rows] - p.q0)
        sur, _ = gatenull6.iaaft_batch(rng, dz[idx, j, :], m, rounds)  # (len, s, m)
        out[rows] = sur[pos]
    return out


@dataclass
class Draws:
    b: np.ndarray  # (S,)
    t: np.ndarray  # (S,)
    shift_t: np.ndarray  # (S, K)
    surr_t: np.ndarray  # (S, N_SURR)


def draw_stats(
    gp: GatePanel, dz: np.ndarray, rng: np.random.Generator, m: int = N_SURR,
    rounds: int = IAAFT_ROUNDS,
) -> Draws:  # fmt: skip
    p = gp.p
    b, t = g5.dk_t(p, 0, g5.row_values(p, dz, 0))
    sh = np.column_stack([g5.dk_t(p, k, g5.row_values(p, dz, k))[1] for k in gp.shifts])
    s = dz.shape[2]
    sur = surrogate_rows(rng, p, dz, m, rounds)
    keep = g5.sub(p, 0).keep
    _, st = g5.dk_t(p, 0, sur[keep].reshape(len(keep), s * m))
    return Draws(b, t, sh, st.reshape(s, m))


def rank_pred(t: np.ndarray, placebo: np.ndarray, sign: int) -> np.ndarray:
    """1 + placebos strictly beyond t on the predicted side (sign -1: below); NaN ignored."""
    if sign < 0:
        return 1 + (placebo < t[:, None]).sum(axis=1)
    return 1 + (placebo > t[:, None]).sum(axis=1)


def rule_rates(dr: Draws, rank_need: int, sign: int, tcrit: float = 2.0) -> dict[str, float]:
    """False-pass shares (%) on the predicted side `sign`: t-only, shifted-only, both."""
    tside = dr.t * sign >= tcrit
    bside = dr.b * sign > 0
    r1 = rank_pred(dr.t, dr.shift_t, sign) <= rank_need
    r2 = rank_pred(dr.t, dr.surr_t, sign) <= 2
    return {
        "t": 100 * float((tside & bside).mean()),
        "shift": 100 * float((tside & bside & r1).mean()),
        "both": 100 * float((tside & bside & r1 & r2).mean()),
    }


# ------------------------------------------------------------------ loading the gates


def load_gate(name: str) -> GatePanel:  # pragma: no cover - needs the cache
    import panelcycle1 as pc

    if name == "W57":
        import patentgate1 as pg
        import wide33
        from wide25 import excess

        ca = wide33.load_ca()
        dose = pg.demean(wide33.own_past_dev(ca))
        e = excess(pg.load_rets(0))
        spec = pg.Spec(t0=wide33.T0, t1=wide33.T1)
        rows = pg.base_rows(e, dose, spec)
        p, grid, rg = build_panel(
            rows, dose, spec.lags, e, months=12, month_of_end=lambda t: mi(int(t), 12)
        )
        gp = GatePanel(name, p, wide33.SHIFTS, 1, 1, grid, rg)
        b, t, _ = pg.fit(rows, dose, spec)
    else:
        gates = {g.name: g for g in pc.load_gates(pc.panels())}
        g = gates[name]
        p, grid, rg = build_panel(g.rows, g.dose, hc.LAGS, g.e)
        gp = GatePanel(name, p, hc.SHIFTS, 2, 4, grid, rg)
        b, t, _ = hc.fit(g.rows, g.dose, hc.Spec())
    gp.real_b, gp.real_t = b, t
    return gp


def null_batch(
    gp: GatePanel, cell: str, rng: np.random.Generator, s: int, fb: Feedback | None
) -> np.ndarray:
    if cell in ("S", "SI"):
        return shared_phase(rng, gp.grid, gp.p.mask, s, shared=cell == "S")
    if cell == "Y":
        return year_perm(rng, gp.grid, gp.p.mask, gp.p.q0, gp.per_year, s)
    if fb is None:
        raise ValueError("F cells need a Feedback fit")
    return feedback_doses(
        rng, gp.grid, gp.p.mask, gp.ret, fb, s, cell in ("F", "Fs"), cell in ("Fs", "F0s")
    )


def n_ret(gp: GatePanel) -> int:
    return 4 if gp.per_year == 4 else 2


def cache_dir() -> Path:  # pragma: no cover - needs the cache
    d = hc.cache() / "panel-dk-size-1"
    d.mkdir(parents=True, exist_ok=True)
    return d


def run(name: str, cell: str, sims: int) -> None:  # pragma: no cover - needs the cache
    gp = load_gate(name)
    fb = fit_feedback(gp.grid, gp.ret, n_ret(gp)) if cell.startswith("F") else None
    # F and F0 share the dose noise: one seed per (gate, F-family); S and Y their own.
    cid = {"S": 1, "Y": 2, "F": 3, "F0": 3, "SI": 4, "Fs": 5, "F0s": 5}[cell]
    rng_d = np.random.default_rng([SEED, GATES.index(name), cid])
    rng_s = np.random.default_rng([SEED, GATES.index(name), cid, 99])
    parts: list[Draws] = []
    diag: list[np.ndarray] = []
    t0 = time.time()
    for a in range(0, sims, BATCH):
        s = min(BATCH, sims - a)
        dz = null_batch(gp, cell, rng_d, s, fb)
        diag.append(
            np.vstack(
                [
                    pooled_acf(dz, gp.p.mask, 1),
                    pooled_acf(dz, gp.p.mask, gp.per_year if gp.per_year > 1 else 2),
                    cross_corr(dz, gp.p.mask),
                ]
            )
        )
        parts.append(draw_stats(gp, dz, rng_s))
        print(f"{name} {cell} {a + s}/{sims} {time.time() - t0:.0f}s", flush=True)
    np.savez(
        cache_dir() / f"{name}-{cell}.npz",
        b=np.concatenate([q.b for q in parts]),
        t=np.concatenate([q.t for q in parts]),
        shift_t=np.vstack([q.shift_t for q in parts]),
        surr_t=np.vstack([q.surr_t for q in parts]),
        diag=np.hstack(diag),
    )


# ------------------------------------------------------------------ reports


def f(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


def real_report() -> str:  # pragma: no cover - needs the cache
    lines = [
        f"# panel-dk-size-1: reproduction and dose checks, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC"
    ]
    lines += [
        "",
        "| Gate | rows | b | t (gate fit) | t (vectorised) | shifted median | acf1 | acf 1 y | "
        "cross corr | F: a1, a2 | gamma (t) | R^2 gain | rows F |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|",
    ]
    for name in GATES:
        gp = load_gate(name)
        p = gp.p
        dz = gp.grid[:, :, None]
        b, t = g5.dk_t(p, 0, g5.row_values(p, dz, 0))
        sh = [float(g5.dk_t(p, k, g5.row_values(p, dz, k))[1][0]) for k in gp.shifts]
        lag_y = gp.per_year if gp.per_year > 1 else 2
        fb = fit_feedback(gp.grid, gp.ret, n_ret(gp))
        gam = ", ".join(f"{g:+.4f} ({tt:+.1f})" for g, tt in zip(fb.gamma, fb.gamma_t, strict=True))
        lines.append(
            f"| {name} | {len(p.d)} | {gp.real_b:+.3f} | {gp.real_t:+.2f} | {t[0]:+.4f} | "
            f"{float(np.median(sh)):+.2f} | {pooled_acf(dz, p.mask, 1)[0]:+.3f} | "
            f"{pooled_acf(dz, p.mask, lag_y)[0]:+.3f} | {cross_corr(dz, p.mask)[0]:+.3f} | "
            f"{fb.a1:+.3f}, {fb.a2:+.3f} | {gam} | {fb.r2_gain:.4f} | {fb.n} |"
        )
    lines += [
        "",
        "acf 1 y: lag 4 quarters (W57: lag 2 years). gamma: return lags 0..3 quarters (W57: 0..1 "
        "years), dose units per 1% of relative return. cross corr: mean pairwise contemporaneous "
        "correlation of D (>= 20 common periods).",
    ]
    return "\n".join(lines) + "\n"


def pct(x: np.ndarray) -> str:
    return f"{100 * float(np.mean(x)):.1f}"


def report() -> str:  # pragma: no cover - needs the cache
    lines = [f"# panel-dk-size-1: null draws, {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    head_a = [
        "## (a) the DK t's size, (c) the null's b",
        "",
        "| Gate | cell | draws | acf1 / acf 1 y / cross corr (null mean) | P(abs t >= 2) | "
        "P(t <= -2) / P(t >= 2) | SD t | 95% of abs t | mean t (SE) | mean b (SE) | "
        "mean b / real abs b | real t pct |",
        "|---|---|---:|---|---:|---|---:|---:|---|---|---:|---:|",
    ]
    head_b = [
        "## (b) false passes (%): predicted side b < 0, then the mirror b > 0, then their mean",
        "",
        "| Gate | cell | t-only | shifted-only | both | mirror t / shifted / both | mean both | "
        "both with the null's own critical t (pred / mirror) |",
        "|---|---|---:|---:|---:|---|---:|---|",
    ]
    rows_a: list[str] = []
    rows_b: list[str] = []
    for name in GATES:
        gp = None
        for cell in CELLS:
            path = cache_dir() / f"{name}-{cell}.npz"
            if not path.exists():
                continue
            if gp is None:
                gp = load_gate(name)
            z = np.load(p8_guard(path))
            dr = Draws(z["b"], z["t"], z["shift_t"], z["surr_t"])
            n = len(dr.t)
            dg = z["diag"].mean(axis=1)
            at = np.abs(dr.t)
            crit = float(np.quantile(at, 0.95))
            real_pct = 100 * float((dr.t < gp.real_t).mean())
            rows_a.append(
                f"| {name} | {cell} | {n} | {dg[0]:+.2f} / {dg[1]:+.2f} / {dg[2]:+.3f} | "
                f"{pct(at >= 2)} | {pct(dr.t <= -2)} / {pct(dr.t >= 2)} | {dr.t.std(ddof=1):.2f} | "
                f"{crit:.2f} | {dr.t.mean():+.3f} ({dr.t.std(ddof=1) / math.sqrt(n):.3f}) | "
                f"{dr.b.mean():+.4f} ({dr.b.std(ddof=1) / math.sqrt(n):.4f}) | "
                f"{dr.b.mean() / abs(gp.real_b):+.2f} | {real_pct:.1f} |"
            )
            lo, hi = rule_rates(dr, gp.rank_need, -1), rule_rates(dr, gp.rank_need, +1)
            clo = rule_rates(dr, gp.rank_need, -1, max(crit, 2.0))
            chi = rule_rates(dr, gp.rank_need, +1, max(crit, 2.0))
            rows_b.append(
                f"| {name} | {cell} | {lo['t']:.1f} | {lo['shift']:.1f} | {lo['both']:.1f} | "
                f"{hi['t']:.1f} / {hi['shift']:.1f} / {hi['both']:.1f} | "
                f"{(lo['both'] + hi['both']) / 2:.1f} | {clo['both']:.1f} / {chi['both']:.1f} |"
            )
    lines += head_a + rows_a + [""] + head_b + rows_b
    lines += [
        "",
        "Rank rules: shifted rank <= 2 of 41 (W57: 1 of 21), IAAFT surrogate rank <= 2 of 41; "
        "t-only and both need b on the predicted side. 'real t pct': share of null t below the "
        "gate's real t. 'null's own critical t': the cell's 95th percentile of abs t (at least 2) "
        "in place of 2.",
    ]
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ post hoc diagnostics


def low_share(x: np.ndarray, mask: np.ndarray, per: int, min_len: int = 40) -> np.ndarray:
    """Per draw: pooled share of within-market periodogram power at periods >= per (markets
    with >= min_len defined periods; gaps closed up)."""
    out = []
    for j in range(x.shape[2]):
        num = den = 0.0
        for m in range(x.shape[1]):
            idx = np.flatnonzero(mask[:, m])
            if len(idx) < min_len:
                continue
            v = x[idx, m, j] - x[idx, m, j].mean()
            pw = np.abs(np.fft.rfft(v)) ** 2
            fr = np.fft.rfftfreq(len(v))
            num += float(pw[(fr > 0) & (fr <= 1 / per)].sum())
            den += float(pw[fr > 0].sum())
        out.append(num / den)
    return np.array(out)


def eigen_share(x: np.ndarray, mask: np.ndarray, periods: np.ndarray) -> tuple[np.ndarray, int]:
    """Per draw: largest eigenvalue share of the cross-market correlation matrix of D over the
    given periods (markets defined in all of them); and the number of markets."""
    ms = [m for m in range(x.shape[1]) if mask[periods, m].all()]
    out = []
    for j in range(x.shape[2]):
        z = x[periods][:, ms, j]
        w = np.linalg.eigvalsh(np.corrcoef(z.T))
        out.append(w[-1] / w.sum())
    return np.array(out), len(ms)


def lagged_pair_corr(x: np.ndarray, mask: np.ndarray, lag: int, min_common: int = 20) -> np.ndarray:
    """(pairs, S): corr of D_a(t) with D_b(t - lag) over the periods where both are defined, for
    every ordered market pair a != b (lag 0: each unordered pair once) with >= min_common
    periods; pairs in a fixed order, so real and null vectors line up."""
    g, nm = mask.shape
    out = []
    for a in range(nm):
        for b in range(nm):
            if a == b or (lag == 0 and b < a):
                continue
            both = mask[lag:, a] & mask[: g - lag, b]
            if both.sum() < min_common:
                continue
            u = x[lag:, a, :][both]
            w = x[: g - lag, b, :][both]
            u = u - u.mean(axis=0)
            w = w - w.mean(axis=0)
            out.append((u * w).sum(axis=0) / np.sqrt((u * u).sum(axis=0) * (w * w).sum(axis=0)))
    return np.array(out)


def _ar_outcome(
    rng: np.random.Generator, p: g5.Panel, s: int, rho: float, common: float
) -> np.ndarray:
    """(n, s) synthetic outcomes: per-market AR(1) on the period grid (independent across
    markets) plus a common AR(1) with a N(0, 1) loading per market (share `common`)."""
    g = p.mask.shape[0]

    def ar1() -> np.ndarray:
        e = rng.standard_normal((g, s))
        u = np.zeros((g, s))
        for t in range(1, g):
            u[t] = rho * u[t - 1] + e[t]
        return u

    f = ar1()
    y = np.zeros((len(p.d), s))
    for j in range(p.mask.shape[1]):
        rows = np.flatnonzero(p.mk == j)
        if len(rows):
            lam = rng.standard_normal()
            v = math.sqrt(1 - common) * ar1() + math.sqrt(common) * lam * f
            y[rows] = v[p.d[rows] - p.q0]
    return y


def posthoc_report(draws: int = 200) -> str:  # pragma: no cover - needs the cache
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# panel-dk-size-1: post hoc diagnostics (after the card's run), {now} UTC", ""]
    lines += [
        "## Is S slower or more coherent than the real dose?",
        "",
        f"{draws} draws each (seed 1). Low-frequency share: periodogram power at periods >= 10 "
        "years. First-eigen share: largest eigenvalue / trace of the cross-market correlation "
        "matrix over the last 25 years (quarterly) or 25 years (W57) of periods where >= 80% of "
        "markets are defined. Independent IAAFT: the gates' own surrogate family (one market at "
        "a time), demeaned by period. Mean [5%, 95%].",
        "",
        "| Gate | real low-freq | S | indep IAAFT | real first-eigen (markets) | S | indep IAAFT |",
        "|---|---:|---|---|---:|---|---|",
    ]
    for name in GATES:
        gp = load_gate(name)
        mask, grid = gp.p.mask, gp.grid
        rng = np.random.default_rng(1)
        per = 40 if gp.per_year == 4 else 10
        common = np.flatnonzero(mask.mean(axis=1) >= 0.8)
        common = common[common >= common.max() - (100 if gp.per_year == 4 else 25)]
        sd = shared_phase(rng, grid, mask, draws)
        ind = np.full_like(sd, np.nan)
        for m in range(grid.shape[1]):
            idx = np.flatnonzero(mask[:, m])
            if len(idx) >= 4:
                sur, _ = gatenull6.iaaft_batch(rng, grid[idx, m][:, None], draws, IAAFT_ROUNDS)
                ind[idx, m, :] = sur[:, 0, :]
        ind = demean(ind, mask)
        cells = []
        for x in (grid[:, :, None], sd, ind):
            ls = low_share(x, mask, per)
            es, nm = eigen_share(x, mask, common)
            cells.append((ls, es, nm))

        def q(a: np.ndarray) -> str:
            return f"{a.mean():.3f} [{np.quantile(a, 0.05):.3f}, {np.quantile(a, 0.95):.3f}]"

        lines.append(
            f"| {name} | {cells[0][0][0]:.3f} | {q(cells[1][0])} | {q(cells[2][0])} | "
            f"{cells[0][1][0]:.3f} ({cells[0][2]}) | {q(cells[1][1])} | {q(cells[2][1])} |"
        )
    lines += [
        "",
        "## Which outcome makes the t oversized? S and SI doses against synthetic outcomes",
        "",
        f"{draws} draws per dose family (seed 11), the same draws for every outcome; P(abs t >= 2) "
        "(SD of t). AR(1) outcomes on the quarter grid, independent across markets, or with a "
        "common AR(1) carrying half the variance (random loadings).",
        "",
        "| Gate | dose | iid y | AR(1) 0.75 | AR(1) 0.95 | AR(1) 0.95, common 0.5 | real y |",
        "|---|---|---|---|---|---|---|",
    ]
    for name in ("W53", "W59"):
        gp = load_gate(name)
        pp = gp.p
        rng = np.random.default_rng(11)
        ys: list[np.ndarray | None] = [
            rng.standard_normal((len(pp.d), draws)),
            _ar_outcome(rng, pp, draws, 0.75, 0.0),
            _ar_outcome(rng, pp, draws, 0.95, 0.0),
            _ar_outcome(rng, pp, draws, 0.95, 0.5),
            None,
        ]
        for lab, shared in (("S", True), ("SI", False)):
            dz = shared_phase(rng, gp.grid, pp.mask, draws, shared=shared)
            x = g5.row_values(pp, dz, 0)
            out = []
            for yy in ys:
                _, t = g5.dk_t(pp, 0, x, yy)
                out.append(f"{100 * float(np.mean(np.abs(t) >= 2)):.1f} ({t.std(ddof=1):.2f})")
            lines.append(f"| {name} | {lab} | " + " | ".join(out) + " |")
    lines += [
        "",
        "## Does S keep the real lagged cross-market correlations? (reviewer's check)",
        "",
        "100 draws per dose family (seed 21). For each ordered market pair, corr(D_a(t), "
        "D_b(t - lag)) on the real dose and its mean over the null draws; the table shows the "
        "correlation across pairs of the real values with the null means (1 = the null keeps "
        "each pair's lagged correlation; 0 = it keeps none), and the mean abs real pair "
        "correlation.",
        "",
        "| Gate | lag (quarters) | pairs | mean abs real corr | S: corr(real, null mean) | "
        "SI: corr(real, null mean) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name in ("W53", "W56", "W59"):
        gp = load_gate(name)
        mask, grid = gp.p.mask, gp.grid
        rng = np.random.default_rng(21)
        fams = [shared_phase(rng, grid, mask, 100, shared=sh) for sh in (True, False)]
        for lag in (0, 4, 12):
            real = lagged_pair_corr(grid[:, :, None], mask, lag)[:, 0]
            cs = [float(np.corrcoef(real, lagged_pair_corr(f_, mask, lag).mean(axis=1))[0, 1])
                  for f_ in fams]  # fmt: skip
            lines.append(
                f"| {name} | {lag} | {len(real)} | {float(np.abs(real).mean()):.2f} | "
                f"{cs[0]:+.2f} | {cs[1]:+.2f} |"
            )
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    if argv[0] == "real":
        txt = real_report()
        (RESULTS / "panel-dk-size-1-real.md").write_text(txt)
        print(txt)
    elif argv[0] == "run":
        run(argv[1], argv[2], int(argv[3]))
    elif argv[0] == "posthoc":
        txt = posthoc_report()
        (RESULTS / "panel-dk-size-1-posthoc.md").write_text(txt)
        print(txt)
    elif argv[0] == "report":
        txt = report()
        (RESULTS / "panel-dk-size-1.md").write_text(txt)
        print(txt)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1:])
