"""Lane acf-rule-1 (methods, descriptive only; card research/cards/acf-rule-1.md, pushed before
any number): is lag-1 acf the right trigger for the second (surrogate) placebo family?

Part 1: persistence measures of the gates whose surrogate family did not gate (acf1 < 0.8).
Part 2a: W63's real design on rotated outcomes, current DFA dose, shifted only vs both.
Part 2b: synthetic jittery and AR(1) doses on W60's real bond outcome, shifted only vs both.

    uv run python -I research/lib/acfrule1.py audit     # part 1 -> results/acf-rule-1-audit.md
    uv run python -I research/lib/acfrule1.py w63       # part 2a -> results/acf-rule-1-w63.md
    CLEAN=1 uv run python -I research/lib/acfrule1.py w63   # clean 2a -> acf-rule-1-w63-clean.md
    uv run python -I research/lib/acfrule1.py synth     # part 2b -> results/acf-rule-1-synth.md

The DFA estimator and the rotation helpers (`box_ms`, `window_alpha`, `rolling_modes`,
`rotation_map`, `offsets`, `beta_for`, `rank_high`) are copied from lane dfa-grid-1's
`research/lib/dfagrid1.py` (PR #288, not merged when this lane ran; merged since), unchanged.

Leak in the first part 2a run (review of #292, inherited from #288's first run): offsets
24..414 let a shifted placebo k = 25..103 meet the real alignment (o + k = 439, the span) for
o = 336..414, so the real W63 outcome was fitted on the current and grid doses inside the shifted
ranks of 40 draws. The CLEAN=1 run keeps only o <= n - 127 (as dfagrid1's CLEAN switch), prints
pass shares only, and supersedes it; no real-aligned t was printed or read.
"""

from __future__ import annotations

import math
import os
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import gatenull2 as g2  # noqa: E402
import gatepower as gp  # noqa: E402
from wide35 import SCALES, WINDOW  # noqa: E402

RESULTS = HERE.parent / "results"
LINE = 0.8  # the current rule's threshold
MISSIZE = 0.073  # gate-null-2's mis-size line
CLEAN = bool(os.environ.get("CLEAN"))
CLEAN_MARGIN = 127  # largest shift 103 + gap 24: o <= n - 127 keeps every placebo clean
Panel = Mapping[str, Mapping[int, float]]


# ------------------------------------------------------------------ persistence measures


def pooled_acf(x: Panel, lag: int) -> float:
    """Pooled within-unit lag-`lag` acf: each unit demeaned over its own values, pairs (t, t-lag)
    where both are present, summed over units."""
    num = den = 0.0
    for s in x.values():
        if len(s) < lag + 3:
            continue
        mu = sum(s.values()) / len(s)
        num += sum((v - mu) * (s[t - lag] - mu) for t, v in s.items() if t - lag in s)
        den += sum((v - mu) ** 2 for v in s.values())
    return num / den if den > 0 else math.nan


def longest_run(s: Mapping[int, float]) -> np.ndarray:
    """Values of the longest run of consecutive keys, in order."""
    ks = sorted(s)
    best: list[int] = []
    cur: list[int] = []
    for k in ks:
        cur = cur + [k] if cur and k == cur[-1] + 1 else [k]
        if len(cur) > len(best):
            best = cur
    return np.array([s[k] for k in best], dtype=float)


def lowfreq_share(x: np.ndarray, period: float) -> float:
    """Share of the demeaned series' periodogram variance at periods >= `period` steps."""
    v = x - x.mean()
    p = np.abs(np.fft.rfft(v)) ** 2
    f = np.fft.rfftfreq(len(v))
    w = np.where((f > 0) & (f < 0.5), 2.0, 1.0)  # one-sided weights
    w[0] = 0.0
    tot = float((w * p).sum())
    low = float((w * p)[(f > 0) & (f <= 1.0 / period)].sum())
    return low / tot if tot > 0 else math.nan


def ar1_lowfreq_ref(n: int, period: float, phi: float = LINE, m: int = 500, seed: int = 1) -> float:
    """Mean low-frequency share of a Gaussian AR(1) with `phi` and length n (m draws)."""
    rng = np.random.default_rng(seed)
    return float(np.mean([lowfreq_share(g2.ar1(rng, n, phi, 500), period) for _ in range(m)]))


