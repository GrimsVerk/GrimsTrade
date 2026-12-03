"""Lane wide-47, gate W76 `curve-carry` (card pushed before any number: research/cards/wide-47.md;
counted under `ts-carry`'s mechanism).

Does a country's duration-neutral 5y-10y zero-curve trade (long 10y, short 2 x 5y, cash at the
3-month rate) earn more, relative to the other countries' same trade, in the twelve months after
a one-month skip, when its carry (the trade's return if the curve stays put) is higher than
theirs? Zero curves only (CA, CH, GB, US), one pricing convention for all. Predicted b > 0.

    DRY=1 uv run python -I research/lib/wide47.py   # counts, acf, data checks
    uv run python -I research/lib/wide47.py         # the one real run -> results/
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
import zccurve1 as zc  # noqa: E402
from wide27 import mi, ym  # noqa: E402
from wide30 import detrend  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

PANEL = ("CA", "CH", "GB", "US")  # zero curves
PAR = ("DE", "JP", "NO", "SE")  # R76 (par), run only if W76 passes
ROWS = (mi(1991, 1), mi(2024, 8))
RET_LAST = mi(2025, 9)
GAP = 2  # first outcome month m + 2 (one-month skip)
H = 12
LAGS = 18
SHIFTS = ix.SHIFTS  # 25, 27, ..., 103
N_SURR = 40
SEED = 7676
SEED_SP = 7677
SEED_R = 7678
N_SP = 1000
HALF = mi(2008, 1)
PANDEMIC = (mi(2020, 1), mi(2023, 12))

Panel = dict[str, dict[int, float]]
Row = tuple[str, int, float, float, float]


# ------------------------------------------------------------------ pure


def carry(
    curve: zc.Curve, kind: str, long_n: float, short_n: float, short_rate: Mapping[int, float]
) -> dict[int, float]:
    """C(m), % a year: 12 x the one-month excess return of `zccurve1.trade`'s position if the
    month-m curve does not move (start and end yields both from month m; rf = short rate of m).
    'zero': roll-down from the (n - 1/12) yield of the same curve; 'par': coupon accrual only."""
    out: dict[int, float] = {}
    for m in sorted(curve):
        a = curve[m]
        if m not in short_rate or long_n not in a or short_n not in a:
            continue
        rf = short_rate[m] / 100.0 / 12.0
        if kind == "zero":
            rl = zc.zero_return(a[long_n], a.get(long_n - zc.ONE, a[long_n]), long_n)
            rs = zc.zero_return(a[short_n], a.get(short_n - zc.ONE, a[short_n]), short_n)
            h = long_n / short_n
        elif kind == "par":
            rl = zc.lx.bond_step(a[long_n], a[long_n], long_n, zc.ONE)
            rs = zc.lx.bond_step(a[short_n], a[short_n], short_n, zc.ONE)
            h = zc.par_duration(a[long_n], long_n) / zc.par_duration(a[short_n], short_n)
        else:
            raise ValueError(kind)
        out[m] = 1200.0 * ((rl - rf) - h * (rs - rf))
    return out


def slope(curve: zc.Curve, long_n: float = 10.0, short_n: float = 5.0) -> dict[int, float]:
    """y(long_n) - y(short_n) at each month, pp (the value dose of shown cell 6)."""
    return {m: c[long_n] - c[short_n] for m, c in curve.items() if long_n in c and short_n in c}


def window(m: int, gap: int = GAP, h: int = H) -> tuple[int, int]:
    """Outcome months of row m."""
    return m + gap, m + gap + h - 1


def clean_shift(k: int, gap: int = GAP, h: int = H) -> bool:
    """True when the real-alignment outcome window of D(m - k) ends before the gate outcome
    window of row m begins (the dose is a point value: no construction window)."""
    return window(-k, gap, h)[1] < window(0, gap, h)[0]


def rows_gap(
    r: Mapping[str, Mapping[int, float]],
    dose: Mapping[str, Mapping[int, float]],
    first: int,
    last: int,
    gap: int = GAP,
    h: int = H,
    drop: tuple[int, int] | None = None,
) -> list[Row]:
    """(i, m, y, c12, c36): y = sum of r over m+gap .. m+gap+h-1; controls end at m+gap-1
    (c12 over the 12 months, c36 over the 36 months before the outcome); every month present."""
    out: list[Row] = []
    for c in sorted(dose):
        rc = r.get(c, {})
        for m in sorted(dose[c]):
            if not first <= m <= last or (drop and drop[0] <= m <= drop[1]):
                continue
            a, b = window(m, gap, h)
            y = ix.wsum(rc, a, b)
            c12 = ix.wsum(rc, a - 12, a - 1)
            c36 = ix.wsum(rc, a - 36, a - 1)
            if any(math.isnan(v) for v in (y, c12, c36)):
                continue
            out.append((c, m, y, c12, c36))
    return out


def trades(
    curves: Mapping[str, tuple[str, zc.Curve]],
    sr: Mapping[str, Mapping[int, float]],
    markets: Sequence[str],
    long_n: float = 10.0,
    short_n: float = 5.0,
    last: int = RET_LAST,
) -> tuple[Panel, Panel]:
    """(monthly trade excess %, carry % a year) per market, months up to `last`; each market
    priced by its own curve kind (the card keeps one kind per sample)."""
    tr: Panel = {}
    ca: Panel = {}
    for c in markets:
        kind, cv = curves[c]
        s = sr.get(c, {})
        tr[c] = {m: v for m, v in zc.trade(cv, kind, long_n, short_n, s).items() if m <= last}
        ca[c] = {m: v for m, v in carry(cv, kind, long_n, short_n, s).items() if m <= last}
    return tr, ca


# ------------------------------------------------------------------ run (needs the cache)


def main() -> None:  # pragma: no cover - needs the cache
    import hhcredit1
    import paneldksize1
    import panelnull
    import wide39 as w39

    _cpi, _ex, _ly, sr = ix.load()
    curves = {c: zc.curve(c) for c in (*PANEL, *PAR)}
    assert all(curves[c][0] == "zero" for c in PANEL)
    assert all(curves[c][0] == "par" for c in PAR)
    loc, car = trades(curves, sr, PANEL)
    dose = ix.demean(car, PANEL)
    rel = ix.relative(loc, PANEL)
    a0, z0 = ROWS
    grows = rows_gap(rel, dose, a0, z0)
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s)
        lines.append(s)

    def sp(s: Mapping[int, float]) -> str:
        return f"{ym(min(s))} .. {ym(max(s))}" if s else "-"

    say("## Dry run (counts and data checks; no dose-outcome number)")
    say()
    say("| Country | kind | trade months | carry months | gate rows |")
    say("|---|---|---|---|---:|")
    for c in PANEL:
        nr = sum(1 for r in grows if r[0] == c)
        say(f"| {c} | {curves[c][0]} | {sp(loc[c])} | {sp(car[c])} | {nr} |")
    acf = ix.pooled_acf(dose, *ROWS)
    gating = acf >= 0.8
    gv = np.array([dose[r[0]][r[1]] for r in grows])
    yv = np.array([r[2] for r in grows])
    slo = {c: slope(curves[c][1]) for c in PANEL}
    cs_pairs = [(car[c][m], slo[c][m]) for c in PANEL for m in car[c] if m in slo[c] and a0 <= m]
    cp = np.array(cs_pairs)
    say()
    say(
        f"Gate rows {len(grows)} ({ym(min(r[1] for r in grows))} .. "
        f"{ym(max(r[1] for r in grows))})."
    )
    say(
        f"Pooled within-country lag-1 acf of D on the gate rows {acf:.3f}: IAAFT gates: "
        f"{gating}. D SD {gv.std(ddof=1):.3f} pp a year. Outcome y SD {yv.std(ddof=1):.2f}%."
    )
    say(
        f"Pooled corr(carry, 5y-10y zero slope) from 1991-01: "
        f"{np.corrcoef(cp[:, 0], cp[:, 1])[0, 1]:+.3f} ({len(cp)} country-months)."
    )
    say(f"Clean shifts (k = {SHIFTS[0]} .. {SHIFTS[-1]}): {all(clean_shift(k) for k in SHIFTS)}.")
    if DRY:
        _write(lines, dry=True)
        return

    b0, t0, n0 = ix.fit(grows, dose)
    ts_shift = [ix.fit(grows, dose, k)[1] for k in SHIFTS]
    sur = hhcredit1.surrogates(dose, N_SURR, SEED)
    ts_surr = [ix.fit(grows, s)[1] for s in sur]
    r_shift, r_surr = ix.rank_high(t0, ts_shift), ix.rank_high(t0, ts_surr)
    g, mask, cs, m0 = w39.to_grid(dose)
    spa = paneldksize1.shared_phase(np.random.default_rng(SEED_SP), g, mask, N_SP)
    ts_sp = [ix.fit(grows, w39.grid_dose(spa, mask, cs, m0, k))[1] for k in range(N_SP)]
    asp = np.abs(np.array([t for t in ts_sp if not math.isnan(t)]))
    q95 = float(np.quantile(asp, 0.95))
    passed = ix.passes(b0, t0, r_shift, r_surr if gating else None) and t0 > q95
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
        f"**W76: b {b0:+.3f}% over twelve months per pp a year of relative carry ({b0 * sd:+.3f}% "
        f"per SD of {sd:.3f}), DK t {t0:+.2f}, {n0} rows; rank of t {r_shift} of 41 clean "
        f"shifted calendars and {r_surr} of 41 IAAFT surrogates "
        f"({'gating' if gating else 'shown'}); S-null 95% |t| {q95:.2f} (kill if t <= it): "
        f"{'PASS (kill-only)' if passed else 'FAIL'}.**"
    )
    say()
    say(
        f"Shared-phase S null (paneldksize1.shared_phase, {len(asp)} draws, seed {SEED_SP}): true "
        f"t at percentile {w39.percentile(t0, ts_sp):.1f}; P(|t| >= 2) {np.mean(asp >= 2):.1%}; "
        f"95% |t| {q95:.2f}; mean t {np.nanmean(ts_sp):+.2f}."
    )
    say(f"Shifted null (k 25..103): {fam(ts_shift)}.")
    say(f"IAAFT null: {fam(ts_surr)}.")

    cells: list[tuple[str, float, float, int]] = [("Gate", b0, t0, n0)]
    cells.append(("1. No controls", *ix.fit(grows, dose, spec=ix.FitSpec(controls=False))))
    cells.append(
        ("2. No country dummies (constant)", *ix.fit(grows, dose, spec=ix.FitSpec(dummies=False)))
    )
    r1 = rows_gap(rel, dose, a0, z0, gap=1)
    cells.append(("3. No skip: outcome m+1 .. m+12", *ix.fit(r1, dose)))
    cells.append(("4a. Rows 1991-01 .. 2007-12", *ix.fit([r for r in grows if r[1] < HALF], dose)))
    cells.append(("4b. Rows 2008-01 .. 2024-08", *ix.fit([r for r in grows if r[1] >= HALF], dose)))
    cells.append(
        (
            "5. Without rows 2020-01 .. 2023-12",
            *ix.fit(rows_gap(rel, dose, a0, z0, drop=PANDEMIC), dose),
        )
    )
    vd = ix.demean(slo, PANEL)
    cells.append(("6. Value dose: relative 5y-10y slope", *ix.fit(rows_gap(rel, vd, a0, z0), vd)))
    od = ix.demean({c: detrend(car[c]) for c in PANEL}, PANEL)
    cells.append(
        ("7. Carry own-detrended (60 months), demeaned", *ix.fit(rows_gap(rel, od, a0, z0), od))
    )
    for drop_c in PANEL:
        keep = tuple(c for c in PANEL if c != drop_c)
        d3 = ix.demean(car, keep)
        r3 = ix.relative(loc, keep)
        cells.append((f"8. Without {drop_c}", *ix.fit(rows_gap(r3, d3, a0, z0), d3)))
    loc2, car2 = trades(curves, sr, PANEL, 10.0, 2.0)
    d2 = ix.demean(car2, PANEL)
    rel2 = ix.relative(loc2, PANEL)
    cells.append(("11. 2y-10y trade on its own carry", *ix.fit(rows_gap(rel2, d2, a0, z0), d2)))
    fb, ft, fn = ix.fama_macbeth(grows, dose, 12, min_n=4)
    say()
    say("| Cell (% over twelve months per pp a year of carry) | b | t | rows |")
    say("|---|---:|---:|---:|")
    for lab, b, t, n in cells:
        say(f"| {'**' + lab + '**' if lab == 'Gate' else lab} | {ix.fmt(b, t, n)} |")
    say(
        "| 9. Fama-MacBeth (monthly slopes, 4 countries, NW 12; n = months) | "
        + f"{ix.fmt(fb, ft, fn)} |"
    )
    say()
    say(
        "10. Per country (local trade on own carry, c12 + c36 on the local trade, constant, NW 18):"
    )
    say()
    say("| Country | b | t | rows |")
    say("|---|---:|---:|---:|")
    for c in PANEL:
        cr = rows_gap({c: loc[c]}, {c: car[c]}, a0, z0)
        say(f"| {c} | {ix.fmt(*ix.fit(cr, {c: car[c]}))} |")

    def cell(rs: Sequence[Sequence[object]]) -> tuple[float, Sequence[float], int]:
        _, t, n = ix.fit(rs, dose)
        return t, [ix.fit(rs, dose, k)[1] for k in SHIFTS], n

    gfc = panelnull.Episode("2008-09 (all four)", PANEL, mi(2008, 1), mi(2009, 12))
    say()
    say("12. Diagnostic block (descriptive):")
    say()
    for s in panelnull.diagnostic_block(grows, dose, SHIFTS, cell, window, (gfc,)):
        say(s)

    if passed:
        ploc, pcar = trades(curves, sr, PAR)
        pd = ix.demean(pcar, PAR)
        prel = ix.relative(ploc, PAR)
        prows = rows_gap(prel, pd, a0, z0)
        rb, rt, rn = ix.fit(prows, pd)
        rs = ix.rank_high(rt, [ix.fit(prows, pd, k)[1] for k in SHIFTS])
        pacf = ix.pooled_acf(pd, *ROWS)
        rr = None
        if pacf >= 0.8:
            rr = ix.rank_high(
                rt, [ix.fit(prows, s)[1] for s in hhcredit1.surrogates(pd, N_SURR, SEED_R)]
            )
        rok = ix.passes(rb, rt, rs, rr)
        say()
        say(
            f"**R76 (par: {', '.join(PAR)}): b {rb:+.3f}, DK t {rt:+.2f}, {rn} rows; shifted rank "
            f"{rs} of 41; IAAFT rank {rr if rr is not None else 'not gating'} (acf {pacf:.3f}): "
            f"{'PASS' if rok else 'FAIL'}.**"
        )
    else:
        say()
        say("R76 not run (W76 failed; card).")
    _write(lines)


def _write(lines: Sequence[str], dry: bool = False) -> None:  # pragma: no cover - output
    name = "curve-carry-dry.md" if dry else "curve-carry.md"
    out = RESULTS / name
    out.write_text(
        "# W76 `curve-carry`: run output\n\n"
        "Lane wide-47, card `research/cards/wide-47.md`; produced by `research/lib/wide47.py` "
        f"({'dry run' if dry else 'the one real run'}). Statistics only, no levels.\n\n"
        + "\n".join(lines)
        + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
