"""Lane wide-39, gate W66: inflation uncertainty across countries as a relative term-premium dose
(card pushed before any number: research/cards/wide-39.md; counted under W24's mechanism).

Do a country's 10-year government bonds earn more over local bills, relative to the other
countries' bonds, in the twelve months after its monthly inflation has been harder to forecast
than theirs? Dose: ln residual SD of an AR(4) of trailing-seasonally-adjusted monthly CPI
inflation over 120 months, minus its own past 60-month mean, demeaned across countries by
month. Everything else (loaders, outcome, controls, rows, fit, shifted and IAAFT families) is
W63's `inflmemxc1`, imported unchanged. Predicted b > 0 (ranks on t).

    DRY=1 uv run python -I research/lib/wide39.py   # counts, acf, regime lines
    uv run python -I research/lib/wide39.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import inflmemxc1 as ix  # noqa: E402
from wide27 import mi, ym  # noqa: E402
from wide30 import detrend  # noqa: E402
from wide35 import inflation, seasonal_adjust  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

GATE = ix.GATE
WITH_US = ix.WITH_US
ROWS = ix.ROWS
REP = ix.REP
WINDOW = 120
AR_P = 4
SEED = 6666
SEED_REP = 6667
SEED_SP = 6668
N_SP = 1000
DE_JP_REBASE = mi(2020, 1)

Panel = dict[str, dict[int, float]]


# ------------------------------------------------------------------ dose


def ar_ln_sd(x: Sequence[float] | np.ndarray, p: int = AR_P) -> float:
    """ln of the residual SD of an OLS AR(p) with a constant (dof: n - p - (p + 1))."""
    a = np.asarray(x, dtype=float)
    y = a[p:]
    xs = np.column_stack([np.ones(len(y))] + [a[p - j : len(a) - j] for j in range(1, p + 1)])
    coef = np.linalg.lstsq(xs, y, rcond=None)[0]
    e = y - xs @ coef
    ss = float(e @ e) / (len(y) - p - 1)
    return 0.5 * math.log(ss) if ss > 0 else math.nan


def rolling_unc(ps: Mapping[int, float], window: int = WINDOW) -> dict[int, float]:
    """u(m) = ar_ln_sd of p* over m-window+1 .. m, where all months are present."""
    out: dict[int, float] = {}
    for m in sorted(ps):
        w = [ps.get(m - i) for i in range(window - 1, -1, -1)]
        if any(v is None for v in w):
            continue
        out[m] = ar_ln_sd(np.array(w, dtype=float))
    return out


def country_unc(cpi: Mapping[int, float], stale: bool = True) -> dict[int, float]:
    """u(m) where defined and (if `stale`) W63's stale rule holds."""
    p = inflation(cpi)
    u = rolling_unc(seasonal_adjust(p))
    return {
        m: v
        for m, v in u.items()
        if not math.isnan(v) and (not stale or ix.stale_share(p, m) <= ix.STALE)
    }


def pi12(cpi: Mapping[int, float]) -> dict[int, float]:
    """100 x twelve-month log change of CPI."""
    return {m: 100.0 * math.log(v / cpi[m - 12]) for m, v in cpi.items() if m - 12 in cpi}


def forecast_errors12(p12: Mapping[int, float], n_fit: int = WINDOW) -> dict[int, float]:
    """e12(t) = pi12(t) - forecast made at t-12 from OLS of pi12(s+12) on [1, pi12(s),
    pi12(s-12)] over the n_fit latest origins s <= t-24 (targets known at t-12)."""
    out: dict[int, float] = {}
    for t in sorted(p12):
        o = t - 12
        if o not in p12 or o - 12 not in p12:
            continue
        ss = range(o - 12 - n_fit + 1, o - 12 + 1)
        rows = [(p12.get(s + 12), p12.get(s), p12.get(s - 12)) for s in ss]
        if any(v is None for r in rows for v in r):
            continue
        a = np.array(rows, dtype=float)
        xs = np.column_stack([np.ones(n_fit), a[:, 1], a[:, 2]])
        coef = np.linalg.lstsq(xs, a[:, 0], rcond=None)[0]
        f = coef[0] + coef[1] * p12[o] + coef[2] * p12[o - 12]
        out[t] = p12[t] - float(f)
    return out


