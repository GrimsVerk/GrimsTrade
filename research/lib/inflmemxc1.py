"""Lane infl-memory-xc-1, gate W63 `inflation-memory` across countries (card pushed before any
number: research/cards/infl-memory-xc-1.md; W60's mechanism, wide-35).

Do a country's 10-year government bonds earn more over local bills, relative to the other
countries' bonds, in the twelve months after its inflation shows more long memory than theirs?
Dose: the DFA-1 exponent of trailing-seasonally-adjusted monthly CPI inflation over 120 months,
minus its own past 60-month mean, demeaned across countries by month. Row m uses CPI through m,
enters at the end of m+1; outcome: relative excess return months m+3 .. m+14 (averaged publisher A
yields need the one-month gap). Predicted b > 0 (ranks on t).

    DRY=1 uv run python -I research/lib/inflmemxc1.py   # counts, acf, screen, regime lines
    uv run python -I research/lib/inflmemxc1.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import gatepower as gp  # noqa: E402
from wide27 import mi, ym  # noqa: E402
from wide30 import detrend  # noqa: E402
from wide35 import inflation, rolling, seasonal_adjust  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

GATE = ("CA", "CH", "DE", "GB", "JP", "NO", "SE")  # card: the US left out (seen in W60)
WITH_US = (*GATE, "US")
REP_MARKETS = WITH_US  # R63: every country with rows defined in 1966-1989
ROWS = (mi(1991, 1), mi(2024, 7))
REP = (mi(1966, 1), mi(1989, 12))
CPI_LAST = mi(2025, 9)
RET_LAST = mi(2025, 9)
H = 12
GAP = 3  # first outcome month is m + GAP
LAGS = 18
SHIFTS = tuple(range(25, 104, 2))
N_SURR = 40
SEED = 6363
SEED_REP = 6364
WINDOW = 120
STALE = 0.25
HALF = mi(2008, 1)
PANDEMIC = (mi(2020, 1), mi(2023, 12))

Panel = dict[str, dict[int, float]]
Row = tuple[str, int, float, float, float]  # (country, m, y, c12, c36), y and controls in %


# ------------------------------------------------------------------ dose


def stale_share(p: Mapping[int, float], m: int, window: int = WINDOW) -> float:
    """Share of exactly-zero raw monthly changes p(t) over m-window+1 .. m (NaN if any missing)."""
    w = [p.get(m - i) for i in range(window)]
    if any(v is None for v in w):
        return math.nan
    return sum(1 for v in w if v == 0.0) / window


def country_stats(cpi: Mapping[int, float], stat: str = "dfa") -> dict[int, float]:
    """a(m): `stat` ("dfa" or "ar") of p* over the last 120 months, where the stale rule holds."""
    p = inflation(cpi)
    ps = seasonal_adjust(p)
    a = rolling(ps, stat)
    return {m: v for m, v in a.items() if stale_share(p, m) <= STALE and not math.isnan(v)}


def demean(x: Mapping[str, Mapping[int, float]], markets: Sequence[str]) -> Panel:
    """D(i, m) = x(i, m) minus the mean of x(j, m) over `markets` with x defined at m."""
    ms = sorted({m for c in markets for m in x.get(c, {})})
    mean = {}
    for m in ms:
        v = [x[c][m] for c in markets if m in x.get(c, {})]
        mean[m] = sum(v) / len(v)
    return {c: {m: v - mean[m] for m, v in x[c].items()} for c in markets if c in x}


def relative(
    e: Mapping[str, Mapping[int, float]], markets: Sequence[str], min_others: int = 2
) -> Panel:
    """r(i, t) = e(i, t) minus the mean of e(j, t) over the other `markets` defined at t."""
    out: Panel = {}
    for c in markets:
        s: dict[int, float] = {}
        for t, v in e.get(c, {}).items():
            o = [e[j][t] for j in markets if j != c and t in e.get(j, {})]
            if len(o) >= min_others:
                s[t] = v - sum(o) / len(o)
        out[c] = s
    return out


def wsum(s: Mapping[int, float], a: int, b: int) -> float:
    """Sum of s over a .. b (inclusive); NaN if any month is missing."""
    v = [s.get(t) for t in range(a, b + 1)]
    if any(x is None for x in v):
        return math.nan
    return float(sum(x for x in v if x is not None))


def window(m: int, h: int = H) -> tuple[int, int]:
    """Outcome months of row m on the y * 12 + m - 1 index."""
    return m + GAP, m + GAP + h - 1


def rows_for(
    r: Mapping[str, Mapping[int, float]],
    dose: Mapping[str, Mapping[int, float]],
    first: int,
    last: int,
    h: int = H,
    drop: tuple[int, int] | None = None,
) -> list[Row]:
    """(i, m, y, c12, c36) for every (i, m) with D defined, first <= m <= last, not in `drop`,
    and every outcome (m+3 .. m+2+h) and control (m-34 .. m+1) month present."""
    out: list[Row] = []
    for c in sorted(dose):
        rc = r.get(c, {})
        for m in sorted(dose[c]):
            if not first <= m <= last or (drop and drop[0] <= m <= drop[1]):
                continue
            a, b = window(m, h)
            y = wsum(rc, a, b)
            c12 = wsum(rc, m - 10, m + 1)
            c36 = wsum(rc, m - 34, m + 1)
            if any(math.isnan(v) for v in (y, c12, c36)):
                continue
            out.append((c, m, y, c12, c36))
    return out


@dataclass(frozen=True)
class FitSpec:
    controls: bool = True
    dummies: bool = True
    lags: int = LAGS
    extra: tuple[Mapping[str, Mapping[int, float]], ...] = ()


def fit(
    rows: Sequence[Sequence[object]],
    dose: Mapping[str, Mapping[int, float]],
    shift: int = 0,
    spec: FitSpec | None = None,
) -> tuple[float, float, int]:
    """(b in % over the horizon per unit of D, Driscoll-Kraay t by month, rows) of
    y ~ D(i, m - shift) [+ c12 + c36] [+ extra controls] [+ country dummies | + constant]; rows
    whose shifted dose or an extra control is undefined are dropped."""
    spec = spec or FitSpec()
    keep = []
    for row in rows:
        c, m = str(row[0]), int(row[1])  # type: ignore[call-overload]
        if m - shift not in dose.get(c, {}):
            continue
        if any(m not in ex.get(c, {}) for ex in spec.extra):
            continue
        keep.append(row)
    if len(keep) < 10:
        return math.nan, math.nan, len(keep)
    cs = sorted({str(r[0]) for r in keep})
    ci = {c: j for j, c in enumerate(cs)}
    nc = 1 + (2 if spec.controls else 0) + len(spec.extra)
    nd = len(cs) if spec.dummies else 1
    x = np.zeros((len(keep), nc + nd))
    y = np.empty(len(keep))
    per = np.empty(len(keep), dtype=int)
    for n, row in enumerate(keep):
        c, m = str(row[0]), int(row[1])  # type: ignore[call-overload]
        x[n, 0] = dose[c][m - shift]
        j = 1
        if spec.controls:
            x[n, 1], x[n, 2] = float(row[3]), float(row[4])  # type: ignore[arg-type]
            j = 3
        for ex in spec.extra:
            x[n, j] = ex[c][m]
            j += 1
        x[n, nc + (ci[c] if spec.dummies else 0)] = 1.0
        y[n] = float(row[2])  # type: ignore[arg-type]
        per[n] = m
    b, t = gp.dk_fit(x, y, per, spec.lags, 0)
    return b, t, len(keep)


def fama_macbeth(
    rows: Sequence[Row], dose: Mapping[str, Mapping[int, float]], lags: int = 12, min_n: int = 5
) -> tuple[float, float, int]:
    """Mean over months (>= min_n rows) of the cross-sectional slope of y on D, NW t, months."""
    by: dict[int, list[tuple[float, float]]] = {}
    for c, m, y, _, _ in rows:
        by.setdefault(m, []).append((dose[c][m], y))
    sl = []
    for _, v in sorted(by.items()):
        if len(v) < min_n:
            continue
        a = np.array(v)
        xc = a[:, 0] - a[:, 0].mean()
        if xc @ xc > 0:
            sl.append(float(xc @ (a[:, 1] - a[:, 1].mean()) / (xc @ xc)))
    s = np.array(sl)
    if len(s) < 3:
        return math.nan, math.nan, len(s)
    u = s - s.mean()
    n = len(s)
    var = float(u @ u) / n
    for lag in range(1, lags + 1):
        var += 2 * (1 - lag / (lags + 1)) * float(u[lag:] @ u[:-lag]) / n
    t = float(s.mean() / math.sqrt(var / n)) if var > 0 else math.nan
    return float(s.mean()), t, n


def rank_high(true: float, others: Sequence[float]) -> int:
    """1 + number of placebo t strictly above the true t (NaN placebos ignored)."""
    return 1 + sum(o > true for o in others if not math.isnan(o))


def passes(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    """The card's gate: b > 0, t >= 2, rank <= 2 of 41 in the shifted (and surrogate) family."""
    return b > 0 and t >= 2 and r_shift <= 2 and (r_surr is None or r_surr <= 2)


