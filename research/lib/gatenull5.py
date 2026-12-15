"""Lane gate-null-5: the earlier-dose ("shifted") null for slow cyclic panel doses
(research/cards/gate-null-5.md; card pushed before this script's first run).

Synthetic slow cyclic doses (AR(2) with a spectral peak at 8-15 years, partly common across
markets, demeaned by quarter) against W53 `hh-credit`'s real cross-country outcome panel
(hhcredit1: 21 markets' 12-month relative USD return, controls c12 c36, market dummies,
Driscoll-Kraay by quarter, 6 lags). Measures the shifted family's centre, the gate's
false-pass rate per predicted sign, and three remedies (A centring, B in-phase shifts, C
per-market circular shifts) for size and power. Also the real W53 gate under each remedy.

Methods study only: no strategy, no new gate. The cached files are untrusted downloads: run
with `python -I`.

    uv run python -I research/lib/gatenull5.py real  # Part 1 -> results/gate-null-5-real.md
    uv run python -I research/lib/gatenull5.py sim   # Parts 2-3 -> results/gate-null-5-sim.md

Pure functions are tested offline in tests/test_gatenull5.py (the vectorised statistic equals
hhcredit1.fit).
"""

from __future__ import annotations

import math
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull4  # noqa: E402
import hhcredit1 as hc  # noqa: E402
from snaps import BIS_CORP_CREDIT, CORP_CREDIT_P8V_PIN, p8_guard, p8_series  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
SHIFTS = hc.SHIFTS  # 13..52 quarters, W53's family
N_PL = 40  # placebos per family
INPHASE_W = 10  # B: shifts round(P^) - 10 .. round(P^) + 10
P_RANGE = (23.0, 62.0)  # B: P^ outside -> fall back to the status-quo shifted family
K_MAX = int(P_RANGE[1]) + INPHASE_W  # largest shift ever needed
CIRC_MIN = 13  # C: circular offsets in [13, n_i - 13]
R_AR = 0.97  # AR(2) modulus of the cyclic cells
LEAN = 0.91 / 1.20  # W53's lean in family SDs (0.76)
SEED = 5355
BURN = 400


# ------------------------------------------------------------------ AR(2) helpers


def ar2_coefs(period: float, r: float = R_AR) -> tuple[float, float]:
    """(a1, a2) of x_t = a1 x_{t-1} + a2 x_{t-2} + e with complex roots r e^{+-i 2 pi / P}."""
    w = 2 * math.pi / period
    return 2 * r * math.cos(w), -r * r


def ar2_period(a1: float, a2: float) -> float:
    """Peak period 2 pi / w of the AR(2)'s complex roots (from z^2 - a1 z - a2 = 0); NaN if
    the roots are real."""
    if a2 >= 0 or a1 * a1 + 4 * a2 >= 0:
        return math.nan
    c = a1 / (2 * math.sqrt(-a2))
    return 2 * math.pi / math.acos(max(-1.0, min(1.0, c)))


def ar2_var(a1: float, a2: float) -> float:
    """Stationary variance of the AR(2) with unit innovation variance."""
    return (1 - a2) / ((1 + a2) * ((1 - a2) ** 2 - a1 * a1))


def ar2_paths(
    rng: np.random.Generator, n: int, shape: tuple[int, ...], a1: float, a2: float
) -> np.ndarray:
    """(n, *shape) stationary Gaussian AR(2) paths with unit marginal SD (burn-in BURN)."""
    sc = 1 / math.sqrt(ar2_var(a1, a2))
    e = rng.standard_normal((n + BURN, *shape)) * sc
    x = np.zeros((n + BURN, *shape))
    for i in range(2, n + BURN):
        x[i] = a1 * x[i - 1] + a2 * x[i - 2] + e[i]
    out: np.ndarray = x[BURN:]
    return out


def fit_ar2(d: np.ndarray, mask: np.ndarray) -> tuple[float, float]:
    """Pooled OLS (no constant) of D_t on D_{t-1}, D_{t-2} within market, each market's D
    demeaned over its defined quarters; d (Q, M), mask (Q, M) (contiguous per market)."""
    num = np.zeros(2)
    den = np.zeros((2, 2))
    for m in range(d.shape[1]):
        v = d[mask[:, m], m]
        if len(v) < 5:
            continue
        v = v - v.mean()
        y, x1, x2 = v[2:], v[1:-1], v[:-2]
        xx = np.column_stack([x1, x2])
        num += xx.T @ y
        den += xx.T @ xx
    a = np.linalg.solve(den, num)
    return float(a[0]), float(a[1])


