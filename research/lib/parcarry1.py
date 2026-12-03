"""Lane par-carry-1, R76: W76's curve-carry rule on the par-priced countries (card pushed before
any number: research/cards/par-carry-1.md; counted as one more gate under `ts-carry`'s mechanism).

Does a country's duration-neutral 5y-10y par trade (long 10y, short h x 5y, cash at the 3-month
rate) earn more, relative to the other par countries' same trade, in the twelve months after a
one-month skip, when its carry (coupon accrual minus cash, no roll-down) is higher than theirs?
JP, SE, DE, NO, all priced as par (one convention). Predicted b > 0.

    DRY=1 uv run python -I research/lib/parcarry1.py   # counts, acf, data checks
    uv run python -I research/lib/parcarry1.py         # the one real run -> results/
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
import wide47 as w47  # noqa: E402
import zccurve1 as zc  # noqa: E402
from wide27 import mi, ym  # noqa: E402
from wide30 import detrend  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

PANEL = w47.PAR  # ("DE", "JP", "NO", "SE"), par curves
ZERO = w47.PANEL  # W76's zero countries (cell 12 only)
ROWS = w47.ROWS
SHIFTS = w47.SHIFTS
N_SURR = 40
SEED = 7678  # fixed for R76 on W76's card
SEED_SP = 7679
N_SP = 1000
HALF = w47.HALF
PANDEMIC = w47.PANDEMIC

Panel = dict[str, dict[int, float]]


# ------------------------------------------------------------------ pure


def winsorise(s: Mapping[int, float], lo: float = 0.01, hi: float = 0.99) -> dict[int, float]:
    """A series clipped at its own lo / hi quantiles (cell 11, benchmark-switch jumps)."""
    if not s:
        return {}
    v = np.array(list(s.values()))
    a, b = float(np.quantile(v, lo)), float(np.quantile(v, hi))
    return {m: min(max(x, a), b) for m, x in s.items()}


def jumps(s: Mapping[int, float], k: float = 5.0) -> int:
    """Number of values beyond k SD of the series' mean."""
    v = np.array(list(s.values()))
    if len(v) < 3:
        return 0
    return int(np.sum(np.abs(v - v.mean()) > k * v.std(ddof=1)))


def grouped(
    loc: Mapping[str, Mapping[int, float]],
    car: Mapping[str, Mapping[int, float]],
    groups: Sequence[Sequence[str]],
) -> tuple[Panel, Panel]:
    """(relative trade, demeaned dose) with both built within each group only (cell 12: no
    relative return or dose ever mixes the groups)."""
    rel: Panel = {}
    dose: Panel = {}
    for g in groups:
        rel.update(ix.relative({c: dict(loc[c]) for c in g}, tuple(g)))
        dose.update(ix.demean({c: dict(car[c]) for c in g}, tuple(g)))
    return rel, dose


# ------------------------------------------------------------------ run (needs the cache)