@dataclass
class Persist:
    rho1: float
    rho2: float
    rho_l: float
    lag_l: int
    phi_l: float  # rho_L ** (1/L), nan if rho_L <= 0
    ratio: float  # rho2 / rho1, nan if rho1 < 0.2
    low: float  # low-frequency share (periods >= 2 years), pooled over units' longest runs
    low_ref: float  # the same for AR(1) phi 0.8 of the longest run's length
    n: int


def implied_root(rho: float, lag: int) -> float:
    return rho ** (1.0 / lag) if rho > 0 else math.nan


def persistence(x: Panel, lag_l: int, two_years: float, ref: bool = True) -> Persist:
    r1, r2, rl = (pooled_acf(x, k) for k in (1, 2, lag_l))
    runs = [longest_run(s) for s in x.values() if len(s) >= 8]
    wts = [len(r) * float(np.var(r)) for r in runs]
    low = float(np.average([lowfreq_share(r, two_years) for r in runs], weights=wts))
    nmax = max(len(r) for r in runs)
    if two_years <= 2:  # annual: every frequency is at a period of 2 steps or more
        low, ref = math.nan, False
    return Persist(
        r1,
        r2,
        rl,
        lag_l,
        implied_root(rl, lag_l),
        r2 / r1 if r1 >= 0.2 else math.nan,
        low,
        ar1_lowfreq_ref(nmax, two_years) if ref else math.nan,
        sum(len(s) for s in x.values()),
    )


def jitter_class(p: Persist) -> str:
    """Card's classification for a dose with rho1 < 0.8."""
    if p.rho1 >= LINE:
        return "above the line"
    robust = (not math.isnan(p.phi_l) and p.phi_l >= LINE) or (
        not math.isnan(p.ratio) and p.ratio >= 0.9
    )
    return "persistent beneath jitter" if robust else "genuinely low persistence"


def robust_root(x: np.ndarray, lag_l: int) -> tuple[float, float, float]:
    """(rho1, phi_L, rho2/rho1) of one series (columns: one series each if 2-D)."""
    xc = x - x.mean(axis=0)
    den = (xc * xc).sum(axis=0)

    def r(k: int) -> np.ndarray:
        out: np.ndarray = (xc[k:] * xc[:-k]).sum(axis=0) / den
        return out

    r1, r2, rl = r(1), r(2), r(lag_l)
    phi = np.where(rl > 0, np.abs(rl) ** (1.0 / lag_l), np.nan)
    ratio = np.where(r1 >= 0.2, r2 / np.where(r1 == 0, np.nan, r1), np.nan)
    return r1, phi, ratio  # type: ignore[return-value]


# ------------------------------------------------------------------ FWL slope t (part 2b)


def fwl_t(y: np.ndarray, z: np.ndarray, x: np.ndarray, lags: int) -> tuple[np.ndarray, np.ndarray]:
    """Slope and Newey-West t of every column of x in y on [x_j | z] (z includes the constant),
    by Frisch-Waugh: y and x residualised on z, then `gatenull2.nw_slope_t`. Equals
    `gatepower.dk_fit` with one row per period."""
    q, _ = np.linalg.qr(z)
    yr = y - q @ (q.T @ y)
    xr = x - q @ (q.T @ x)
    return g2.nw_slope_t(yr, xr, lags)


# ------------------------------------------------------------------ copied from dfagrid1 (#288)


def box_ms(x: np.ndarray, s: int) -> np.ndarray:
    """Mean squared residual of a linear fit to the profile over every box of s points."""
    y = np.cumsum(np.asarray(x, dtype=float))
    w = np.lib.stride_tricks.sliding_window_view(y, s)
    t = np.arange(s, dtype=float)
    xm = np.column_stack([np.ones(s), t])
    h = xm @ np.linalg.solve(xm.T @ xm, xm.T)
    r = w - w @ h.T
    out: np.ndarray = np.mean(r * r, axis=1)
    return out


