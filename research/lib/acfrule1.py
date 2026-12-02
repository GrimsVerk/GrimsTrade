"""Lane acf-rule-1 (methods, descriptive only; card research/cards/acf-rule-1.md, pushed before
any number): is lag-1 acf the right trigger for the second (surrogate) placebo family?

Part 1: persistence measures of the gates whose surrogate family did not gate (acf1 < 0.8).
Part 2a: W63's real design on rotated outcomes, current DFA dose, shifted only vs both.
Part 2b: synthetic jittery and AR(1) doses on W60's real bond outcome, shifted only vs both.

    uv run python -I research/lib/acfrule1.py audit     # part 1 -> results/acf-rule-1-audit.md
    uv run python -I research/lib/acfrule1.py w63       # part 2a -> results/acf-rule-1-w63.md
    uv run python -I research/lib/acfrule1.py synth     # part 2b -> results/acf-rule-1-synth.md

The DFA estimator and the rotation helpers (`box_ms`, `window_alpha`, `rolling_modes`,
`rotation_map`, `offsets`, `beta_for`, `rank_high`) are copied from lane dfa-grid-1's
`research/lib/dfagrid1.py` (PR #288, not merged when this lane ran), unchanged.
"""

from __future__ import annotations

import math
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


def offsets(n: int, gap: int = 24, step: int = 2) -> list[int]:
    return list(range(gap, n - gap + 1, step))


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
    out.append(("W58 `settlement-fails`", "weekly, whole dose 1998-2026", persistence({"x": s58}, 52, 104), "0.68"))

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
            a = {m: v for m, v in rm[md].items() if xc.stale_share(p, m) <= xc.STALE and not math.isnan(v)}
            own[md][c] = detrend(a)
    for md, lab in (("cur", "W63 `inflation-memory` xc (current dose, as gated)"), ("grid", "W63, grid-averaged dose (dfa-grid-1; not gated)")):
        pan = xc.demean(own[md], xc.GATE)
        pan = {c: {m: v for m, v in s.items() if xc.ROWS[0] <= m <= xc.ROWS[1]} for c, s in pan.items()}
        out.append((lab, "monthly panel, 7 countries, gate months", persistence(pan, 12, 24), "0.69" if md == "cur" else "-"))

    # W41: binary monthly event dose, pooled over the gate rows
    cabs = wide25.load_cabs()
    dose41 = wide25.dose_months(wide25.events(cabs), wide25.first_start(cabs), list(wide25.DOSED))
    rows41 = wide25.base_rows(wide25.excess(wide25.load_rets(0)), dose41, wide25.Spec())
    rs = {(r[0], r[1]) for r in rows41}
    p41 = {i: {m: dose41[i][m] for (j, m) in rs if j == i} for i in {r[0] for r in rows41}}
    out.append(("W41 `cabinet-collapse`", "monthly binary events, 18 countries, gate rows", persistence(p41, 12, 24), "-0.007"))

    # reference: W60's US current dose (gated both at 0.883 over its whole span)
    a_us, _ = us_load()
    d60 = detrend(a_us["cur"])
    out.append(("W60 (reference, gated both)", "monthly US, whole dose span", persistence({"x": d60}, 12, 24), "0.88"))

    lines = [
        "| Gate | dose | stored acf1 | rho1 | rho2 | rho2/rho1 | L | rho_L | phi_L = rho_L^(1/L) | low-freq share (>= 2 y) | AR(1) 0.8 ref | class |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for lab, desc, p, st in out:
        lines.append(
            f"| {lab} | {desc} | {st} | {fmt(p.rho1)} | {fmt(p.rho2)} | {fmt(p.ratio)} | {p.lag_l} "
            f"| {fmt(p.rho_l)} | {fmt(p.phi_l)} | {fmt(p.low, 2)} | {fmt(p.low_ref, 2)} | {jitter_class(p)} |"
        )
    return "\n".join(lines)


def w63() -> str:  # pragma: no cover - placeholder until part 2a is written
    raise NotImplementedError


def synth() -> str:  # pragma: no cover - placeholder until part 2b is written
    raise NotImplementedError


def main(arg: str) -> None:  # pragma: no cover - needs the cache
    t0 = time.time()
    if arg == "audit":
        body = audit()
        name, title = "acf-rule-1-audit.md", "Part 1: persistence of the audited doses"
    elif arg == "w63":
        body = w63()
        name, title = "acf-rule-1-w63.md", "Part 2a: W63's design, shifted only vs both"
    elif arg == "synth":
        body = synth()
        name, title = "acf-rule-1-synth.md", "Part 2b: synthetic doses on W60's outcome"
    else:
        raise SystemExit("usage: acfrule1.py audit|w63|synth")
    text = (
        f"# acf-rule-1 {title} (run output)\n\nCard `research/cards/acf-rule-1.md`; produced by "
        f"`research/lib/acfrule1.py {arg}` in {time.time() - t0:.0f} s.\n\n{body}\n"
    )
    (RESULTS / name).write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else "")