def main() -> None:  # pragma: no cover - needs the cache
    import hhcredit1
    import paneldksize1
    import panelnull
    import wide39 as w39

    _cpi, _ex, _ly, sr = ix.load()
    curves = {c: zc.curve(c) for c in (*PANEL, *ZERO)}
    assert all(curves[c][0] == "par" for c in PANEL)
    assert all(curves[c][0] == "zero" for c in ZERO)
    loc, car = w47.trades(curves, sr, PANEL)
    dose = ix.demean(car, PANEL)
    rel = ix.relative(loc, PANEL)
    a0, z0 = ROWS
    grows = w47.rows_gap(rel, dose, a0, z0)
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s)
        lines.append(s)

    def sp(s: Mapping[int, float]) -> str:
        return f"{ym(min(s))} .. {ym(max(s))}" if s else "-"

    say("## Dry run (counts and data checks; no dose-outcome number)")
    say()
    say("| Country | kind | 3m rate | trade months | carry months | jumps > 5 SD | gate rows |")
    say("|---|---|---|---|---|---:|---:|")
    for c in PANEL:
        nr = sum(1 for r in grows if r[0] == c)
        say(
            f"| {c} | {curves[c][0]} | {sp(sr.get(c, {}))} | {sp(loc[c])} | {sp(car[c])} | "
            f"{jumps(loc[c])} | {nr} |"
        )
    acf = ix.pooled_acf(dose, *ROWS)
    gating = acf >= 0.8
    gv = np.array([dose[r[0]][r[1]] for r in grows])
    yv = np.array([r[2] for r in grows])
    slo = {c: w47.slope(curves[c][1]) for c in PANEL}
    cp = np.array(
        [(car[c][m], slo[c][m]) for c in PANEL for m in car[c] if m in slo[c] and a0 <= m]
    )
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
        f"Pooled corr(carry, 5y-10y par slope) from 1991-01: "
        f"{np.corrcoef(cp[:, 0], cp[:, 1])[0, 1]:+.3f} ({len(cp)} country-months)."
    )
    say(
        f"Clean shifts (k = {SHIFTS[0]} .. {SHIFTS[-1]}): "
        f"{all(w47.clean_shift(k) for k in SHIFTS)}."
    )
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
        f"**R76: b {b0:+.3f}% over twelve months per pp a year of relative carry ({b0 * sd:+.3f}% "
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
    r1 = w47.rows_gap(rel, dose, a0, z0, gap=1)
    cells.append(("3. No skip: outcome m+1 .. m+12", *ix.fit(r1, dose)))
    cells.append(("4a. Rows 1991-01 .. 2007-12", *ix.fit([r for r in grows if r[1] < HALF], dose)))
    cells.append(("4b. Rows 2008-01 .. 2024-08", *ix.fit([r for r in grows if r[1] >= HALF], dose)))
    cells.append(
        (
            "5. Without rows 2020-01 .. 2023-12",
            *ix.fit(w47.rows_gap(rel, dose, a0, z0, drop=PANDEMIC), dose),
        )
    )
    vd = ix.demean(slo, PANEL)
    cells.append(
        ("6. Value dose: relative 5y-10y par slope", *ix.fit(w47.rows_gap(rel, vd, a0, z0), vd))
    )
    od = ix.demean({c: detrend(car[c]) for c in PANEL}, PANEL)
    cells.append(
        ("7. Carry own-detrended (60 months), demeaned", *ix.fit(w47.rows_gap(rel, od, a0, z0), od))
    )
    for drop_c in PANEL:
        keep = tuple(c for c in PANEL if c != drop_c)
        d3 = ix.demean(car, keep)
        r3 = ix.relative(loc, keep)
        cells.append((f"8. Without {drop_c}", *ix.fit(w47.rows_gap(r3, d3, a0, z0), d3)))
    wrel = ix.relative({c: winsorise(loc[c]) for c in PANEL}, PANEL)
    cells.append(
        (
            "11. Trade returns winsorised 1/99% per country",
            *ix.fit(w47.rows_gap(wrel, dose, a0, z0), dose),
        )
    )
    zloc, zcar = w47.trades(curves, sr, ZERO)
    rel8, dose8 = grouped({**loc, **zloc}, {**car, **zcar}, (PANEL, ZERO))
    cells.append(
        (
            "12. Pooled 8 (par 4 + zero 4, relative and demeaned within group)",
            *ix.fit(w47.rows_gap(rel8, dose8, a0, z0), dose8),
        )
    )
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
        cr = w47.rows_gap({c: loc[c]}, {c: car[c]}, a0, z0)
        say(f"| {c} | {ix.fmt(*ix.fit(cr, {c: car[c]}))} |")

    def cell(rs: Sequence[Sequence[object]]) -> tuple[float, Sequence[float], int]:
        _, t, n = ix.fit(rs, dose)
        return t, [ix.fit(rs, dose, k)[1] for k in SHIFTS], n

    gfc = panelnull.Episode("2008-09 (all four)", PANEL, mi(2008, 1), mi(2009, 12))
    say()
    say("13. Diagnostic block (descriptive):")
    say()
    for s in panelnull.diagnostic_block(
        grows, dose, SHIFTS, cell, w47.window, (panelnull.JAPAN_1990_98, gfc)
    ):
        say(s)
    _write(lines)


def _write(lines: Sequence[str], dry: bool = False) -> None:  # pragma: no cover - output
    name = "par-carry-dry.md" if dry else "par-carry.md"
    out = RESULTS / name
    out.write_text(
        "# R76 `curve-carry` on the par countries: run output\n\n"
        "Lane par-carry-1, card `research/cards/par-carry-1.md`; produced by "
        f"`research/lib/parcarry1.py` ({'dry run' if dry else 'the one real run'}). "
        "Statistics only, no levels.\n\n" + "\n".join(lines) + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
