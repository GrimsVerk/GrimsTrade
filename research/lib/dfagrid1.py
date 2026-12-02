"""Lane dfa-grid-1 (methods, descriptive only; card research/cards/dfa-grid-1.md, pushed before
any number): does the DFA box-grid jitter of W60's and W63's dose cost their gates power?

(a) the rolling DFA-1 exponent three ways (current grid from the window's first month; averaged
over all box offsets; anchored to the calendar) and its month-to-month noise on US and 7-country
CPI; (b) a planted-link power simulation on rotated real outcomes for W60's and W63's gate rules.
The true-dose column of every draw is at least 24 months from the real alignment, but in the first
run the shifted placebo columns were not: after the circular wrap, the placebo D(m - k) meets the
real outcome at (or within a month of) the real alignment when o is near n - k (post-review
finding, #288). Those placebo t were computed inside the ranks but never printed or read. The
post-review clean run (CLEAN=1) keeps only o <= n - CLEAN_MARGIN, so every column, placebos
included, stays at least 24 months from the real alignment, and prints pass shares only.

    uv run python -I research/lib/dfagrid1.py           # first run -> results/dfa-grid-1.md
    CLEAN=1 uv run python -I research/lib/dfagrid1.py   # clean run -> results/dfa-grid-1-clean.md
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import gatepower as gp  # noqa: E402
from wide27 import mi, ym  # noqa: E402
from wide35 import SCALES, WINDOW  # noqa: E402

RESULTS = HERE.parent / "results"
MODES = ("cur", "grid", "cal")
R2S = (0.0, 0.005, 0.01, 2 * 0.01)
GAP = 24  # no rotation within two years of the real alignment
STEP = 2  # rotation offsets 24, 26, ...
CLEAN = bool(os.environ.get("CLEAN"))
CLEAN_MARGIN = 127  # largest shift 103 + GAP 24: o <= n - 127 keeps every placebo clean


# ------------------------------------------------------------------ estimators


def box_ms(x: np.ndarray, s: int) -> np.ndarray:
    """Mean squared residual of a linear fit to the profile Y = cumsum(x) over every box of s
    points; entry i is the box starting at position i. The residual does not depend on the
    window the profile is cut from (a constant and a linear term are removed by the fit)."""
    y = np.cumsum(np.asarray(x, dtype=float))
    w = np.lib.stride_tricks.sliding_window_view(y, s)
    t = np.arange(s, dtype=float)
    xm = np.column_stack([np.ones(s), t])
    h = xm @ np.linalg.solve(xm.T @ xm, xm.T)
    r = w - w @ h.T
    out: np.ndarray = np.mean(r * r, axis=1)
    return out


def slope(lf: Sequence[float], ls: Sequence[float]) -> float:
    if len(lf) < 2:
        return math.nan
    return float(np.polyfit(ls, lf, 1)[0])


def window_alpha(
    ms: Mapping[int, np.ndarray],
    w0: int,
    mode: str,
    abs0: int = 0,
    window: int = WINDOW,
    scales: Sequence[int] = SCALES,
) -> float:
    """DFA-1 exponent of the window starting at run position w0 from the per-box residuals.
    mode "cur": boxes at w0, w0+s, ... (wide35.dfa_alpha); "grid": F^2 averaged over the s
    offsets o = 0..s-1 (boxes at w0+o, w0+o+s, ... fully inside); "cal": boxes whose absolute
    month index (abs0 + position) is 0 mod s, fully inside."""
    lf, ls = [], []
    for s in scales:
        m = ms[s]
        if mode == "cur":
            f2 = float(m[w0 : w0 + window - s + 1 : s].mean())
        elif mode == "grid":
            f2 = float(np.mean([m[w0 + o : w0 + window - s + 1 : s].mean() for o in range(s)]))
        else:
            o = (-(abs0 + w0)) % s
            sel = m[w0 + o : w0 + window - s + 1 : s]
            if len(sel) == 0:
                continue
            f2 = float(sel.mean())
        if f2 > 0:
            lf.append(0.5 * math.log(f2))
            ls.append(math.log(s))
    return slope(lf, ls)


def rolling_modes(
    ps: Mapping[int, float], modes: Sequence[str] = MODES, window: int = WINDOW
) -> dict[str, dict[int, float]]:
    """mode -> {m: exponent over m-window+1 .. m} wherever all window months are present."""
    out: dict[str, dict[int, float]] = {md: {} for md in modes}
    ks = sorted(ps)
    runs: list[list[int]] = []
    for k in ks:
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
            m = run[w0 + window - 1]
            for md in modes:
                out[md][m] = window_alpha(ms, w0, md, run[0], window)
    return out


# ------------------------------------------------------------------ noise statistics


def noise_stats(a: Mapping[int, float], months: Sequence[int]) -> dict[str, float]:
    """SD, lag-1 acf and SD of the month-to-month change of a over `months` (consecutive pairs
    inside `months` only)."""
    ms = [m for m in months if m in a]
    v = np.array([a[m] for m in ms])
    pairs = [(a[m], a[m - 1]) for m in ms if m - 1 in a and m - 1 >= ms[0]]
    p = np.array(pairs)
    return {
        "n": float(len(v)),
        "sd": float(v.std(ddof=1)),
        "acf1": float(np.corrcoef(p[:, 0], p[:, 1])[0, 1]),
        "sd_d": float(np.std(p[:, 0] - p[:, 1], ddof=1)),
    }


def jitter_share(
    cur: Mapping[int, float], grid: Mapping[int, float], months: Sequence[int]
) -> float:
    ms = [m for m in months if m in cur and m in grid]
    c = np.array([cur[m] for m in ms])
    g = np.array([grid[m] for m in ms])
    return float(np.var(c - g) / np.var(c))


# ------------------------------------------------------------------ simulation helpers


def rotation_map(s0: int, s1: int, o: int) -> Callable[[int], int]:
    """Month t -> the source month of the circular rotation by o inside s0 .. s1."""
    n = s1 - s0 + 1

    def src(t: int) -> int:
        return s0 + (t - s0 + o) % n

    return src


def offsets(n: int, gap: int = GAP, step: int = STEP, clean: bool = False) -> list[int]:
    """Rotation offsets gap, gap + step, ... up to n - gap; with `clean`, only o <= n - 127, so a
    placebo shifted by k <= 103 also stays at least `gap` months from the real alignment."""
    hi = n - CLEAN_MARGIN if clean else n - gap
    return list(range(gap, hi + 1, step))


def beta_for(r2: float, var_y: float, var_d: float) -> float:
    """beta with beta^2 var_d / (beta^2 var_d + var_y) = r2."""
    if r2 <= 0:
        return 0.0
    return math.sqrt(r2 / (1 - r2) * var_y / var_d)


def gate_pass(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    return b > 0 and t >= 2 and r_shift <= 2 and (r_surr is None or r_surr <= 2)


def rank_high(t: float, others: np.ndarray) -> int:
    o = others[~np.isnan(others)]
    return 1 + int(np.sum(o > t))


def ts_for(
    y: np.ndarray, base: np.ndarray, cols: Sequence[np.ndarray], period: np.ndarray, lags: int
) -> np.ndarray:
    """(b, t) per dose column: y on [dose column | base] (dose in column 0), DK/NW t."""
    out = np.empty((len(cols), 2))
    for j, d in enumerate(cols):
        x = np.column_stack([d, base])
        out[j] = gp.dk_fit(x, y, period, lags, 0)
    return out


# ------------------------------------------------------------------ main (needs the cache)


def us_part() -> tuple[
    list[str], dict[str, dict[int, float]], dict[str, object]
]:  # pragma: no cover
    import zipfile

    import long_x as lx
    import wide35 as w
    from wide30 import detrend

    from grimstrade.cache import cache_root

    root = cache_root()
    cpi = {
        w.k_of(d): v
        for d, v in lx.parse_alfred((root / w.CPI).read_text())
        if w.k_of(d) <= w.CPI_LAST
    }
    ps = w.seasonal_adjust(w.inflation(cpi))
    a = rolling_modes(ps)
    y_s = lx.parse_alfred((root / w.DGS10).read_text())
    me = lx.month_end(y_s)
    bond = {w.k_of(d): r * 100.0 for d, r in lx.bond_returns(me, 10.0, monthly=True)}
    with zipfile.ZipFile(root / w.FACTORS) as z:
        rf = w.parse_rf(z.read(z.namelist()[0]).decode("latin-1"))
    ex = {m: bond[m] - rf[m] for m in bond if m in rf and m <= w.LAST}
    dy: dict[int, list[float]] = {}
    for (_, x0), (d1, x1) in zip(y_s, y_s[1:], strict=False):
        dy.setdefault(w.k_of(d1), []).append(x1 - x0)
    return [], a, {"ex": ex, "dy": dy, "detrend": detrend, "cpi": cpi}


def main() -> None:  # pragma: no cover - needs the cache
    import time

    import gatenull2
    import hhcredit1
    import inflmemxc1 as xc
    import wide35 as w
    from wide27 import acf1
    from wide28 import Spec
    from wide30 import detrend

    t_start = time.time()
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s, flush=True)
        lines.append(s)

    # ---------------- part (a): US (W60 series)
    _, a_us, us = us_part()
    d_us = {md: detrend(a_us[md]) for md in MODES}
    us_months = list(range(w.ROWS[0], w.ROWS[1] + 1))
    # ---------------- part (a): panel (W63 series)
    cpi, ex, _, _ = xc.load()
    a_c: dict[str, dict[str, dict[int, float]]] = {}
    for c in xc.GATE:
        p = w.inflation(cpi[c])
        rm = rolling_modes(w.seasonal_adjust(p))
        a_c[c] = {
            md: {
                m: v
                for m, v in rm[md].items()
                if xc.stale_share(p, m) <= xc.STALE and not math.isnan(v)
            }
            for md in MODES
        }
    own = {md: {c: detrend(a_c[c][md]) for c in xc.GATE} for md in MODES}
    dpan = {md: xc.demean(own[md], xc.GATE) for md in MODES}
    pan_months = list(range(xc.ROWS[0], xc.ROWS[1] + 1))

    say("## Part (a): month-to-month noise of the DFA-1 exponent (descriptive)")
    say()
    say(
        "Months: US 1991-01 .. 2024-09 (W60 gate rows), panel 1991-01 .. 2024-07 (each country's "
        "defined months). a = exponent, D = own-detrended dose (a minus its past 60-month mean). "
        "sd_d = SD of the month-to-month change. jitter = var(a_cur - a_grid) / var(a_cur)."
    )
    say()
    say(
        "| Series | months | a SD cur / grid / cal "
        "| a acf1 cur / grid / cal "
        "| D acf1 cur / grid / cal | D sd_d cur / grid / cal | sd_d(D) grid / cur "
        "| corr(a_cur, a_grid) | jitter |"
    )
    say("|---|---:|---|---|---|---|---:|---:|---:|")
    ratios: dict[str, float] = {}

    def row(
        label: str,
        a: Mapping[str, Mapping[int, float]],
        d: Mapping[str, Mapping[int, float]],
        ms: list[int],
    ) -> None:
        na = {md: noise_stats(a[md], ms) for md in MODES}
        nd = {md: noise_stats(d[md], ms) for md in MODES}
        common = [m for m in ms if m in a["cur"] and m in a["grid"]]
        cc = float(np.corrcoef([a["cur"][m] for m in common], [a["grid"][m] for m in common])[0, 1])
        ratio = nd["grid"]["sd_d"] / nd["cur"]["sd_d"]
        ratios[label] = ratio
        f = lambda dd, k: " / ".join(f"{dd[md][k]:.3f}" for md in MODES)  # noqa: E731
        say(
            f"| {label} | {int(nd['cur']['n'])} | {f(na, 'sd')} | {f(na, 'acf1')} "
            f"| {f(nd, 'acf1')} | {f(nd, 'sd_d')} | {ratio:.2f} | {cc:.3f} "
            f"| {jitter_share(a['cur'], a['grid'], ms):.2f} |"
        )

    row("US (W60, CPIAUCNS)", a_us, d_us, us_months)
    for c in xc.GATE:
        row(c, a_c[c], {md: own[md][c] for md in MODES}, pan_months)
    say()
    pacf = {md: xc.pooled_acf(dpan[md], *xc.ROWS) for md in MODES}
    say(
        "Panel dose (own-detrended, demeaned across the 7 by month), pooled within-country lag-1 "
        "acf on the gate months: " + ", ".join(f"{md} {pacf[md]:.3f}" for md in MODES) + "."
    )
    us_rule = {}
    for md in MODES:
        full = sorted(d_us[md])
        dv = np.array([d_us[md][m] for m in full])
        us_rule[md] = (
            acf1(d_us[md], full),
            abs(dv[-1] - dv[0]) / dv.std(ddof=1),
            float(dv.std(ddof=1)),
        )
    say(
        "US dose, W60's surrogate-rule inputs over the whole dose span (acf1; |end - start| / SD; "
        "SD): "
        + "; ".join(f"{md} {v[0]:.3f}, {v[1]:.2f}, {v[2]:.3f}" for md, v in us_rule.items())
        + "."
    )
    n_ok = sum(1 for c in xc.GATE if ratios[c] <= 0.8)
    premise = ratios["US (W60, CPIAUCNS)"] <= 0.8 and n_ok >= 5
    say(
        "Premise check (card): SD of the dose's month-to-month change, grid / current <= 0.80 "
        f"in the US ({ratios['US (W60, CPIAUCNS)']:.2f}) and in at least 5 of 7 countries "
        f"({n_ok} of 7): "
        f"{'holds' if premise else 'does not hold'}."
    )
    say()
    print(f"[part a done {time.time() - t_start:.0f} s]", flush=True)

    # ---------------- part (b): W60 design
    spec = Spec(h=12, lags=12, first=w.ROWS[0], last=w.ROWS[1])
    ex_us: dict[int, float] = us["ex"]  # type: ignore[assignment]
    dy_us: dict[int, list[float]] = us["dy"]  # type: ignore[assignment]
    real_rows = w.build(ex_us, dy_us, spec)
    doses_us = {md: d_us[md] for md in ("cur", "grid")}
    keys = sorted(m for m in real_rows if all(m in doses_us[md] for md in doses_us))
    s0, s1 = mi(1990, 3), w.LAST
    n_span = s1 - s0 + 1
    per = np.array(keys, dtype=float)
    sur_us: dict[str, list[dict[int, float]] | None] = {}
    rule_us: dict[str, str] = {}
    for md in ("cur", "grid"):
        ac, eg, _ = us_rule[md]
        fam = "iaaft" if eg > 1 else "phase"
        gating = ac >= 0.8
        rule_us[md] = f"{fam}, {'gating' if gating else 'shown'}"
        sur_us[md] = (
            gatenull2.surrogate_doses(doses_us[md], fam, w.N_SURR, w.SEED) if gating else None
        )

    def cols_us(md: str) -> list[np.ndarray]:
        d = doses_us[md]
        cs = [np.array([d.get(m, math.nan) for m in keys])]
        cs += [np.array([d.get(m - k, math.nan) for m in keys]) for k in w.SHIFTS]
        for s in sur_us[md] or []:
            cs.append(np.array([s.get(m, math.nan) for m in keys]))
        return cs

    ucols = {md: cols_us(md) for md in ("cur", "grid")}
    truth_us = {md: ucols[md][0] for md in ("cur", "grid")}

    def us_draw(o: int) -> tuple[np.ndarray, np.ndarray]:
        src = rotation_map(s0, s1, o)
        exr = {t: ex_us[src(t)] for t in range(s0, s1 + 1)}
        dyr = {t: dy_us[src(t)] for t in range(s0, s1 + 1)}
        rr = w.build(exr, dyr, spec)
        y = np.array([rr[m][0] for m in keys])
        base = np.array([[1.0] + [rr[m][1][k] for k in w.CTRL] for m in keys])
        return y, base

    def run_design(
        name: str,
        offs: list[int],
        draw: Callable[[int], tuple[np.ndarray, np.ndarray]],
        cols: Mapping[str, list[np.ndarray]],
        truth: Mapping[str, np.ndarray],
        gating: Mapping[str, bool],
        lags: int,
        var_y: Callable[[np.ndarray], float],
        period: np.ndarray,
    ) -> dict[tuple[str, float, str], list[tuple[bool, bool, float, float]]]:
        res: dict[tuple[str, float, str], list[tuple[bool, bool, float, float]]] = {}
        ns = len(w.SHIFTS)
        for i, o in enumerate(offs):
            y0, base = draw(o)
            vy = var_y(y0)
            for tr in ("grid", "cur"):
                dt = truth[tr]
                vd = float(np.nanvar(dt))
                for r2 in R2S:
                    if r2 == 0 and tr == "cur":
                        continue
                    y = y0 + beta_for(r2, vy, vd) * np.nan_to_num(dt)
                    for md in ("cur", "grid"):
                        bt = ts_for(y, base, cols[md], period, lags)
                        b, t = bt[0]
                        r_sh = rank_high(t, bt[1 : 1 + ns, 1])
                        r_su = rank_high(t, bt[1 + ns :, 1]) if gating[md] else None
                        res.setdefault((tr, r2, md), []).append(
                            (gate_pass(b, t, r_sh, r_su), gate_pass(b, t, r_sh, None), t, b)
                        )
            if i % 20 == 0:
                print(
                    f"[{name} draw {i + 1}/{len(offs)} o={o} {time.time() - t_start:.0f} s]",
                    flush=True,
                )
        return res

    offs_us = offsets(n_span, clean=CLEAN)
    res_us = run_design(
        "W60",
        offs_us,
        us_draw,
        ucols,
        truth_us,
        {md: sur_us[md] is not None for md in ("cur", "grid")},
        spec.lags,
        lambda y: float(np.var(y)),
        per,
    )

    # ---------------- part (b): W63 design
    rel = xc.relative(ex, xc.GATE)
    pd = {md: dpan[md] for md in ("cur", "grid")}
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
    sur_p: dict[str, list[dict[str, dict[int, float]]] | None] = {}
    for md in ("cur", "grid"):
        sur_p[md] = hhcredit1.surrogates(pd[md], xc.N_SURR, xc.SEED) if pacf[md] >= 0.8 else None

    def cols_p(md: str) -> list[np.ndarray]:
        d = pd[md]
        cs = [np.array([d[c].get(m, math.nan) for c, m in real_keys])]
        cs += [np.array([d[c].get(m - k, math.nan) for c, m in real_keys]) for k in xc.SHIFTS]
        for s in sur_p[md] or []:
            cs.append(np.array([s[c].get(m, math.nan) for c, m in real_keys]))
        return cs

    pcols = {md: cols_p(md) for md in ("cur", "grid")}
    truth_p = {md: pcols[md][0] for md in ("cur", "grid")}
    lo, hi = min(m for _, m in real_keys) - 40, max(m for _, m in real_keys) + 20

    def p_draw(o: int) -> tuple[np.ndarray, np.ndarray]:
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

    offs_p = offsets(p1 - p0 + 1, clean=CLEAN)
    res_p = run_design(
        "W63",
        offs_p,
        p_draw,
        pcols,
        truth_p,
        {md: sur_p[md] is not None for md in ("cur", "grid")},
        xc.LAGS,
        var_within,
        pm,
    )

    # ---------------- report part (b)
    say("## Part (b): planted-link power on rotated real outcomes (control, not a gate)")
    say()
    say(
        f"W60: {len(keys)} rows, rotation span {ym(s0)} .. {ym(s1)} ({n_span} months), "
        f"{len(offs_us)} draws (offsets {offs_us[0]} .. {offs_us[-1]}, step {STEP}); "
        f"surrogate rule per dose: current {rule_us['cur']}, grid {rule_us['grid']}."
    )
    say(
        f"W63: {len(real_keys)} rows, rotation span {ym(p0)} .. {ym(p1)} ({p1 - p0 + 1} months), "
        f"{len(offs_p)} draws; IAAFT surrogates gating: current {sur_p['cur'] is not None} "
        f"(pooled acf {pacf['cur']:.3f}), grid {sur_p['grid'] is not None} "
        f"(pooled acf {pacf['grid']:.3f})."
    )
    say()
    if CLEAN:
        say("| Design | truth | nominal R^2 | dose | pass (gate rule) | pass (shifted only) |")
        say("|---|---|---:|---|---:|---:|")
    else:
        say(
            "| Design | truth | R^2 | dose | pass (gate rule) | pass (shifted only) | t >= 2 "
            "| b > 0 | median t |"
        )
        say("|---|---|---:|---|---:|---:|---:|---:|---:|")
    summary: dict[tuple[str, str, float, str], float] = {}
    for name, res in (("W60", res_us), ("W63", res_p)):
        for tr in ("grid", "cur"):
            for r2 in R2S:
                for md in ("cur", "grid"):
                    key = ("grid" if r2 == 0 else tr, r2, md)
                    if r2 == 0 and tr == "cur":
                        continue
                    v = res[key]
                    a = np.array([[x[0], x[1], x[2] >= 2, x[3] > 0] for x in v], dtype=float)
                    med = float(np.median([x[2] for x in v]))
                    summary[(name, tr, r2, md)] = float(a[:, 0].mean())
                    head = (
                        f"| {name} | {'none' if r2 == 0 else tr} | {r2:.1%} | {md} "
                        f"| {a[:, 0].mean():.1%} | {a[:, 1].mean():.1%} |"
                    )
                    tail = f" {a[:, 2].mean():.1%} | {a[:, 3].mean():.1%} | {med:+.2f} |"
                    say(head if CLEAN else head + tail)
    say()
    say("Paired at R^2 = 1% (draws where only one dose passes the gate rule):")
    say()
    for name, res in (("W60", res_us), ("W63", res_p)):
        for tr in ("grid", "cur"):
            c = [x[0] for x in res[(tr, 0.01, "cur")]]
            g = [x[0] for x in res[(tr, 0.01, "grid")]]
            only_g = sum(1 for p, q in zip(c, g, strict=True) if q and not p)
            only_c = sum(1 for p, q in zip(c, g, strict=True) if p and not q)
            diff = (sum(g) - sum(c)) / len(c)
            say(
                f"- {name}, truth {tr}: grid passes alone in {only_g}, current alone in "
                f"{only_c} of {len(c)} draws; grid minus current {diff:+.1%}."
            )
    say()
    for name in ("W60", "W63"):
        pg, pc = summary[(name, "grid", 0.01, "grid")], summary[(name, "grid", 0.01, "cur")]
        verdict = "jitter cost the design power" if pg - pc >= 0.05 else "no material cost"
        low = (
            " Both pass shares are below 20%: the design could not find a 1% link with either dose."
            if max(pg, pc) < 0.20
            else ""
        )
        say(
            f"- **{name} (card reading, truth A, R^2 1%): grid {pg:.1%} vs current {pc:.1%}: "
            f"{verdict}.**{low}"
        )
    say()
    say(f"Run time {time.time() - t_start:.0f} s.")
    out = RESULTS / ("dfa-grid-1-clean.md" if CLEAN else "dfa-grid-1.md")
    out.write_text(
        "# dfa-grid-1: DFA box-grid jitter and W60/W63 power ("
        + ("post-review clean run" if CLEAN else "first run")
        + ")\n\nCard `research/cards/dfa-grid-1.md`; produced by `research/lib/dfagrid1.py`"
        + (" with CLEAN=1" if CLEAN else "")
        + ". Descriptive and planted-signal control only. "
        + (
            "Clean offsets only (o <= n - 127): no column, placebos included, is within 24 "
            "months of the real alignment; pass shares only.\n\n"
            if CLEAN
            else "The true-dose column stays 24+ months from the real alignment, but some shifted "
            "placebo columns of 52 (W60) / 51 (W63) draws fall within 24 months of it after the "
            "wrap (post-review finding): those placebo t entered the ranks and were never printed "
            "or read. See the clean run, results/dfa-grid-1-clean.md.\n\n"
        )
        + "\n".join(lines)
        + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
