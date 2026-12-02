"""Lane zc-curve-1, gate W70 `inflation-uncertainty-curve` (card pushed before any number:
research/cards/zc-curve-1.md; counted under W24's mechanism).

Does a country's duration-neutral 5y-10y curve trade (long 10y, short h x 5y, cash at the
3-month rate) earn more, relative to the other countries' same trade, in the twelve months after
its monthly inflation has been harder to forecast than theirs? Dose: W66's (`wide39`), unchanged.
Outcome window, controls, rows, fit and placebo families: W63/W66's `inflmemxc1`, unchanged.
Predicted b > 0 (ranks on t).

    DRY=1 uv run python -I research/lib/zccurve1gate.py   # counts, acf, data checks
    uv run python -I research/lib/zccurve1gate.py         # the one real run -> results/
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
import wide39 as w39  # noqa: E402
import zccurve1 as zc  # noqa: E402
from wide27 import ym  # noqa: E402
from wide30 import detrend  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

GATE = ix.GATE
WITH_US = ix.WITH_US
ROWS = ix.ROWS
RET_LAST = ix.RET_LAST
SEED = 7070
SEED_SP = 7072
N_SP = 1000
TWO_Y = ("CA", "CH", "GB", "JP", "SE")  # card: countries with a 2-year rate over the rows

Panel = dict[str, dict[int, float]]


def trade_panel(
    curves: Mapping[str, tuple[str, zc.Curve]],
    sr: Mapping[str, Mapping[int, float]],
    markets: Sequence[str],
    long_n: float = 10.0,
    short_n: float = 5.0,
    last: int = RET_LAST,
) -> Panel:
    """Monthly duration-neutral trade excess (%) per market, months up to `last`."""
    out: Panel = {}
    for c in markets:
        kind, cv = curves[c]
        t = zc.trade(cv, kind, long_n, short_n, sr.get(c, {}))
        out[c] = {m: v for m, v in t.items() if m <= last}
    return out


def unhedged10(
    kind: str, cv: zc.Curve, sr: Mapping[int, float], last: int = RET_LAST
) -> dict[int, float]:
    """Monthly local 10-year excess (%) from the curve (data check against W66's rebuild)."""
    out: dict[int, float] = {}
    for m in sorted(cv):
        a, b = cv.get(m - 1), cv[m]
        if a is None or m > last or m - 1 not in sr or 10.0 not in a or 10.0 not in b:
            continue
        if kind == "zero":
            r = zc.zero_return(a[10.0], b.get(10.0 - zc.ONE, b[10.0]), 10.0)
        else:
            r = zc.lx.bond_step(a[10.0], b[10.0], 10.0, zc.ONE)
        out[m] = 100.0 * (r - sr[m - 1] / 1200.0)
    return out


def corr_on(a: Mapping[int, float], b: Mapping[int, float]) -> tuple[float, int]:
    ks = sorted(set(a) & set(b))
    if len(ks) < 3:
        return math.nan, len(ks)
    x = np.array([a[k] for k in ks])
    y = np.array([b[k] for k in ks])
    return float(np.corrcoef(x, y)[0, 1]), len(ks)


def main() -> None:  # pragma: no cover - needs the cache
    import hhcredit1
    import panelnull

    cpi, ex, _ly, sr = ix.load()
    curves = {c: zc.curve(c) for c in WITH_US}
    unc = {c: w39.country_unc(cpi[c]) for c in WITH_US}
    own = {c: detrend(unc[c]) for c in WITH_US}
    dose = ix.demean(own, GATE)
    loc = trade_panel(curves, sr, WITH_US)
    rel = ix.relative(loc, GATE)
    grows = ix.rows_for(rel, dose, *ROWS)
    lines: list[str] = []

    def say(s: str = "") -> None:
        print(s)
        lines.append(s)

    def sp(s: Mapping[int, float]) -> str:
        return f"{ym(min(s))} .. {ym(max(s))}" if s else "-"

    say("## Dry run (counts and data checks; no dose-outcome number)")
    say()
    say("| Country | curve kind | trade months | gate rows | corr(curve 10y excess, W66 excess) |")
    say("|---|---|---|---:|---:|")
    for c in WITH_US:
        kind, cv = curves[c]
        nr = sum(1 for r in grows if r[0] == c)
        rho, n = corr_on(unhedged10(kind, cv, sr[c]), ex[c])
        say(f"| {c} | {kind} | {sp(loc[c])} | {nr} | {rho:.3f} ({n} months) |")
    acf = ix.pooled_acf(dose, *ROWS)
    gv = np.array([dose[r[0]][r[1]] for r in grows])
    yv = np.array([r[2] for r in grows])
    w66rel = ix.relative(ex, GATE)
    w66rows = {(r[0], r[1]): r[2] for r in ix.rows_for(w66rel, dose, *ROWS)}
    common = [(r[2], w66rows[(r[0], r[1])]) for r in grows if (r[0], r[1]) in w66rows]
    cy = np.array(common)
    say()
    say(
        f"Gate rows {len(grows)} ({ym(min(r[1] for r in grows))} .. "
        f"{ym(max(r[1] for r in grows))}); W66 had 2,461."
    )
    say(
        f"Pooled within-country lag-1 acf of D on the gate rows {acf:.3f}: "
        f"IAAFT gates: {acf >= 0.8}. D SD {gv.std(ddof=1):.3f}."
    )
    say(
        f"Outcome y SD {yv.std(ddof=1):.2f}% (W66's y on common rows SD "
        f"{cy[:, 1].std(ddof=1):.2f}%); corr(y, W66 y) "
        f"{np.corrcoef(cy[:, 0], cy[:, 1])[0, 1]:+.3f} "
        f"on {len(cy)} common rows."
    )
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

    g, mask, cs, m0 = w39.to_grid(dose)
    spa = w39.shared_phase(np.random.default_rng(SEED_SP), g, mask, N_SP)
    ts_sp = [ix.fit(grows, w39.grid_dose(spa, mask, cs, m0, k))[1] for k in range(N_SP)]
    asp = np.abs(np.array([t for t in ts_sp if not math.isnan(t)]))

    say()
    say("## Result")
    say()
    say(
        f"**W70: b {b0:+.3f}% over twelve months per unit of D ({b0 * sd:+.3f}% per SD of "
        f"{sd:.3f}), DK t {t0:+.2f}, {n0} rows; rank of t {r_shift} of 41 earlier-dose "
        f"calendars and {r_surr} of 41 IAAFT surrogates ({'gating' if gating else 'shown'}): "
        f"{'PASS (kill-only, unreplicated)' if ok else 'FAIL'}.**"
    )
    say()
    say(
        f"Shared-phase S null of the own dose (descriptive, {len(asp)} draws, seed {SEED_SP}): "
        f"true t at percentile {w39.percentile(t0, ts_sp):.1f}; P(|t| >= 2) "
        f"{np.mean(asp >= 2):.1%}; 95% |t| {np.quantile(asp, 0.95):.2f}; mean t "
        f"{np.nanmean(ts_sp):+.2f}. (#284's S-null kill condition not merged: not applied.)"
    )
    say()
    say(f"Shifted null: {fam(ts_shift)}.")
    say(f"IAAFT null: {fam(ts_surr)}.")

    a, z = ROWS
    cells: list[tuple[str, float, float, int]] = [("Gate", b0, t0, n0)]
    cells.append(("No controls", *ix.fit(grows, dose, spec=ix.FitSpec(controls=False))))
    lvl = ix.demean({c: {m: v for m, v in unc[c].items() if m in own[c]} for c in GATE}, GATE)
    cells.append(("Level dose u(m), demeaned", *ix.fit(ix.rows_for(rel, lvl, a, z), lvl)))
    cells.append(("Rows 1991-01 .. 2007-12", *ix.fit([r for r in grows if r[1] < ix.HALF], dose)))
    cells.append(("Rows 2008-01 .. 2024-07", *ix.fit([r for r in grows if r[1] >= ix.HALF], dose)))
    cells.append(
        (
            "Without rows 2020-01 .. 2023-12",
            *ix.fit(ix.rows_for(rel, dose, a, z, drop=ix.PANDEMIC), dose),
        )
    )
    inf12 = ix.demean({c: w39.pi12(cpi[c]) for c in GATE}, GATE)
    cells.append(
        (
            "+ 12-month CPI inflation to m, demeaned",
            *ix.fit(grows, dose, spec=ix.FitSpec(extra=(inf12,))),
        )
    )
    absd = {c: own[c] for c in GATE}
    cells.append(
        (
            "Absolute: local trade, x(m) not demeaned, dummies",
            *ix.fit(ix.rows_for(loc, absd, a, z), absd),
        )
    )
    d8 = ix.demean(own, WITH_US)
    rel8 = ix.relative(loc, WITH_US)
    cells.append(("With the US (8 countries)", *ix.fit(ix.rows_for(rel8, d8, a, z), d8)))
    loc2 = trade_panel(curves, sr, TWO_Y, 10.0, 2.0)
    d2 = ix.demean(own, TWO_Y)
    rel2 = ix.relative(loc2, TWO_Y)
    cells.append(("2y-10y trade, CA CH GB JP SE", *ix.fit(ix.rows_for(rel2, d2, a, z), d2)))
    fb, ft, fn = ix.fama_macbeth(grows, dose)
    say()
    say("| Cell (% over twelve months per unit of D) | b | t | rows |")
    say("|---|---:|---:|---:|")
    for lab, b, t, n in cells:
        say(f"| {'**' + lab + '**' if lab == 'Gate' else lab} | {ix.fmt(b, t, n)} |")
    say(f"| Fama-MacBeth (monthly slopes, NW 12; n = months) | {ix.fmt(fb, ft, fn)} |")
    say()
    say(
        "Per country (single series, local trade, x(m), c12 + c36 on local trade, constant, NW 18):"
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
    say()
    say("No replication sample exists (card): a pass would stay unreplicated.")

    out = RESULTS / "inflation-uncertainty-curve.md"
    out.write_text(
        "# W70 `inflation-uncertainty-curve`: run output\n\n"
        "Lane zc-curve-1, card `research/cards/zc-curve-1.md`; produced by "
        "`research/lib/zccurve1gate.py` (the one real run). Statistics only, no levels.\n\n"
        + "\n".join(lines)
        + "\n"
    )
    print(f"wrote {out}")


if __name__ == "__main__":  # pragma: no cover
    main()