def fit_ar2_batch(d: np.ndarray, mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """fit_ar2 for each simulation: d (Q, M, S) -> (a1 (S,), a2 (S,))."""
    s = d.shape[2]
    num = np.zeros((s, 2))
    den = np.zeros((s, 2, 2))
    for m in range(d.shape[1]):
        v = d[mask[:, m], m, :]  # (n, S)
        if v.shape[0] < 5:
            continue
        v = v - v.mean(axis=0)
        y, x1, x2 = v[2:], v[1:-1], v[:-2]
        num[:, 0] += (x1 * y).sum(axis=0)
        num[:, 1] += (x2 * y).sum(axis=0)
        den[:, 0, 0] += (x1 * x1).sum(axis=0)
        den[:, 1, 1] += (x2 * x2).sum(axis=0)
        den[:, 0, 1] += (x1 * x2).sum(axis=0)
    den[:, 1, 0] = den[:, 0, 1]
    a = np.linalg.solve(den, num[:, :, None])[:, :, 0]
    return a[:, 0], a[:, 1]


def ar2_period_batch(a1: np.ndarray, a2: np.ndarray) -> np.ndarray:
    return np.array([ar2_period(float(p), float(q)) for p, q in zip(a1, a2, strict=True)])


def pooled_acf_arr(d: np.ndarray, mask: np.ndarray, lag: int) -> float:
    """hhcredit1.pooled_acf for d (Q, M) with mask (Q, M), contiguous per market."""
    num = den = 0.0
    for m in range(d.shape[1]):
        v = d[mask[:, m], m]
        if len(v) < 3:
            continue
        v = v - v.mean()
        num += float(v[lag:] @ v[:-lag])
        den += float(v @ v)
    return num / den


# ------------------------------------------------------------------ the panel and its statistic


@dataclass
class Panel:
    """W53's rows as arrays. Row n: market index mk[n], decision quarter d[n]; dose grid
    quarters q0 .. q0 + Q - 1; mask[q, m] = dose defined (contiguous per market)."""

    markets: list[str]
    mk: np.ndarray
    d: np.ndarray
    y: np.ndarray  # 100 x relative 12-month return
    ctrl: np.ndarray  # (n, 2): c12, c36
    lags: int
    q0: int
    mask: np.ndarray  # (Q, M)
    sub: dict[int, Sub] = field(default_factory=dict)


@dataclass
class Sub:
    """Precomputed pieces for the rows kept at shift k."""

    keep: np.ndarray  # row indices
    q: np.ndarray  # orthonormal basis of the kept rows' [controls, dummies]
    p0: np.ndarray  # period index on a full grid
    np_: int  # grid length


def panel_from_rows(
    rows: Sequence[hc.Row], dose: Mapping[str, Mapping[int, float]], lags: int = hc.LAGS
) -> Panel:
    """Panel arrays from hhcredit1 rows and the dose dict (only its defined quarters are used)."""
    markets = sorted(dose)
    mi_ = {c: j for j, c in enumerate(markets)}
    q0 = min(min(s) for s in dose.values() if s)
    q1 = max(max(s) for s in dose.values() if s)
    mask = np.zeros((q1 - q0 + 1, len(markets)), dtype=bool)
    for c, s in dose.items():
        ds = sorted(s)
        if ds and ds[-1] - ds[0] + 1 != len(ds):
            raise ValueError(f"dose quarters of {c} are not contiguous")
        for q in ds:
            mask[q - q0, mi_[c]] = True
    return Panel(
        markets=markets,
        mk=np.array([mi_[r[0]] for r in rows]),
        d=np.array([r[1] for r in rows]),
        y=np.array([100.0 * r[2] for r in rows]),
        ctrl=np.array([[r[3], r[4]] for r in rows]),
        lags=lags,
        q0=q0,
        mask=mask,
    )


def defined(p: Panel, k: int) -> np.ndarray:
    """Rows whose dose at d - k is defined."""
    q = p.d - k - p.q0
    ok = (q >= 0) & (q < p.mask.shape[0])
    out = np.zeros(len(p.d), dtype=bool)
    out[ok] = p.mask[q[ok], p.mk[ok]]
    return out


def sub(p: Panel, k: int) -> Sub:
    if k not in p.sub:
        keep = np.flatnonzero(defined(p, k))
        mk = p.mk[keep]
        dummies = (mk[:, None] == np.unique(mk)[None, :]).astype(float)
        z = np.column_stack([p.ctrl[keep], dummies])
        q, _ = np.linalg.qr(z)
        dd = p.d[keep]
        p0 = dd - dd.min()
        p.sub[k] = Sub(keep=keep, q=q, p0=p0, np_=int(p0.max()) + 1)
    return p.sub[k]


def dk_t(
    p: Panel, k: int, x: np.ndarray, y: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """(b, t) per column of x (n_k, J), the dose values on the rows kept at shift k, in
    100 y ~ x + c12 + c36 + market dummies, Driscoll-Kraay by quarter (p.lags): the statistic
    of hhcredit1.fit by Frisch-Waugh. y: None (the real outcome), or (n_k, J) one per column."""
    s = sub(p, k)
    q = s.q
    yy = p.y[s.keep][:, None] if y is None else y
    xt = x - q @ (q.T @ x)
    yt = yy - q @ (q.T @ yy)
    sxx = (xt * xt).sum(axis=0)
    b = (xt * yt).sum(axis=0) / sxx
    a = xt * (yt - xt * b)
    g = np.zeros((s.np_, a.shape[1]))
    np.add.at(g, s.p0, a)
    v = (g * g).sum(axis=0)
    for lag in range(1, p.lags + 1):
        v += 2 * (1 - lag / (p.lags + 1)) * (g[lag:] * g[:-lag]).sum(axis=0)
    t = np.where(v > 0, b * sxx / np.sqrt(np.where(v > 0, v, 1.0)), np.nan)
    return b, t


# ------------------------------------------------------------------ synthetic doses


def demean_masked(x: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """x (Q, M, ...) -> x minus the mean over the markets defined at each quarter; NaN where
    undefined (hhcredit1.demean on arrays)."""
    m = mask.reshape(mask.shape + (1,) * (x.ndim - 2))
    cnt = np.maximum(mask.sum(axis=1), 1).reshape((-1,) + (1,) * (x.ndim - 2))
    mean = np.where(m, x, 0.0).sum(axis=1) / cnt
    out: np.ndarray = np.where(m, x - mean[:, None], np.nan)
    return out


def synth_doses(
    rng: np.random.Generator, mask: np.ndarray, s: int, a1: float, a2: float, c: float
) -> np.ndarray:
    """(Q, M, S) demeaned synthetic doses: sqrt(c) lambda_i f(d) + sqrt(1 - c) u_i(d), f and
    u_i unit-SD AR(2), lambda_i ~ N(0, 1) per simulation, then demeaned across markets."""
    nq, nm = mask.shape
    u = ar2_paths(rng, nq, (nm, s), a1, a2)
    x = math.sqrt(1 - c) * u
    if c > 0:
        f = ar2_paths(rng, nq, (s,), a1, a2)
        lam = rng.standard_normal((nm, s))
        x = x + math.sqrt(c) * lam[None] * f[:, None, :]
    return demean_masked(x, mask)


def row_values(p: Panel, dz: np.ndarray, k: int) -> np.ndarray:
    """Dose at d - k for the rows kept at shift k: dz (Q, M, S) -> (n_k, S)."""
    s = sub(p, k)
    out: np.ndarray = dz[p.d[s.keep] - k - p.q0, p.mk[s.keep]]
    return out


def market_spans(p: Panel) -> list[tuple[int, int]]:
    """(first grid index, length) of each market's defined quarters."""
    out = []
    for m in range(p.mask.shape[1]):
        idx = np.flatnonzero(p.mask[:, m])
        out.append((int(idx[0]), len(idx)) if len(idx) else (0, 0))
    return out


def surrogate_rows(p: Panel, dz: np.ndarray, rng: np.random.Generator, m: int = N_PL) -> np.ndarray:
    """(n, S, m) dose values on the true rows from phase-randomised surrogates of each market's
    D over its defined quarters (independent across markets, not re-demeaned)."""
    n, s = len(p.d), dz.shape[2]
    out = np.empty((n, s, m))
    gi = p.d - p.q0
    for j, (a, ln) in enumerate(market_spans(p)):
        rows = np.flatnonzero(p.mk == j)
        if not len(rows):
            continue
        sur = gatenull4.phase_surr_batch(rng, dz[a : a + ln, j, :], m)  # (ln, S, m)
        out[rows] = sur[gi[rows] - a]
    return out


def circular_offsets(
    rng: np.random.Generator, lengths: Sequence[int], s: int, m: int = N_PL
) -> np.ndarray:
    """(M, S, m) offsets uniform on [CIRC_MIN, n_i - CIRC_MIN] per market (0 if too short)."""
    out = np.zeros((len(lengths), s, m), dtype=int)
    for j, ln in enumerate(lengths):
        if ln >= 2 * CIRC_MIN + 1:
            out[j] = rng.integers(CIRC_MIN, ln - CIRC_MIN + 1, size=(s, m))
    return out


def circular_rows(p: Panel, dz: np.ndarray, off: np.ndarray) -> np.ndarray:
    """(n, S, m): each market's D rotated by off[i, s, j] within its defined quarters
    (position pos takes the value at (pos - off) mod n_i)."""
    n, s = len(p.d), dz.shape[2]
    m = off.shape[2]
    out = np.empty((n, s, m))
    gi = p.d - p.q0
    for j, (a, ln) in enumerate(market_spans(p)):
        rows = np.flatnonzero(p.mk == j)
        if not len(rows):
            continue
        pos = gi[rows] - a  # (r,)
        src = (pos[:, None, None] - off[j][None]) % ln  # (r, S, m)
        col = np.arange(s)[None, :, None]
        out[rows] = dz[a + src, j, np.broadcast_to(col, src.shape)]
    return out


# ------------------------------------------------------------------ gate rules


def rank_pred(t: np.ndarray, pl: np.ndarray, sign: int) -> np.ndarray:
    """Rank on the predicted side, hhcredit1.rank_low's convention (strict; NaN ignored):
    sign -1: 1 + #(placebo < t); +1: 1 + #(placebo > t). t (S,), pl (S, K)."""
    if sign < 0:
        return 1 + (pl < t[:, None]).sum(axis=1)
    return 1 + (pl > t[:, None]).sum(axis=1)


def rules(
    t0: np.ndarray,
    ts: np.ndarray,
    tu: np.ndarray,
    tc: np.ndarray,
    tb: np.ndarray,
    b_ok: np.ndarray,
    sign: int,
) -> dict[str, np.ndarray]:
    """Pass indicators per rule for one predicted sign. t0 (S,); ts shifted (S, 40); tu
    surrogates (S, 40); tc circular (S, 40); tb in-phase (S, 21), used where b_ok, else the
    status quo."""
    tz = sign * t0 >= 2
    rs = rank_pred(t0, ts, sign) <= 2
    ru = rank_pred(t0, tu, sign) <= 2
    rc = rank_pred(t0, tc, sign) <= 2
    rb = rank_pred(t0, tb, sign) <= 1
    med = np.median(ts, axis=1)
    both = tz & rs & ru
    return {
        "rank_only": rs,
        "shift_only": tz & rs,
        "surr_only": tz & ru,
        "both": both,
        "A": (sign * (t0 - med) >= 2) & rs & ru,
        "B": np.where(b_ok, tz & rb & ru, both),
        "C": tz & rc & ru,
    }


RULES = ("rank_only", "shift_only", "surr_only", "both", "A", "B", "C")


def lean(ts: np.ndarray) -> np.ndarray:
    """Shifted median in family SDs (ddof 1), per simulation."""
    out: np.ndarray = np.median(ts, axis=1) / ts.std(axis=1, ddof=1)
    return out


# ------------------------------------------------------------------ one simulation cell


@dataclass
class Cell:
    name: str
    a1: float
    a2: float
    c: float
    r2: float = 0.0  # planted share of y's variance (power); 0 = null; effect sign b < 0
    sims: int = 2000
    cid: int = 0
    lean_ref: float = LEAN  # post hoc: a second reference lean (W54's 0.90)


def run_cell(p: Panel, cell: Cell, batch: int = 50) -> dict[str, float]:
    rng = np.random.default_rng([SEED, cell.cid, round(cell.r2 * 1000)])
    lengths = [ln for _, ln in market_spans(p)]
    ks = list(range(min(SHIFTS), K_MAX + 1))
    for k in ks:
        sub(p, k)
    acc: dict[str, list[np.ndarray]] = {}

    def add(key: str, v: np.ndarray) -> None:
        acc.setdefault(key, []).append(v)

    n = len(p.d)
    done = 0
    while done < cell.sims:
        s = min(batch, cell.sims - done)
        dz = synth_doses(rng, p.mask, s, cell.a1, cell.a2, cell.c)
        x0 = row_values(p, dz, 0)  # (n, S)
        if cell.r2 > 0:
            beta = -math.sqrt(cell.r2 / (1 - cell.r2)) * p.y.std() / x0.std(axis=0)
            ysim: np.ndarray | None = p.y[:, None] + beta[None] * x0  # (n, S)
        else:
            ysim = None
        xu = surrogate_rows(p, dz, rng)
        xc = circular_rows(p, dz, circular_offsets(rng, lengths, s))

        def full(xx: np.ndarray, ys: np.ndarray | None = ysim, s: int = s) -> np.ndarray:
            m = xx.shape[2]  # (n, S, m) -> t (S, m)
            yy = None if ys is None else np.repeat(ys, m, axis=1)
            return dk_t(p, 0, xx.reshape(n, s * m), yy)[1].reshape(s, m)

        t0 = dk_t(p, 0, x0, ysim)[1]
        tu = full(xu)
        tc = full(xc)
        tk = np.empty((s, len(ks)))
        for j, k in enumerate(ks):
            keep = sub(p, k).keep
            yk = None if ysim is None else ysim[keep]
            tk[:, j] = dk_t(p, k, row_values(p, dz, k), yk)[1]
        ts = tk[:, : len(SHIFTS)]
        a1, a2 = fit_ar2_batch(dz, p.mask)
        ph = ar2_period_batch(a1, a2)
        b_ok = np.isfinite(ph) & (ph >= P_RANGE[0]) & (ph <= P_RANGE[1])
        tb = np.full((s, 2 * INPHASE_W + 1), np.nan)
        for i in np.flatnonzero(b_ok):
            kk = [
                k for k in range(round(ph[i]) - INPHASE_W, round(ph[i]) + INPHASE_W + 1) if k >= 13
            ]
            tb[i, : len(kk)] = tk[i, [k - ks[0] for k in kk]]
        for sign, lab in ((-1, "neg"), (1, "pos")):
            for r, v in rules(t0, ts, tu, tc, tb, b_ok, sign).items():
                add(f"{r}_{lab}", v)
            add(f"leanto_{lab}", sign * lean(ts) >= LEAN)
        add("t0", t0)
        add("med", np.median(ts, axis=1))
        add("lean", lean(ts))
        add("sd_shift", ts.std(axis=1, ddof=1))
        add("sd_surr", tu.std(axis=1, ddof=1))
        add("med_surr", np.median(tu, axis=1))
        add("period", ph)
        add("b_ok", b_ok)
        if done == 0:
            add("acf1", np.array([pooled_acf_arr(dz[:, :, i], p.mask, 1) for i in range(s)]))
            add("acf4", np.array([pooled_acf_arr(dz[:, :, i], p.mask, 4) for i in range(s)]))
        done += s
    a = {k: np.concatenate(v) for k, v in acc.items()}
    out: dict[str, float] = {"sims": float(cell.sims)}
    for r in RULES:
        for lab in ("neg", "pos"):
            out[f"{r}_{lab}"] = 100 * float(a[f"{r}_{lab}"].mean())
        out[f"{r}_mean"] = (out[f"{r}_neg"] + out[f"{r}_pos"]) / 2
    lv = a["lean"]
    out["offc1"] = 100 * float(np.mean(np.abs(lv) >= 1))
    out["lean_w53"] = 100 * float(np.mean(lv <= -LEAN))  # toward b < 0 by >= W53's lean
    out["lean_ref"] = 100 * float(np.mean(lv <= -cell.lean_ref))
    out["med_q05"], out["med_q50"], out["med_q95"] = (
        float(q) for q in np.quantile(a["med"], [0.05, 0.5, 0.95])
    )
    out["med_abs_mean"] = float(np.abs(a["med"]).mean())
    out["sd_shift"] = float(a["sd_shift"].mean())
    out["sd_surr"] = float(a["sd_surr"].mean())
    out["sd_t0"] = float(a["t0"].std())
    out["med_surr_abs"] = float(np.abs(a["med_surr"]).mean())
    out["corr_t0_med"] = float(np.corrcoef(a["t0"], a["med"])[0, 1])
    out["b_ok"] = 100 * float(a["b_ok"].mean())
    out["period_med"] = float(np.nanmedian(a["period"]))
    out["acf1"] = float(a["acf1"].mean())
    out["acf4"] = float(a["acf4"].mean())
    # Echo check: share of a W53-like lean among passes ("both"), both signs pooled.
    for r in ("both", "shift_only"):
        hit = np.concatenate([a[f"{r}_neg"], a[f"{r}_pos"]])
        ln_ = np.concatenate([a["leanto_neg"], a["leanto_pos"]])
        out[f"{r}_n"] = float(hit.sum())
        out[f"{r}_leanshare"] = 100 * float(ln_[hit].mean()) if hit.any() else math.nan
    # Conditional false-pass rate given a W53-like lean toward the predicted sign.
    hit = np.concatenate([a["both_neg"], a["both_pos"]])
    ln_ = np.concatenate([a["leanto_neg"], a["leanto_pos"]])
    out["both_given_lean"] = 100 * float(hit[ln_].mean()) if ln_.any() else math.nan
    out["both_given_nolean"] = 100 * float(hit[~ln_].mean())
    out["lean_rate"] = 100 * float(ln_.mean())
    if cell.r2 > 0:  # power: only the planted sign (b < 0) is meaningful
        hitn = a["both_neg"]
        out["power_leanshare"] = (
            100 * float(a["leanto_neg"][hitn].mean()) if hitn.any() else math.nan
        )
    return out


# ------------------------------------------------------------------ the real gate (Part 1)


def load_real() -> tuple[hc.Dose, list[hc.Row], hc.Spec]:  # pragma: no cover - needs the cache
    vint = hc.load_vintages()
    x = {}
    for c in hc.MARKETS:
        v = vint[c]
        x[c] = hc.dose_asknown(v, v[hc.FIRST_VINTAGE], 0, hc.LAST_D)
    dose = hc.demean(x)
    rets, _ = hc.load_rets(0)
    e = hc.excess(rets)
    spec = hc.Spec()
    return dose, hc.base_rows(e, dose, spec), spec


def circular_dose(dose: hc.Dose, off: Mapping[str, int]) -> hc.Dose:
    """Each market's D rotated by off[market] within its own defined quarters (in time order;
    position pos takes the value at (pos - off) mod n)."""
    out: hc.Dose = {}
    for c, s in dose.items():
        ds = sorted(s)
        v = [s[d] for d in ds]
        n = len(ds)
        o = off.get(c, 0)
        out[c] = {d: v[(j - o) % n] for j, d in enumerate(ds)} if n else {}
    return out


def to_grid(p: Panel, dose: hc.Dose) -> np.ndarray:
    """(Q, M) array of a dose dict on the panel's grid (NaN where undefined)."""
    g = np.full(p.mask.shape, np.nan)
    for j, c in enumerate(p.markets):
        for d, v in dose.get(c, {}).items():
            g[d - p.q0, j] = v
    return g


def fmt(v: float, d: int = 2) -> str:
    return "nan" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:+.{d}f}"


def load_w54() -> tuple[hc.Dose, list[hc.Row], hc.Spec]:  # pragma: no cover - needs the cache
    """W54 `corp-credit`'s dose and rows (corp-credit-1, PR #258), rebuilt here from its cached
    P8 vintage files with hhcredit1's functions (corpcredit1.doses: BIS credit to non-financial
    corporations, P8 copy, as-known from
    2016Q2, lagged first vintage before), so this branch does not depend on #258."""
    p8_guard(CORP_CREDIT_P8V_PIN, "W54")  # P8-origin: reproduction of W54 only (p8-slip-2)
    folder = hc.cache() / CORP_CREDIT_P8V_PIN
    x = {}
    for c in hc.MARKETS:
        v: dict[str, hc.Series] = {}
        for f in sorted(folder.glob(f"{p8_series(BIS_CORP_CREDIT, c)}_*.csv")):
            v.update(hc.parse_vintages(f.read_text()))
        x[c] = hc.dose_asknown(v, v.get(hc.FIRST_VINTAGE, {}), 0, hc.LAST_D)
    dose = hc.demean(x)
    rets, _ = hc.load_rets(0)
    spec = hc.Spec()
    return dose, hc.base_rows(hc.excess(rets), dose, spec), spec


def load_w54_open() -> tuple[hc.Dose, list[hc.Row], hc.Spec]:  # pragma: no cover - cache
    """W54's design on the open BIS copy (p8-resource-2): one current vintage, so the dose is
    the latest-vintage cell's (L = d - 2 for every d), not the gate's as-known dose."""
    x = {
        c: hc.dose_fixed(s, 0, hc.LAST_D) for c, s in hc.p8r2.load_open("corp", hc.MARKETS).items()
    }
    dose = hc.demean(x)
    rets, _ = hc.load_rets(0)
    spec = hc.Spec()
    return dose, hc.base_rows(hc.excess(rets), dose, spec), spec


def real_report(gate: str = "W53") -> str:  # pragma: no cover - needs the cache
    dose, rows, spec = load_real() if gate == "W53" else load_w54()
    surr_seed = hc.SEED if gate == "W53" else 5454  # each gate's own IAAFT seed
    p = panel_from_rows(rows, dose)
    b0, t0, n0 = hc.fit(rows, dose, spec)
    pl = [hc.fit(rows, dose, spec, k) for k in SHIFTS]
    ts = np.array([q[1] for q in pl])
    st = np.array([hc.fit(rows, s, spec)[1] for s in hc.surrogates(dose, seed=surr_seed)])
    r_shift = hc.rank_low(t0, ts.tolist())
    r_surr = hc.rank_low(t0, st.tolist())
    grid = to_grid(p, dose)
    # echo: rho_k on the rows kept at k
    rho = []
    for k in SHIFTS:
        keep = [r for r in rows if r[1] - k in dose[r[0]]]
        a = np.array([dose[r[0]][r[1]] for r in keep])
        bb = np.array([dose[r[0]][r[1] - k] for r in keep])
        rho.append(float(np.corrcoef(a, bb)[0, 1]))
    rho_a = np.array(rho)
    xe = rho_a * t0
    slope, icpt = np.polyfit(xe, ts, 1)
    r_echo = float(np.corrcoef(xe, ts)[0, 1])
    # vectorised statistic check on the real dose
    tv = dk_t(p, 0, row_values(p, grid[:, :, None], 0))[1][0]
    # B: own period
    a1, a2 = fit_ar2(np.nan_to_num(grid), p.mask)
    ph = ar2_period(a1, a2)
    lines = [
        f"# gate-null-5 Part 1: the real {gate} gate, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC",
        "",
    ]
    lines.append(
        f"Reproduction: b {fmt(b0, 3)}, t {fmt(t0)} ({n0} rows; vectorised copy {fmt(tv, 4)}); "
        "shifted "
        f"median {fmt(float(np.median(ts)))}, SD {ts.std(ddof=1):.2f}, rank {r_shift} of 41; IAAFT "
        f"rank {r_surr} of 41 (median {fmt(float(np.median(st)))}, SD {st.std(ddof=1):.2f})."
    )
    lines.append(
        f"Pooled acf of D: lag 1 {pooled_acf_arr(np.nan_to_num(grid), p.mask, 1):+.3f}, lag 4 "
        f"{pooled_acf_arr(np.nan_to_num(grid), p.mask, 4):+.3f}; pooled AR(2) a1 {a1:+.4f}, a2 "
        f"{a2:+.4f}, peak period {ph:.1f} quarters."
    )
    lines += ["", "## Echo: t_k against rho_k x t_0", ""]
    lines.append(
        f"Slope of t_k on rho_k x t_0 {slope:+.2f} (intercept {icpt:+.2f}), corr {r_echo:+.2f}, "
        "40 shifts."
    )
    lines += ["", "| k | rho_k | t_k | rho_k x t_0 | rows |", "|---:|---:|---:|---:|---:|"]
    for k, r, q in zip(SHIFTS, rho, pl, strict=True):
        lines.append(f"| {k} | {r:+.2f} | {fmt(q[1])} | {fmt(r * t0)} | {q[2]} |")
    # remedies
    med = float(np.median(ts))
    lines += ["", "## Remedies on the real gate", ""]
    lines.append(
        f"- Status quo (both): t {fmt(t0)}, ranks {r_shift} / {r_surr}: "
        f"{'PASS' if hc.passes(b0, t0, r_shift, r_surr) else 'FAIL'}."
    )
    lines.append(
        f"- A (centre): t - median = {fmt(t0 - med)}: "
        f"{'PASS' if (t0 - med <= -2 and r_shift <= 2 and r_surr <= 2) else 'FAIL'}."
    )
    if math.isfinite(ph) and P_RANGE[0] <= ph <= P_RANGE[1]:
        kk = [k for k in range(round(ph) - INPHASE_W, round(ph) + INPHASE_W + 1) if k >= 13]
        tb = [hc.fit(rows, dose, spec, k) for k in kk]
        rb = hc.rank_low(t0, [q[1] for q in tb])
        okb = t0 <= -2 and rb <= 1 and r_surr <= 2
        lines.append(
            f"- B (in-phase shifts k = {kk[0]}..{kk[-1]}, P^ {ph:.1f}): rank {rb} of "
            f"{len(kk) + 1}; placebo t "
            + ", ".join(f"k {k} {fmt(q[1])}" for k, q in zip(kk, tb, strict=True))
            + f": {'PASS' if okb else 'FAIL'}."
        )
    else:
        lines.append(f"- B: P^ {ph:.1f} outside {P_RANGE}: falls back to the status quo.")
    rng = np.random.default_rng(SEED)
    lens = {c: len(dose[c]) for c in sorted(dose)}
    tcs = []
    for _ in range(N_PL):
        off = {
            c: int(rng.integers(CIRC_MIN, n - CIRC_MIN + 1)) if n >= 2 * CIRC_MIN + 1 else 0
            for c, n in lens.items()
        }
        tcs.append(hc.fit(rows, circular_dose(dose, off), spec)[1])
    tc = np.array(tcs)
    rc = hc.rank_low(t0, tcs)
    lines.append(
        f"- C (per-market circular shifts, seed {SEED}): median {fmt(float(np.median(tc)))}, SD "
        f"{tc.std(ddof=1):.2f}, 5/95% {fmt(float(np.quantile(tc, 0.05)))} / "
        f"{fmt(float(np.quantile(tc, 0.95)))}, "
        f"extremes {fmt(float(tc.min()))} / {fmt(float(tc.max()))}; rank {rc} of 41: "
        f"{'PASS' if (t0 <= -2 and rc <= 2 and r_surr <= 2) else 'FAIL'}."
    )
    lines.append(f"- {gate}'s lean: median / SD = {med / ts.std(ddof=1):+.2f} family SDs.")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ simulation report (Parts 2-3)


def cells(p: Panel, real_a: tuple[float, float]) -> list[Cell]:
    out = []
    cid = 0
    for per in (32, 48, 60):
        for c in (0.0, 0.5):
            cid += 1
            a1, a2 = ar2_coefs(per)
            out.append(Cell(f"P {per} q, c {c:.1f}", a1, a2, c, cid=cid))
    out.append(Cell("calibrated AR(2), c 0.5", real_a[0], real_a[1], 0.5, cid=7))
    return out


def sim_report(sims: int = 2000, psims: int = 1000) -> str:  # pragma: no cover - needs the cache
    dose, rows, _ = load_real()
    p = panel_from_rows(rows, dose)
    grid = to_grid(p, dose)
    real_a = fit_ar2(np.nan_to_num(grid), p.mask)
    lines = [f"# gate-null-5 Parts 2-3: simulation, run {datetime.now(UTC):%Y-%m-%d %H:%M} UTC", ""]
    lines.append(
        f"Outcome: W53's rows ({len(p.d)}), 100 x 12-month relative USD return, c12 c36, "
        f"market dummies, DK by quarter {p.lags} lags. Real D's pooled AR(2): a1 "
        f"{real_a[0]:+.4f}, a2 {real_a[1]:+.4f}, peak "
        f"{ar2_period(*real_a):.1f} quarters. Null cells {sims} simulations, power cells {psims}."
    )
    nulls: list[tuple[Cell, dict[str, float]]] = []
    for cell in cells(p, real_a):
        t1 = time.time()
        cell.sims = sims
        nulls.append((cell, run_cell(p, cell)))
        print(f"{cell.name}: {time.time() - t1:.0f} s", flush=True)
    pows: list[tuple[Cell, dict[str, float]]] = []
    for base in cells(p, real_a):
        for r2 in (0.01, 0.03):
            t1 = time.time()
            cell = Cell(base.name, base.a1, base.a2, base.c, r2=r2, sims=psims, cid=base.cid)
            pows.append((cell, run_cell(p, cell)))
            print(f"{cell.name} R2 {r2}: {time.time() - t1:.0f} s", flush=True)

    lines += ["", "## Dose cells and the shifted family's centre (null)", ""]
    lines.append(
        "| Cell | acf1 / acf4 | AR(2) peak (median) | B usable | SD t0 | SD shifted | SD surr "
        "| median shifted 5/50/95% | mean abs median | share abs(median) >= 1 family SD "
        "| lean toward b<0 >= W53's | corr(t0, median) |"
    )
    lines.append("|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|")
    for c, o in nulls:
        lines.append(
            f"| {c.name} | {o['acf1']:+.2f} / {o['acf4']:+.2f} | {o['period_med']:.1f} | "
            f"{o['b_ok']:.0f}% | "
            f"{o['sd_t0']:.2f} | {o['sd_shift']:.2f} | {o['sd_surr']:.2f} | {o['med_q05']:+.2f} / "
            f"{o['med_q50']:+.2f} / {o['med_q95']:+.2f} | {o['med_abs_mean']:.2f} | "
            f"{o['offc1']:.1f}% | "
            f"{o['lean_w53']:.1f}% | {o['corr_t0_med']:+.2f} |"
        )
    lines += ["", "## False passes under the null, % (b < 0 / b > 0; mean)", ""]
    lines.append("| Cell | " + " | ".join(RULES) + " |")
    lines.append("|---|" + "---|" * len(RULES))
    for c, o in nulls:
        lines.append(
            f"| {c.name} | "
            + " | ".join(
                f"{o[f'{r}_neg']:.1f} / {o[f'{r}_pos']:.1f} ({o[f'{r}_mean']:.2f})" for r in RULES
            )
            + " |"
        )
    lines += ["", "## Echo check: a W53-like lean among passes (status quo 'both')", ""]
    lines.append(
        "| Cell | null: lean rate | null: P(pass given lean) | null: P(pass given no lean) "
        "| null passes (n) | null: lean share among passes | R2 1%: lean share among passes "
        "| R2 3%: lean share among passes |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    pw = {(c.cid, c.r2): o for c, o in pows}
    for c, o in nulls:
        p1, p3 = pw[(c.cid, 0.01)], pw[(c.cid, 0.03)]
        lines.append(
            f"| {c.name} | {o['lean_rate']:.1f}% | {o['both_given_lean']:.1f}% | "
            f"{o['both_given_nolean']:.1f}% | {o['both_n']:.0f} | {o['both_leanshare']:.0f}% | "
            f"{p1['power_leanshare']:.0f}% | {p3['power_leanshare']:.0f}% |"
        )
    lines += ["", "## Power, % (planted b < 0)", ""]
    lines.append("| Cell | R2 | " + " | ".join(RULES) + " |")
    lines.append("|---|---:|" + "---:|" * len(RULES))
    for c, o in pows:
        lines.append(
            f"| {c.name} | {c.r2:.0%} | " + " | ".join(f"{o[f'{r}_neg']:.1f}" for r in RULES) + " |"
        )
    lines.append("")
    return "\n".join(lines)


def main(arg: str) -> None:  # pragma: no cover - needs the cache
    RESULTS.mkdir(exist_ok=True)
    if arg == "real":
        txt = real_report()
        (RESULTS / "gate-null-5-real.md").write_text(txt)
    elif arg == "w54":  # post hoc (lead's request after the card): W54 corp-credit
        txt = real_report("W54")
        dose, rows, _ = load_w54()
        p = panel_from_rows(rows, dose)
        a1, a2 = fit_ar2(np.nan_to_num(to_grid(p, dose)), p.mask)
        cell = Cell(
            "W54-calibrated AR(2), c 0.5", a1, a2, 0.5, sims=2000, cid=54, lean_ref=1.21 / 1.34
        )
        o = run_cell(p, cell)
        txt += (
            f"\n## Post hoc null cell: AR(2) fitted to W54's D (a1 {a1:+.4f}, a2 {a2:+.4f}), "
            f"c 0.5, "
            f"W54's outcome rows, 2,000 simulations (cid 54)\n\n"
            f"- acf1 / acf4 {o['acf1']:+.2f} / {o['acf4']:+.2f}; SD t0 {o['sd_t0']:.2f}, shifted "
            f"{o['sd_shift']:.2f}, surrogates {o['sd_surr']:.2f}; shifted median 5/50/95% "
            f"{o['med_q05']:+.2f} / {o['med_q50']:+.2f} / {o['med_q95']:+.2f}.\n"
            f"- abs(median) >= 1 family SD: {o['offc1']:.1f}%; lean toward b < 0 >= W53's 0.76 SD: "
            f"{o['lean_w53']:.1f}%; >= W54's 0.90 SD: {o['lean_ref']:.1f}%.\n"
            f"- 'both' false passes b < 0 / b > 0: {o['both_neg']:.1f} / {o['both_pos']:.1f}; "
            f"P(pass given lean) {o['both_given_lean']:.1f}% vs {o['both_given_nolean']:.1f}% "
            f"without; lean share among null passes {o['both_leanshare']:.0f}% "
            f"(n {o['both_n']:.0f}); corr(t0, median) {o['corr_t0_med']:+.2f}.\n"
        )
        (RESULTS / "gate-null-5-w54.md").write_text(txt)
    elif arg == "sim":
        txt = sim_report()
        (RESULTS / "gate-null-5-sim.md").write_text(txt)
    elif arg == "smoke":
        dose, rows, _ = load_real()
        p = panel_from_rows(rows, dose)
        t1 = time.time()
        o = run_cell(p, Cell("smoke", *ar2_coefs(40), 0.5, sims=100, cid=99))
        txt = f"{time.time() - t1:.1f} s; keys {len(o)}"  # timing only, no rates printed
    else:
        raise SystemExit("usage: gatenull5.py real|w54|sim|smoke")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