def rolling_rms_ln(e: Mapping[int, float], window: int = WINDOW) -> dict[int, float]:
    """ln root mean square of e over m-window+1 .. m, where all present."""
    out: dict[int, float] = {}
    for m in sorted(e):
        w = [e.get(m - i) for i in range(window)]
        if any(v is None for v in w):
            continue
        ms = sum(v * v for v in w if v is not None) / window
        if ms > 0:
            out[m] = 0.5 * math.log(ms)
    return out


# ------------------------------------------------------------------ shared-phase null


def to_grid(
    dose: Mapping[str, Mapping[int, float]],
) -> tuple[np.ndarray, np.ndarray, list[str], int]:
    """(grid G x M with NaN where undefined, mask, markets, first month)."""
    cs = sorted(c for c in dose if dose[c])
    m0 = min(min(dose[c]) for c in cs)
    m1 = max(max(dose[c]) for c in cs)
    g = np.full((m1 - m0 + 1, len(cs)), np.nan)
    for j, c in enumerate(cs):
        for m, v in dose[c].items():
            g[m - m0, j] = v
    return g, ~np.isnan(g), cs, m0


def shared_phase_raw(
    rng: np.random.Generator, grid: np.ndarray, mask: np.ndarray, s: int
) -> np.ndarray:
    """(G, M, s) per panel-dk-size-1's S null before the month demeaning: each market's D minus
    its mean, zero-filled, Fourier phases shifted by one random phase per frequency common to
    all markets, back-transformed, read at the market's defined months, rank-remapped to its
    own real values."""
    g, nm = grid.shape
    z = np.zeros((g, nm))
    for j in range(nm):
        mk = mask[:, j]
        if mk.any():
            z[mk, j] = grid[mk, j] - grid[mk, j].mean()
    f = np.fft.rfft(z, axis=0)
    th = rng.uniform(0, 2 * np.pi, (f.shape[0], 1, s))
    th[0] = 0.0
    if g % 2 == 0:
        th[-1] = 0.0
    x = np.fft.irfft(f[:, :, None] * np.exp(1j * th), n=g, axis=0)
    out = np.full((g, nm, s), np.nan)
    for j in range(nm):
        mk = np.flatnonzero(mask[:, j])
        if not len(mk):
            continue
        srt = np.sort(grid[mk, j])
        order = np.argsort(x[mk, j, :], axis=0)
        v = np.empty((len(mk), s))
        np.put_along_axis(v, order, np.broadcast_to(srt[:, None], (len(mk), s)), axis=0)
        out[mk, j, :] = v
    return out


def shared_phase(
    rng: np.random.Generator, grid: np.ndarray, mask: np.ndarray, s: int
) -> np.ndarray:
    """`shared_phase_raw`, then demeaned across markets by month (the S null's doses)."""
    out = shared_phase_raw(rng, grid, mask, s)
    cnt = mask.sum(axis=1)
    mean = np.where(cnt[:, None] > 0, np.nansum(out, axis=1) / np.maximum(cnt, 1)[:, None], 0.0)
    return out - mean[:, None, :]


def grid_dose(sur: np.ndarray, mask: np.ndarray, cs: Sequence[str], m0: int, k: int) -> Panel:
    """Draw k of a (G, M, s) surrogate array as a dose dict."""
    return {
        c: {m0 + int(i): float(sur[i, j, k]) for i in np.flatnonzero(mask[:, j])}
        for j, c in enumerate(cs)
    }


def percentile(true: float, null: Sequence[float]) -> float:
    """Share (%) of null draws with t <= the true t (NaN draws ignored)."""
    a = np.array([v for v in null if not math.isnan(v)])
    return 100.0 * float(np.mean(a <= true)) if len(a) else math.nan