def to_date(m: int) -> date:
    return date(m // 12, m % 12 + 1, 1)


# ------------------------------------------------------------------ data (needs the cache)


def load_cpi(markets: Sequence[str]) -> Panel:  # pragma: no cover - needs the cache
    """CPI by country (BIS long CPI through `long_macro_build.cpi`, up to CPI_LAST): the part of
    `load` that reads no P8-origin file (bond-resource-1)."""
    import long_macro_build as lmb

    return {
        c: {mi(d.year, d.month): v for d, v in lmb.cpi(c) if mi(d.year, d.month) <= CPI_LAST}
        for c in markets
    }


def load() -> tuple[Panel, Panel, Panel, Panel]:  # pragma: no cover - needs the cache
    """(CPI by country, local monthly bond excess % by country, long yield, short rate)."""
    import long_x as lx
    import long_x_build as lxb
    from snaps import PUBA_LONG, p8_label

    cpi: Panel = {}
    ex: Panel = {}
    ly: Panel = {}
    sr: Panel = {}
    cpi.update(load_cpi(WITH_US))
    for c in WITH_US:
        ys = lx.consecutive(lxb.p8v(p8_label(PUBA_LONG, c)))
        short = lxb.us_short() if c == "US" else lxb.short_rate(c)[0]
        s = {mi(d.year, d.month): v for d, v in short}
        bond = lx.bond_returns(ys, 10.0, monthly=True)
        ex[c] = {
            mi(d.year, d.month): 100.0 * (r - s[mi(d.year, d.month) - 1] / 1200.0)
            for d, r in bond
            if mi(d.year, d.month) - 1 in s and mi(d.year, d.month) <= RET_LAST
        }
        ly[c] = {mi(d.year, d.month): v for d, v in ys}
        sr[c] = s
    return cpi, ex, ly, sr


def screen_lines(cpi: Panel) -> list[str]:  # pragma: no cover - needs the cache
    import smoothscreen1 as sc

    out = [
        "| Country, period | n | acf1 | acf2 | VR6 | class | flags | zero share |",
        "|---|---:|---:|---:|---:|---|---|---:|",
    ]
    for c in WITH_US:
        for a, z in ((1962, 1979), (1980, 1999), (2000, 2019), (2020, 2025)):
            ms = [m for m in range(mi(a, 1), min(mi(z, 12), CPI_LAST) + 1) if m in cpi[c]]
            if len(ms) < 24:
                out.append(f"| {c} {a}-{z} | {len(ms)} | | | | n/a | | |")
                continue
            lev = [math.log(cpi[c][m]) for m in ms]
            s = sc.screen(lev, "price")
            cls, fl = sc.classify(s)
            out.append(
                f"| {c} {a}-{z} | {s.n} | {s.acf1.rho:+.2f} | {s.acf2.rho:+.2f} "
                f"| {s.vr[6][0]:.2f} | {cls} | {' '.join(fl) or '-'} | {s.zero:.2f} |"
            )
    return out


def pooled_acf(dose: Mapping[str, Mapping[int, float]], first: int, last: int) -> float:
    """Pooled within-country lag-1 acf of D over months first .. last."""
    num = den = 0.0
    for s in dose.values():
        v = {m: x for m, x in s.items() if first <= m <= last}
        if len(v) < 3:
            continue
        mu = sum(v.values()) / len(v)
        num += sum((v[m] - mu) * (v[m - 1] - mu) for m in v if m - 1 in v)
        den += sum((x - mu) ** 2 for x in v.values())
    return num / den if den > 0 else math.nan


def fmt(b: float, t: float, n: int) -> str:
    return f"{b:+.3f} | {t:+.2f} | {n}"


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull6
    import hhcredit1
    import panelnull

    cpi, ex, ly, sr = load()
    alpha = {c: country_stats(cpi[c], "dfa") for c in WITH_US}
    own = {c: detrend(alpha[c]) for c in WITH_US}
    dose = demean(own, GATE)
    rel = relative(ex, GATE)
    grows = rows_for(rel, dose, *ROWS)
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s)
        lines.append(s)

    say("## Dry run (counts only)")
    say()
    say(
        "| Country | CPI | stale months (a undefined) | a(m) | own-detrended x(m) | bond excess "
        "| gate rows |"
    )
    say("|---|---|---:|---|---|---|---:|")
    for c in WITH_US:
        p = inflation(cpi[c])
        nst = sum(1 for m in p if stale_share(p, m) > STALE)
        nr = sum(1 for r in grows if r[0] == c)
        sp = lambda s: f"{ym(min(s))} .. {ym(max(s))}" if s else "-"  # noqa: E731
        say(f"| {c} | {sp(cpi[c])} | {nst} | {sp(alpha[c])} | {sp(own[c])} | {sp(ex[c])} | {nr} |")
    acf = pooled_acf(dose, *ROWS)
    shift_ok = sum(1 for k in SHIFTS for r in grows if r[1] - k not in dose[r[0]])
    gv = np.array([dose[r[0]][r[1]] for r in grows])
    av = np.array([alpha[r[0]][r[1]] for r in grows])
    say()
    say(
        f"Gate rows {len(grows)} ({ym(min(r[1] for r in grows))} .. "
        f"{ym(max(r[1] for r in grows))})."
    )
    say(
        f"Pooled within-country lag-1 acf of D on the gate rows {acf:.3f}: "
        f"surrogates gate: {acf >= 0.8}."
    )
    say(
        f"D on the gate rows: SD {gv.std(ddof=1):.3f}; a(m) mean {av.mean():.2f}, "
        f"SD {av.std(ddof=1):.2f}."
    )
    say(f"Shifted (row, k) pairs with no dose: {shift_ok} of {len(grows) * len(SHIFTS)}.")
    say()
    say(
        "Single-series regime check per country (gatenull6.dry_run_line, descriptive; "
        "local excess, x(m)):"
    )
    say()
    loc = {c: {t: v for t, v in ex[c].items()} for c in WITH_US}
    for c in GATE:
        cr = rows_for({c: loc[c]}, {c: own[c]}, *ROWS)
        rf = gatenull6.regime_flag(
            [to_date(r[1]) for r in cr], [own[c][r[1]] for r in cr], [r[2] for r in cr], 1
        )
        say(f"- {c}: " + gatenull6.dry_run_line("W63-" + c, rf, 1))
    say()
    say("Smoothing screen (smoothscreen1, monthly log CPI levels):")
    say()
    for s in screen_lines(cpi):
        say(s)
    if DRY:
        return

    gating = acf >= 0.8
    sur = hhcredit1.surrogates(dose, N_SURR, SEED)
    b0, t0, n0 = fit(grows, dose)
    ts_shift = [fit(grows, dose, k)[1] for k in SHIFTS]
    ts_surr = [fit(grows, s)[1] for s in sur]
    r_shift, r_surr = rank_high(t0, ts_shift), rank_high(t0, ts_surr)
    ok = passes(b0, t0, r_shift, r_surr if gating else None)
    sd = float(gv.std(ddof=1))

    def fam(ts: Sequence[float]) -> str:
        a = np.array([t for t in ts if not math.isnan(t)])
        return (
            f"SD {a.std(ddof=1):.2f}, median {np.median(a):+.2f}, 5/95% "
            f"{np.quantile(a, 0.05):+.2f}/{np.quantile(a, 0.95):+.2f}, extremes "
            f"{a.min():+.2f}/{a.max():+.2f}, share |t| > 2 {np.mean(np.abs(a) > 2):.0%}"
        )

    say()
    say("## Result")
    say()
    say(
        f"**W63: b {b0:+.3f}% over twelve months per unit of D ({b0 * sd:+.3f}% per SD of "
        f"{sd:.3f}), "
        f"DK t {t0:+.2f}, {n0} rows; rank of t {r_shift} of 41 earlier-dose calendars and "
        f"{r_surr} of 41 IAAFT surrogates ({'gating' if gating else 'shown'}): "
        f"{'PASS (kill-only)' if ok else 'FAIL'}.**"
    )
    say()
    say(f"Shifted null: {fam(ts_shift)}.")
    say(f"Surrogate null: {fam(ts_surr)}.")

    # shown cells
    cells: list[tuple[str, float, float, int]] = [("Gate", b0, t0, n0)]
    a, z = ROWS
    cells.append(("No controls", *fit(grows, dose, spec=FitSpec(controls=False))))
    spread = {
        c: {m: ly[c][m + 1] - sr[c][m + 1] for m in ly[c] if m + 1 in ly[c] and m + 1 in sr[c]}
        for c in GATE
    }
    inf12 = {
        c: {m: 100 * math.log(cpi[c][m] / cpi[c][m - 12]) for m in cpi[c] if m - 12 in cpi[c]}
        for c in GATE
    }
    cells.append(
        (
            "+ term spread (10y - 3m, m+1), demeaned",
            *fit(grows, dose, spec=FitSpec(extra=(demean(spread, GATE),))),
        )
    )
    cells.append(
        (
            "+ 12-month CPI inflation to m, demeaned",
            *fit(grows, dose, spec=FitSpec(extra=(demean(inf12, GATE),))),
        )
    )
    lvl = demean({c: {m: v for m, v in alpha[c].items() if m in own[c]} for c in GATE}, GATE)
    cells.append(
        ("Level dose a(m), demeaned (own detrend skipped)", *fit(rows_for(rel, lvl, a, z), lvl))
    )
    arx = demean({c: detrend(country_stats(cpi[c], "ar")) for c in GATE}, GATE)
    cells.append(("AR(4) sum, own-detrended, demeaned", *fit(rows_for(rel, arx, a, z), arx)))
    cells.append(
        (
            "Horizon 6 months (m+3 .. m+8, DK 9)",
            *fit(rows_for(rel, dose, a, z, h=6), dose, spec=FitSpec(lags=9)),
        )
    )
    cells.append(("Rows 1991-01 .. 2007-12", *fit([r for r in grows if r[1] < HALF], dose)))
    cells.append(("Rows 2008-01 .. 2024-07", *fit([r for r in grows if r[1] >= HALF], dose)))
    cells.append(
        ("Without rows 2020-01 .. 2023-12", *fit(rows_for(rel, dose, a, z, drop=PANDEMIC), dose))
    )
    absd = {c: own[c] for c in GATE}
    abs_rows = rows_for(loc, absd, a, z)
    cells.append(("Absolute: local excess, x(m) not demeaned, dummies", *fit(abs_rows, absd)))
    d8 = demean(own, WITH_US)
    rel8 = relative(ex, WITH_US)
    cells.append(("With the US (8 countries, seen in W60)", *fit(rows_for(rel8, d8, a, z), d8)))
    fb, ft, fn = fama_macbeth(grows, dose)
    say()
    say("| Cell (% over twelve months per unit of D) | b | t | rows |")
    say("|---|---:|---:|---:|")
    for lab, b, t, n in cells:
        say(f"| {'**' + lab + '**' if lab == 'Gate' else lab} | {fmt(b, t, n)} |")
    say(f"| Fama-MacBeth (monthly slopes, NW 12; n = months) | {fmt(fb, ft, fn)} |")
    say()
    say(
        "Per country (single series, local excess, x(m), c12 + c36 on local excess, "
        "constant, NW 18):"
    )
    say()
    say("| Country | b | t | rows |")
    say("|---|---:|---:|---:|")
    for c in GATE:
        cr = rows_for({c: loc[c]}, {c: own[c]}, a, z)
        say(f"| {c} | {fmt(*fit(cr, {c: own[c]}))} |")

    def cell(rs: Sequence[Sequence[object]]) -> tuple[float, Sequence[float], int]:
        _, t, n = fit(rs, dose)
        return t, [fit(rs, dose, k)[1] for k in SHIFTS], n

    say()
    for s in panelnull.diagnostic_block(grows, dose, SHIFTS, cell, window):
        say(s)

    if ok:
        rep_dose = demean(own, REP_MARKETS)
        rep_rel = relative(ex, REP_MARKETS)
        rrows = rows_for(rep_rel, rep_dose, *REP)
        rb, rt, rn = fit(rrows, rep_dose)
        rsur = hhcredit1.surrogates(rep_dose, N_SURR, SEED_REP)
        rr = rank_high(rt, [fit(rrows, s)[1] for s in rsur])
        rok = rb > 0 and rt >= 2 and rr <= 2
        cs = sorted({r[0] for r in rrows})
        say()
        say(
            f"**R63: b {rb:+.3f}, DK t {rt:+.2f}, {rn} rows ({', '.join(cs)}), surrogate rank "
            f"{rr} of 41: {'PASS' if rok else 'FAIL'}.**"
        )
    else:
        say()
        say("R63 not run (the gate failed).")
    out = RESULTS / "inflation-memory-xc.md"
    out.write_text(
        "# W63 `inflation-memory` across countries: run output\n\n"
        "Lane infl-memory-xc-1, card `research/cards/infl-memory-xc-1.md`; produced by "
        "`research/lib/inflmemxc1.py` (the one real run). Statistics only, no levels.\n\n"
        + "\n".join(lines)
        + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