def window_alpha(ms: Mapping[int, np.ndarray], w0: int, mode: str, window: int = WINDOW) -> float:
    """DFA-1 exponent of the window at w0: "cur" boxes at w0, w0+s, ...; "grid" F^2 averaged over
    all s box offsets."""
    lf, ls = [], []
    for s in SCALES:
        m = ms[s]
        if mode == "cur":
            f2 = float(m[w0 : w0 + window - s + 1 : s].mean())
        else:
            f2 = float(np.mean([m[w0 + o : w0 + window - s + 1 : s].mean() for o in range(s)]))
        if f2 > 0:
            lf.append(0.5 * math.log(f2))
            ls.append(math.log(s))
    return float(np.polyfit(ls, lf, 1)[0]) if len(lf) >= 2 else math.nan


def rolling_modes(
    ps: Mapping[int, float], modes: Sequence[str] = ("cur", "grid"), window: int = WINDOW
) -> dict[str, dict[int, float]]:
    out: dict[str, dict[int, float]] = {md: {} for md in modes}
    runs: list[list[int]] = []
    for k in sorted(ps):
        if runs and k == runs[-1][-1] + 1:
            runs[-1].append(k)
        else:
            runs.append([k])
    for run in runs:
        if len(run) < window:
            continue
        x = np.array([ps[k] for k in run])
        ms = {s: box_ms(x, s) for s in SCALES}
        for w0 in range(len(run) - window + 1):
            for md in modes:
                out[md][run[w0 + window - 1]] = window_alpha(ms, w0, md, window)
    return out


def rotation_map(s0: int, s1: int, o: int) -> Callable[[int], int]:
    n = s1 - s0 + 1

    def src(t: int) -> int:
        return s0 + (t - s0 + o) % n

    return src


def offsets(n: int, gap: int = 24, step: int = 2, clean: bool = False) -> list[int]:
    """Rotation offsets gap, gap + step, ...; up to n - gap, or with `clean` only o <= n - 127
    (no shifted placebo within `gap` months of the real alignment)."""
    return list(range(gap, (n - CLEAN_MARGIN if clean else n - gap) + 1, step))


def beta_for(r2: float, var_y: float, var_d: float) -> float:
    if r2 <= 0:
        return 0.0
    return math.sqrt(r2 / (1 - r2) * var_y / var_d)


def rank_high(t: float, others: np.ndarray) -> int:
    o = others[~np.isnan(others)]
    return 1 + int(np.sum(o > t))