def corr_common(
    a: Mapping[str, Mapping[int, float]],
    b: Mapping[str, Mapping[int, float]],
    rows: Sequence[Sequence[object]],
) -> tuple[float, int]:
    """Pooled correlation of a and b over the rows' (country, month) where both are defined."""
    va, vb = [], []
    for r in rows:
        c, m = str(r[0]), int(r[1])  # type: ignore[call-overload]
        if m in a.get(c, {}) and m in b.get(c, {}):
            va.append(a[c][m])
            vb.append(b[c][m])
    if len(va) < 3:
        return math.nan, len(va)
    return float(np.corrcoef(va, vb)[0, 1]), len(va)


# ------------------------------------------------------------------ run (needs the cache)


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull6
    import hhcredit1
    import panelnull

    cpi, ex, ly, sr = ix.load()
    unc = {c: country_unc(cpi[c]) for c in WITH_US}
    own = {c: detrend(unc[c]) for c in WITH_US}
    dose = ix.demean(own, GATE)
    rel = ix.relative(ex, GATE)
    grows = ix.rows_for(rel, dose, *ROWS)
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s)
        lines.append(s)

    def sp(s: Mapping[int, float]) -> str:
        return f"{ym(min(s))} .. {ym(max(s))}" if s else "-"

    say("## Dry run (counts only)")
    say()
    say("| Country | CPI | u(m) defined | own-detrended x(m) | bond excess | gate rows |")
    say("|---|---|---|---|---|---:|")
    for c in WITH_US:
        nr = sum(1 for r in grows if r[0] == c)
        say(f"| {c} | {sp(cpi[c])} | {sp(unc[c])} | {sp(own[c])} | {sp(ex[c])} | {nr} |")
    acf = ix.pooled_acf(dose, *ROWS)
    gv = np.array([dose[r[0]][r[1]] for r in grows])
    uv = np.array([unc[r[0]][r[1]] for r in grows])
    miss = sum(1 for k in ix.SHIFTS for r in grows if r[1] - k not in dose[r[0]])
    say()
    say(
        f"Gate rows {len(grows)} ({ym(min(r[1] for r in grows))} .. "
        f"{ym(max(r[1] for r in grows))})."
    )
    say(
        f"Pooled within-country lag-1 acf of D on the gate rows {acf:.3f}: "
        f"IAAFT gates: {acf >= 0.8}."
    )
    say(
        f"D on the gate rows: SD {gv.std(ddof=1):.3f}; u(m) mean {uv.mean():.2f} "
        f"(residual SD {100 * math.exp(uv.mean()):.3f}% a month), SD {uv.std(ddof=1):.2f}."
    )
    say(f"Shifted (row, k) pairs with no dose: {miss} of {len(grows) * len(ix.SHIFTS)}.")
    say()
    say(
        "Single-series regime check per country (gatenull6.dry_run_line, descriptive; "
        "local excess, x(m)):"
    )
    say()
    loc = {c: dict(ex[c]) for c in WITH_US}
    for c in GATE:
        cr = ix.rows_for({c: loc[c]}, {c: own[c]}, *ROWS)
        rf = gatenull6.regime_flag(
            [ix.to_date(r[1]) for r in cr], [own[c][r[1]] for r in cr], [r[2] for r in cr], 1
        )
        say(f"- {c}: " + gatenull6.dry_run_line("W66-" + c, rf, 1))
    if DRY:
        return

    gating = acf >= 0.8
    sur = hhcredit1.surrogates(dose, ix.N_SURR, SEED)
    b0, t0, n0 = ix.fit(grows, dose)
    ts_shift = [ix.fit(grows, dose, k)[1] for k in ix.SHIFTS]
    ts_surr = [ix.fit(grows, s)[1] for s in sur]
    r_shift, r_surr = ix.rank_high(t0, ts_shift), ix.rank_high(t0, ts_surr)
    ok = ix.passes(b0, t0, r_shift, r_surr if gating else None)
    sd = float(gv.std(ddof=1))

    def fam(ts: Sequence[float]) -> str:
        a = np.array([t for t in ts if not math.isnan(t)])
        return (
            f"SD {a.std(ddof=1):.2f}, median {np.median(a):+.2f}, 5/95% "
            f"{np.quantile(a, 0.05):+.2f}/{np.quantile(a, 0.95):+.2f}, extremes "
            f"{a.min():+.2f}/{a.max():+.2f}, share |t| > 2 {np.mean(np.abs(a) > 2):.0%}"
        )

    # shared-phase null (descriptive, panel-dk-size-1 proposal 3)
    g, mask, cs, m0 = to_grid(dose)
    spa = shared_phase(np.random.default_rng(SEED_SP), g, mask, N_SP)
    ts_sp = [ix.fit(grows, grid_dose(spa, mask, cs, m0, k))[1] for k in range(N_SP)]
    asp = np.abs(np.array([t for t in ts_sp if not math.isnan(t)]))

    say()
    say("## Result")
    say()
    say(
        f"**W66: b {b0:+.3f}% over twelve months per unit of D ({b0 * sd:+.3f}% per SD of "
        f"{sd:.3f}), DK t {t0:+.2f}, {n0} rows; rank of t {r_shift} of 41 earlier-dose "
        f"calendars and {r_surr} of 41 IAAFT surrogates ({'gating' if gating else 'shown'}): "
        f"{'PASS (kill-only)' if ok else 'FAIL'}.**"
    )
    say()
    say(
        f"Shared-phase null of the own dose (descriptive, {len(asp)} draws, seed {SEED_SP}): "
        f"true t at percentile {percentile(t0, ts_sp):.1f}; P(|t| >= 2) {np.mean(asp >= 2):.1%}; "
        f"95% |t| {np.quantile(asp, 0.95):.2f}; mean t {np.nanmean(ts_sp):+.2f}."
    )
    say()
    say(f"Shifted null: {fam(ts_shift)}.")
    say(f"IAAFT null: {fam(ts_surr)}.")

    a, z = ROWS
    cells: list[tuple[str, float, float, int]] = [("Gate", b0, t0, n0)]
    cells.append(("No controls", *ix.fit(grows, dose, spec=ix.FitSpec(controls=False))))
    spread = {
        c: {m: ly[c][m + 1] - sr[c][m + 1] for m in ly[c] if m + 1 in ly[c] and m + 1 in sr[c]}
        for c in GATE
    }
    inf12 = {c: pi12(cpi[c]) for c in GATE}
    alpha = {c: ix.country_stats(cpi[c], "dfa") for c in GATE}
    ddfa = ix.demean({c: detrend(alpha[c]) for c in GATE}, GATE)
    for lab, extra in (
        ("+ term spread (10y - 3m, m+1), demeaned", ix.demean(spread, GATE)),
        ("+ 12-month CPI inflation to m, demeaned", ix.demean(inf12, GATE)),
        ("+ W63's DFA dose D_dfa", ddfa),
    ):
        cells.append((lab, *ix.fit(grows, dose, spec=ix.FitSpec(extra=(extra,)))))
    rho, nrho = corr_common(dose, ddfa, grows)
    lvl = ix.demean({c: {m: v for m, v in unc[c].items() if m in own[c]} for c in GATE}, GATE)
    cells.append(("Level dose u(m), demeaned", *ix.fit(ix.rows_for(rel, lvl, a, z), lvl)))
    nost = ix.demean({c: detrend(country_unc(cpi[c], stale=False)) for c in GATE}, GATE)
    cells.append(("No stale rule", *ix.fit(ix.rows_for(rel, nost, a, z), nost)))
    u12 = ix.demean(
        {c: detrend(rolling_rms_ln(forecast_errors12(pi12(cpi[c])))) for c in GATE}, GATE
    )
    cells.append(("Twelve-month forecast error (u12)", *ix.fit(ix.rows_for(rel, u12, a, z), u12)))
    cells.append(
        (
            "Horizon 6 months (m+3 .. m+8, DK 9)",
            *ix.fit(ix.rows_for(rel, dose, a, z, h=6), dose, spec=ix.FitSpec(lags=9)),
        )
    )
    cells.append(("Rows 1991-01 .. 2007-12", *ix.fit([r for r in grows if r[1] < ix.HALF], dose)))
    cells.append(("Rows 2008-01 .. 2024-07", *ix.fit([r for r in grows if r[1] >= ix.HALF], dose)))
    cells.append(
        (
            "Without rows 2020-01 .. 2023-12",
            *ix.fit(ix.rows_for(rel, dose, a, z, drop=ix.PANDEMIC), dose),
        )
    )
    cells.append(
        (
            "Without DE and JP rows from 2020-01 (rebasing)",
            *ix.fit(
                [r for r in grows if not (r[0] in ("DE", "JP") and r[1] >= DE_JP_REBASE)], dose
            ),
        )
    )
    absd = {c: own[c] for c in GATE}
    cells.append(
        (
            "Absolute: local excess, x(m) not demeaned, dummies",
            *ix.fit(ix.rows_for(loc, absd, a, z), absd),
        )
    )
    d8 = ix.demean(own, WITH_US)
    rel8 = ix.relative(ex, WITH_US)
    cells.append(("With the US (8 countries)", *ix.fit(ix.rows_for(rel8, d8, a, z), d8)))
    fb, ft, fn = ix.fama_macbeth(grows, dose)
    say()
    say("| Cell (% over twelve months per unit of D) | b | t | rows |")
    say("|---|---:|---:|---:|")
    for lab, b, t, n in cells:
        say(f"| {'**' + lab + '**' if lab == 'Gate' else lab} | {ix.fmt(b, t, n)} |")
    say(f"| Fama-MacBeth (monthly slopes, NW 12; n = months) | {ix.fmt(fb, ft, fn)} |")
    say()
    say(f"Pooled correlation of D with W63's D_dfa on the gate rows: {rho:+.3f} ({nrho} rows).")
    say()
    say(
        "Per country (single series, local excess, x(m), c12 + c36 on local excess, "
        "constant, NW 18):"
    )
    say()
    say("| Country | b | t | rows |")
    say("|---|---:|---:|---:|")
    for c in GATE:
        cr = ix.rows_for({c: loc[c]}, {c: own[c]}, a, z)
        say(f"| {c} | {ix.fmt(*ix.fit(cr, {c: own[c]}))} |")

    def cell(rs: Sequence[Sequence[object]]) -> tuple[float, Sequence[float], int]:
        _, t, n = ix.fit(rs, dose)
        return t, [ix.fit(rs, dose, k)[1] for k in ix.SHIFTS], n

    say()
    for s in panelnull.diagnostic_block(grows, dose, ix.SHIFTS, cell, ix.window):
        say(s)

    if ok:
        rep_dose = ix.demean(own, WITH_US)
        rep_rel = ix.relative(ex, WITH_US)
        rrows = ix.rows_for(rep_rel, rep_dose, *REP)
        rb, rt, rn = ix.fit(rrows, rep_dose)
        rsur = hhcredit1.surrogates(rep_dose, ix.N_SURR, SEED_REP)
        rr = ix.rank_high(rt, [ix.fit(rrows, s)[1] for s in rsur])
        rok = rb > 0 and rt >= 2 and rr <= 2
        rcs = sorted({r[0] for r in rrows})
        say()
        say(
            f"**R66: b {rb:+.3f}, DK t {rt:+.2f}, {rn} rows ({', '.join(rcs)}), surrogate rank "
            f"{rr} of 41: {'PASS' if rok else 'FAIL'}.**"
        )
    else:
        say()
        say("R66 not run (the gate failed).")
    out = RESULTS / "inflation-uncertainty-xc.md"
    out.write_text(
        "# W66 `inflation-uncertainty` across countries: run output\n\n"
        "Lane wide-39, card `research/cards/wide-39.md`; produced by `research/lib/wide39.py` "
        "(the one real run). Statistics only, no levels.\n\n" + "\n".join(lines) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