def gate_pass(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    return b > 0 and t >= 2 and r_shift <= 2 and (r_surr is None or r_surr <= 2)


# ------------------------------------------------------------------ data (needs the cache)


def us_load() -> tuple[dict[str, dict[int, float]], dict[str, object]]:  # pragma: no cover
    """W60's US exponent (current and grid) and its outcome inputs (as dfagrid1.us_part)."""
    import zipfile

    import long_x as lx
    import wide35 as w

    from grimstrade.cache import cache_root

    root = cache_root()
    cpi = {
        w.k_of(d): v
        for d, v in lx.parse_alfred((root / w.CPI).read_text())
        if w.k_of(d) <= w.CPI_LAST
    }
    a = rolling_modes(w.seasonal_adjust(w.inflation(cpi)))
    y_s = lx.parse_alfred((root / w.DGS10).read_text())
    me = lx.month_end(y_s)
    bond = {w.k_of(d): r * 100.0 for d, r in lx.bond_returns(me, 10.0, monthly=True)}
    with zipfile.ZipFile(root / w.FACTORS) as z:
        rf = w.parse_rf(z.read(z.namelist()[0]).decode("latin-1"))
    ex = {m: bond[m] - rf[m] for m in bond if m in rf and m <= w.LAST}
    dy: dict[int, list[float]] = {}
    for (_, x0), (d1, x1) in zip(y_s, y_s[1:], strict=False):
        dy.setdefault(w.k_of(d1), []).append(x1 - x0)
    return a, {"ex": ex, "dy": dy}


# ------------------------------------------------------------------ part 1: audit


def fmt(v: float, d: int = 3) -> str:
    return "n/a" if v is None or (isinstance(v, float) and math.isnan(v)) else f"{v:.{d}f}"


def audit() -> str:  # pragma: no cover - needs the cache
    import inflmemxc1 as xc
    import wide25
    import wide35 as w
    import wide36
    from wide30 import detrend

    out: list[tuple[str, str, Persist, str]] = []

    # W58: weekly fails dose, week index over its own dates (breaks leave gaps)
    import macro
    import wide33b

    root = macro.cache_root()
    keys = [*wide33b.OLD.values(), *wide33b.NEW.values()]
    raw = wide33b.read_pd((root / wide33b.PD_CSV).read_text(), keys)
    x58 = wide33b.dose(wide33b.fails(raw[wide33b.OLD["deliver"]], raw[wide33b.NEW["deliver"]]))
    base = min(x58)
    s58 = {round((d - base).days / 7): v for d, v in x58.items()}
    out.append(
        (
            "W58 `settlement-fails`",
            "weekly, whole dose 1998-2026",
            persistence({"x": s58}, 52, 104),
            "0.68",
        )
    )

    # W62: annual Kuramoto order parameter, dose span 1901-2020
    jst = wide36.load()
    d62, _, _ = wide36.build_dose(jst["rgdpmad"])
    s62 = {y: v for y, v in d62.items() if wide36.DOSE_SPAN[0] <= y <= wide36.DOSE_SPAN[1]}
    out.append(("W62 `cycle-sync`", "annual, 1901-2020", persistence({"x": s62}, 2, 2), "0.42"))

    # W63: current and grid-averaged DFA panel dose, pooled within country on the gate months
    cpi, _, _, _ = xc.load()
    own: dict[str, dict[str, dict[int, float]]] = {"cur": {}, "grid": {}}
    for c in xc.GATE:
        p = w.inflation(cpi[c])
        rm = rolling_modes(w.seasonal_adjust(p))
        for md in ("cur", "grid"):
            a = {
                m: v
                for m, v in rm[md].items()
                if xc.stale_share(p, m) <= xc.STALE and not math.isnan(v)
            }
            own[md][c] = detrend(a)
    for md, lab in (
        ("cur", "W63 `inflation-memory` xc (current dose, as gated)"),
        ("grid", "W63, grid-averaged dose (dfa-grid-1; not gated)"),
    ):
        pan = xc.demean(own[md], xc.GATE)
        pan = {
            c: {m: v for m, v in s.items() if xc.ROWS[0] <= m <= xc.ROWS[1]} for c, s in pan.items()
        }
        out.append(
            (
                lab,
                "monthly panel, 7 countries, gate months",
                persistence(pan, 12, 24),
                "0.69" if md == "cur" else "-",
            )
        )

    # W41: binary monthly event dose, pooled over the gate rows
    cabs = wide25.load_cabs()
    dose41 = wide25.dose_months(wide25.events(cabs), wide25.first_start(cabs), list(wide25.DOSED))
    rows41 = wide25.base_rows(wide25.excess(wide25.load_rets(0)), dose41, wide25.Spec())
    rs = {(r[0], r[1]) for r in rows41}
    p41 = {i: {m: dose41[i][m] for (j, m) in rs if j == i} for i in {r[0] for r in rows41}}
    out.append(
        (
            "W41 `cabinet-collapse`",
            "monthly binary events, 18 countries, gate rows",
            persistence(p41, 12, 24),
            "-0.007",
        )
    )

    # reference: W60's US current dose (gated both at 0.883 over its whole span)
    a_us, _ = us_load()
    d60 = detrend(a_us["cur"])
    out.append(
        (
            "W60 (reference, gated both)",
            "monthly US, whole dose span",
            persistence({"x": d60}, 12, 24),
            "0.88",
        )
    )

    lines = [
        "| Gate | dose | stored acf1 | rho1 | rho2 | rho2/rho1 | L | rho_L "
        "| phi_L = rho_L^(1/L) | low-freq share (>= 2 y) | AR(1) 0.8 ref | class |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for lab, desc, p, st in out:
        lines.append(
            f"| {lab} | {desc} | {st} | {fmt(p.rho1)} | {fmt(p.rho2)} | {fmt(p.ratio)} | {p.lag_l} "
            f"| {fmt(p.rho_l)} | {fmt(p.phi_l)} | {fmt(p.low, 2)} | {fmt(p.low_ref, 2)} "
            f"| {jitter_class(p)} |"
        )
    return "\n".join(lines)


def ts_for(
    y: np.ndarray, base: np.ndarray, cols: Sequence[np.ndarray], period: np.ndarray, lags: int
) -> np.ndarray:
    """(b, t) per dose column: y on [dose column | base], DK t (as dfagrid1.ts_for)."""
    out = np.empty((len(cols), 2))
    for j, d in enumerate(cols):
        out[j] = gp.dk_fit(np.column_stack([d, base]), y, period, lags, 0)
    return out


def w63() -> str:  # pragma: no cover - needs the cache
    """dfa-grid-1's W63 rotation design, with the IAAFT family added for the current dose."""
    import hhcredit1
    import inflmemxc1 as xc
    import wide35 as w
    from wide27 import mi, ym
    from wide30 import detrend

    cpi, ex, _, _ = xc.load()
    own: dict[str, dict[str, dict[int, float]]] = {"cur": {}, "grid": {}}
    for c in xc.GATE:
        p = w.inflation(cpi[c])
        rm = rolling_modes(w.seasonal_adjust(p))
        for md in ("cur", "grid"):
            a = {
                m: v
                for m, v in rm[md].items()
                if xc.stale_share(p, m) <= xc.STALE and not math.isnan(v)
            }
            own[md][c] = detrend(a)
    pd = {md: xc.demean(own[md], xc.GATE) for md in ("cur", "grid")}
    pacf = {md: xc.pooled_acf(pd[md], *xc.ROWS) for md in pd}
    rel = xc.relative(ex, xc.GATE)
    real_keys = sorted(
        (r[0], r[1])
        for r in xc.rows_for(rel, pd["cur"], *xc.ROWS)
        if r[1] in pd["grid"].get(r[0], {})
    )
    all_t = [t for t in range(mi(1980, 1), xc.RET_LAST + 1) if all(t in rel[c] for c in xc.GATE)]
    p0, p1 = all_t[0], all_t[-1]
    assert p1 - p0 + 1 == len(all_t), "panel span not contiguous"
    ci = {c: j for j, c in enumerate(xc.GATE)}
    pcty = np.array([ci[c] for c, _ in real_keys])
    pm = np.array([m for _, m in real_keys], dtype=float)
    dummies = np.zeros((len(real_keys), len(xc.GATE)))
    dummies[np.arange(len(real_keys)), pcty] = 1.0
    sur = {md: hhcredit1.surrogates(pd[md], xc.N_SURR, xc.SEED) for md in ("cur", "grid")}
    ns = len(xc.SHIFTS)

    def cols(md: str) -> list[np.ndarray]:
        d = pd[md]
        cs = [np.array([d[c].get(m, math.nan) for c, m in real_keys])]
        cs += [np.array([d[c].get(m - k, math.nan) for c, m in real_keys]) for k in xc.SHIFTS]
        cs += [np.array([s[c].get(m, math.nan) for c, m in real_keys]) for s in sur[md]]
        return cs

    pcols = {md: cols(md) for md in ("cur", "grid")}
    lo, hi = min(m for _, m in real_keys) - 40, max(m for _, m in real_keys) + 20

    def draw(o: int) -> tuple[np.ndarray, np.ndarray]:
        src = rotation_map(p0, p1, o)
        rr = {c: {t: rel[c][src(t)] for t in range(lo, hi + 1)} for c in xc.GATE}
        y = np.empty(len(real_keys))
        base = np.empty((len(real_keys), 2 + len(xc.GATE)))
        for n, (c, m) in enumerate(real_keys):
            a0, a1 = xc.window(m)
            y[n] = xc.wsum(rr[c], a0, a1)
            base[n, 0] = xc.wsum(rr[c], m - 10, m + 1)
            base[n, 1] = xc.wsum(rr[c], m - 34, m + 1)
        base[:, 2:] = dummies
        return y, base

    def var_within(y: np.ndarray) -> float:
        r = y.copy()
        for j in range(len(xc.GATE)):
            k = pcty == j
            r[k] -= r[k].mean()
        return float(np.var(r))

    cells = [("grid", 0.0), ("grid", 0.01), ("grid", 0.02), ("cur", 0.01)]
    res: dict[tuple[str, float, str], list[tuple[float, float, int, int]]] = {}
    offs = offsets(p1 - p0 + 1, clean=CLEAN)
    t0 = time.time()
    for i, o in enumerate(offs):
        y0, base = draw(o)
        vy = var_within(y0)
        for tr, r2 in cells:
            dt = pcols[tr][0]
            y = y0 + beta_for(r2, vy, float(np.nanvar(dt))) * np.nan_to_num(dt)
            for md in ("cur", "grid"):
                bt = ts_for(y, base, pcols[md], pm, xc.LAGS)
                b, t = bt[0]
                res.setdefault((tr, r2, md), []).append(
                    (b, t, rank_high(t, bt[1 : 1 + ns, 1]), rank_high(t, bt[1 + ns :, 1]))
                )
        if i % 20 == 0:
            print(f"[W63 draw {i + 1}/{len(offs)} {time.time() - t0:.0f} s]", flush=True)

    lines = [
        f"W63 design: {len(real_keys)} rows, rotation span {ym(p0)} .. {ym(p1)}, {len(offs)} draws "
        f"(offsets {offs[0]} .. {offs[-1]}, step 2{'; CLEAN: o <= n - 127' if CLEAN else ''}). "
        "Pooled acf1 of the dose: current "
        f"{pacf['cur']:.3f}, grid {pacf['grid']:.3f}. Both doses get 40 IAAFT surrogates per "
        f"country (`hhcredit1.surrogates`, seed {xc.SEED}). Gate: b > 0, t >= 2, rank <= 2 of 41.",
        "",
        "| truth | R^2 | dose | shifted only | both | surrogate rank <= 2 & t >= 2 & b > 0 "
        "| rank-only shifted | rank-only surrogate | t >= 2 |" + ("" if CLEAN else " median t |"),
        "|---|---:|---|---:|---:|---:|---:|---:|---:|" + ("" if CLEAN else "---:|"),
    ]
    for tr, r2 in cells:
        for md in ("cur", "grid"):
            a = np.array(res[(tr, r2, md)])
            b, t, rs, ru = a[:, 0], a[:, 1], a[:, 2], a[:, 3]
            sh = (b > 0) & (t >= 2) & (rs <= 2)
            both = sh & (ru <= 2)
            so = (b > 0) & (t >= 2) & (ru <= 2)
            lines.append(
                f"| {'none' if r2 == 0 else tr} | {r2:.1%} | {md} | {sh.mean():.1%} "
                f"| {both.mean():.1%} | {so.mean():.1%} | {(rs <= 2).mean():.1%} "
                f"| {(ru <= 2).mean():.1%} | {(t >= 2).mean():.1%} |"
                + ("" if CLEAN else f" {np.median(t):+.2f} |")
            )
    lines.append("")
    for tr in ("grid", "cur"):
        c = res[(tr, 0.01, "cur")]
        both = [x[0] > 0 and x[1] >= 2 and x[2] <= 2 and x[3] <= 2 for x in c]
        sh = [x[0] > 0 and x[1] >= 2 and x[2] <= 2 for x in c]
        lines.append(
            f"- Truth {tr}, R^2 1%, current dose: shifted only passes {sum(sh)}, both {sum(both)} "
            f"of {len(c)} draws (power cost of both {(sum(sh) - sum(both)) / len(c):+.1%})."
        )
    return "\n".join(lines)


@dataclass
class SynthCell:
    name: str
    phi: float  # slow AR(1) root
    target: float  # target lag-1 acf of the dose (jitter set so phi s / (s + n) = target)


SYNTH_CELLS = (
    SynthCell("A50", 0.5, 0.5),
    SynthCell("A70", 0.7, 0.7),
    SynthCell("A90", 0.9, 0.9),
    SynthCell("J99-70", 0.99, 0.70),
    SynthCell("J99-50", 0.99, 0.50),
    SynthCell("J95-70", 0.95, 0.70),
)
PRE = 103  # dose history before the first row (largest shift)
SHIFTS = tuple(range(25, 104, 2))
N_NULL, N_POW, N_SUR = 2000, 1000, 40


def jitter_var(phi: float, target: float) -> float:
    """White-noise variance n with phi s / (s + n) = target, s = 1 / (1 - phi^2)."""
    s = 1.0 / (1.0 - phi * phi)
    return max(0.0, s * (phi / target - 1.0))


def synth_dose(rng: np.random.Generator, n: int, cell: SynthCell) -> tuple[np.ndarray, np.ndarray]:
    """(dose, slow part) of length n: AR(1) slow part (unit innovations) plus white jitter."""
    slow = g2.ar1(rng, n, cell.phi, 2000)
    nv = jitter_var(cell.phi, cell.target)
    return slow + math.sqrt(nv) * rng.standard_normal(n), slow


def surrogate_family(x: np.ndarray) -> str:
    """The cards' switch: IAAFT if the end mismatch exceeds 1 SD, else phase-randomised."""
    return "iaaft" if abs(x[-1] - x[0]) / x.std(ddof=1) > 1 else "phase"


def synth_draws(
    cell: SynthCell, y0: np.ndarray, z: np.ndarray, r2: float, sims: int, seed: int
) -> np.ndarray:
    """Per draw: b, t, shifted rank, surrogate rank, rho1, phi_12, rho2/rho1, iaaft (0/1)."""
    n = len(y0)
    rng = np.random.default_rng(seed)
    out = np.empty((sims, 8))
    rows = np.arange(PRE, PRE + n)
    vy = float(np.var(y0))
    for i in range(sims):
        x, slow = synth_dose(rng, PRE + n, cell)
        y = y0 + beta_for(r2, vy, float(np.var(slow[rows]))) * slow[rows] if r2 > 0 else y0
        fam = surrogate_family(x)
        sur = (
            g2.iaaft_surrogates(rng, x, N_SUR)
            if fam == "iaaft"
            else g2.phase_surrogates(rng, x, N_SUR)
        )
        cols = np.column_stack(
            [x[rows]] + [x[rows - k] for k in SHIFTS] + [sur[rows, j] for j in range(N_SUR)]
        )
        b, t = fwl_t(y, z, cols, 12)
        r1, phl, rat = robust_root(x, 12)
        ns = len(SHIFTS)
        out[i] = (
            b[0],
            t[0],
            1 + int((t[1 : 1 + ns] > t[0]).sum()),
            1 + int((t[1 + ns :] > t[0]).sum()),
            float(r1),
            float(phl),
            float(rat),
            1.0 if fam == "iaaft" else 0.0,
        )
    return out


def synth_design() -> tuple[np.ndarray, np.ndarray]:  # pragma: no cover - needs the cache
    """W60's real rows: y (10-year bond excess m+2..m+13) and z = [1, c12, c1, rv]."""
    import wide35 as w
    from wide28 import Spec

    _, us = us_load()
    rows = w.build(us["ex"], us["dy"], Spec(h=12, lags=12, first=w.ROWS[0], last=w.ROWS[1]))  # type: ignore[arg-type]
    keys = sorted(rows)
    assert keys[-1] - keys[0] + 1 == len(keys), "W60 rows not contiguous"
    y = np.array([rows[m][0] for m in keys])
    z = np.array([[1.0] + [rows[m][1][k] for k in w.CTRL] for m in keys])
    return y, z


def _synth_job(args: tuple[int, float, int]) -> tuple[int, float, np.ndarray]:  # pragma: no cover
    ci, r2, sims = args
    y, z = synth_design()
    seed = 7100 + 10 * ci + (1 if r2 > 0 else 0)
    return ci, r2, synth_draws(SYNTH_CELLS[ci], y, z, r2, sims, seed)


def synth() -> str:  # pragma: no cover - needs the cache
    from multiprocessing import Pool

    y, z = synth_design()
    jobs = [(ci, 0.0, N_NULL) for ci in range(len(SYNTH_CELLS))]
    jobs += [(ci, 0.01, N_POW) for ci in range(len(SYNTH_CELLS))]
    with Pool(4) as pool:
        got = pool.map(_synth_job, jobs)
    res = {(ci, r2): a for ci, r2, a in got}
    lines = [
        f"W60's real rows: {len(y)} months, y = 10-year bond excess over months m+2..m+13, "
        "controls c12, c1, rv, NW 12 (Frisch-Waugh). Fresh synthetic dose per draw on "
        f"{PRE} + {len(y)} months; 40 shifts k = 25..103 (odd); 40 surrogates (phase, IAAFT when "
        f"the end mismatch > 1 SD). Nulls {N_NULL} per cell, planted R^2 1% through the slow part "
        f"{N_POW} per cell. Gate: b > 0, t >= 2, rank <= 2 of 41.",
        "",
        "| cell | slow phi | jitter var / slow var | mean rho1 | share rho1 >= 0.8 | mean phi_12 "
        "| share phi_12 >= 0.8 | share rho2/rho1 >= 0.9 | share max(rho1, phi_12) >= 0.8 "
        "| IAAFT share |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ci, c in enumerate(SYNTH_CELLS):
        a = res[(ci, 0.0)]
        r1, phl, rat = a[:, 4], a[:, 5], a[:, 6]
        jr = jitter_var(c.phi, c.target) * (1 - c.phi**2)
        lines.append(
            f"| {c.name} | {c.phi} | {jr:.2f} | {r1.mean():.3f} | {(r1 >= 0.8).mean():.1%} "
            f"| {np.nanmean(phl):.3f} | {np.nan_to_num(phl >= 0.8).mean():.1%} "
            f"| {np.nan_to_num(rat >= 0.9).mean():.1%} "
            f"| {((r1 >= 0.8) | np.nan_to_num(phl >= 0.8).astype(bool)).mean():.1%} "
            f"| {a[:, 7].mean():.1%} |"
        )
    lines += [
        "",
        "| cell | R^2 | shifted only | both | current rule (both if rho1 >= 0.8) "
        "| proposed (both if max(rho1, phi_12) >= 0.8) | rank-only shifted | rank-only surrogate "
        "| t >= 2 | SD of t |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r2 in (0.0, 0.01):
        for ci, c in enumerate(SYNTH_CELLS):
            a = res[(ci, r2)]
            b, t, rs, ru, r1, phl = a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5]
            sh = (b > 0) & (t >= 2) & (rs <= 2)
            both = sh & (ru <= 2)
            cur = np.where(r1 >= 0.8, both, sh)
            prop = np.where((r1 >= 0.8) | np.nan_to_num(phl >= 0.8).astype(bool), both, sh)
            lines.append(
                f"| {c.name} | {r2:.0%} | {sh.mean():.1%} | {both.mean():.1%} | {cur.mean():.1%} "
                f"| {prop.mean():.1%} | {(rs <= 2).mean():.1%} | {(ru <= 2).mean():.1%} "
                f"| {(t >= 2).mean():.1%} | {t.std():.2f} |"
            )
    return "\n".join(lines)


def main(arg: str) -> None:  # pragma: no cover - needs the cache
    t0 = time.time()
    if arg == "audit":
        body = audit()
        name, title = "acf-rule-1-audit.md", "Part 1: persistence of the audited doses"
    elif arg == "w63":
        body = w63()
        name = "acf-rule-1-w63-clean.md" if CLEAN else "acf-rule-1-w63.md"
        title = "Part 2a: W63's design, shifted only vs both" + (" (clean)" if CLEAN else "")
    elif arg == "synth":
        body = synth()
        name, title = "acf-rule-1-synth.md", "Part 2b: synthetic doses on W60's outcome"
    else:
        raise SystemExit("usage: acfrule1.py audit|w63|synth")
    text = (
        f"# acf-rule-1 {title} (run output)\n\nCard `research/cards/acf-rule-1.md`; produced by "
        f"`{'CLEAN=1 ' if CLEAN and arg == 'w63' else ''}research/lib/acfrule1.py {arg}` in "
        f"{time.time() - t0:.0f} s.\n\n{body}\n"
    )
    (RESULTS / name).write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else "")
