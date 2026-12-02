"""Lane wide-43, gate W71 `contraction-prevalence` (card pushed before any number:
cards/wide-43.md).

Does world equity earn more over bills after years in which many economies have rising
unemployment (a widespread bad time, W38's countercyclical premium)? Dose: B(t) = share of 16 JST
countries whose `unemp` of year t is strictly above that of t-1 (unbridged; at least 8 flags).
Unemployment of year t is used from mid t+1, so the outcome is the mean equal-weight JST world
equity-over-bill log return over years t+2..t+4. Predicted b > 0 (ranks on t, most positive
first). Gate dose years 1951-2016; R71 1905-1934 only if W71 passes.

    DRY=1 uv run python -I research/lib/wide43.py   # counts, acf, rho_k, screen, regime lines
    uv run python -I research/lib/wide43.py         # real run -> results/contraction-prevalence.md

Writes statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Mapping, Sequence
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import wide36 as w36  # noqa: E402
import wide38 as w38  # noqa: E402
import wide41 as w41  # noqa: E402
import wide42 as w42  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

COUNTRIES = ("AUS", "BEL", "CAN", "CHE", "DEU", "DNK", "ESP", "FIN", "FRA", "GBR", "ITA", "JPN",
             "NLD", "NOR", "SWE", "USA")  # fmt: skip
ALL18 = (*COUNTRIES, "IRL", "PRT")
VARS = ["unemp", "rgdpmad", "eq_tr", "bill_rate", "eq_dp", "cpi"]
MIN_COUNTRIES = 8
HORIZON = 2
LAGS = 3
GATE = (1951, 2016)
REP = (1905, 1934)
HALVES = ((1951, 1983), (1984, 2016))
SHIFTS = tuple(range(3, 43))
N_SURR = 40
SEED = 4371
ACF_LINE = 0.8
SIGN = 1
ERA_CUT = date(1974, 1, 1)
SCREEN_PERIODS = ((1871, 1913), (1914, 1949), (1950, 1984), (1985, 2020))

Series = dict[int, float]
Panel = dict[str, Series]


# --- dose ---


def rising_flags(x: Mapping[int, float]) -> Series:
    """f(t) = 1 if x(t) > x(t-1), else 0; undefined if either year is missing (no bridging)."""
    return {y: 1.0 if x[y] > x[y - 1] else 0.0 for y in sorted(x) if y - 1 in x}


def mean_change(levels: Mapping[str, Mapping[int, float]], countries: Sequence[str],
                min_n: int = MIN_COUNTRIES) -> Series:  # fmt: skip
    """Cross-country mean of x(t) - x(t-1) over countries with both years (at least min_n)."""
    by: dict[int, list[float]] = {}
    for c in countries:
        x = levels.get(c, {})
        for y in x:
            if y - 1 in x:
                by.setdefault(y, []).append(x[y] - x[y - 1])
    return {y: float(np.mean(v)) for y, v in sorted(by.items()) if len(v) >= min_n}


def build_dose(
    levels: Mapping[str, Mapping[int, float]],
    countries: Sequence[str] = COUNTRIES,
    min_n: int = MIN_COUNTRIES,
) -> tuple[Series, Series]:
    """(B(t), number of countries with a flag)."""
    return w41.breadth([rising_flags(levels[c]) for c in countries if c in levels], min_n)


def echo_back(dose: Mapping[int, float], rows: Sequence[int], k: int) -> float:
    """rho_k = corr(B(t), B(t-k)) over the rows with both defined (the earlier-dose echo)."""
    a = [(dose[t], dose[t - k]) for t in rows if t in dose and t - k in dose]
    if len(a) < 3:
        return math.nan
    x = np.array(a)
    return float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])


def passes(b: float, t: float, ranks: Sequence[int]) -> bool:
    return b > 0 and t >= 2 and all(r <= 2 for r in ranks)


def era_means(rows: Sequence[int], dose: Mapping[int, float], out: Mapping[int, float],
              cut: date = ERA_CUT) -> str:  # fmt: skip
    """Descriptive: means of B(t) and y(t) on rows whose first outcome year is before / from cut."""
    pre = [t for t in rows if t + HORIZON < cut.year]
    post = [t for t in rows if t + HORIZON >= cut.year]

    def m(rs: Sequence[int], s: Mapping[int, float], h: int) -> float:
        return float(np.mean([s[t + h] for t in rs]))

    return (
        f"rows before {cut.year} {len(pre)} (B {m(pre, dose, 0):.3f}, "
        f"y {m(pre, out, HORIZON):+.4f}), from {cut.year} {len(post)} "
        f"(B {m(post, dose, 0):.3f}, y {m(post, out, HORIZON):+.4f})"
    )


# --- main ---


def load() -> dict[str, Panel]:  # pragma: no cover - needs the cache
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    p = lmb.root() / "jst" / "JSTdatasetR6.xlsx"
    j = lm.parse_jst(lx.xlsx_rows(p, "Sheet1"), VARS)
    return {
        v: {iso: {d.year: x for d, x in ser if x == x} for iso, ser in j[v].items()} for v in VARS
    }


def screen_table(levels: Panel) -> tuple[list[str], set[str]]:  # pragma: no cover - needs the cache
    import smoothscreen1 as ss

    lines = ["| Country | " + " | ".join(f"{a}-{b}" for a, b in SCREEN_PERIODS) + " |",
             "|---|" + "---|" * len(SCREEN_PERIODS)]  # fmt: skip
    smoothed: set[str] = set()
    for c in COUNTRIES:
        cells = []
        for a, b in SCREEN_PERIODS:
            lev = np.array([levels[c].get(y, math.nan) for y in range(a - 1, b + 1)])
            if np.isfinite(lev).sum() < 8:
                cells.append("-")
                continue
            s = ss.screen(lev, "yield", annual=True)
            cls, fl = ss.classify(s)
            cells.append(f"{cls} ({' '.join(fl) or '-'}; acf1 {s.acf1.rho:+.2f})")
            if cls == "smoothed" and a >= 1950:
                smoothed.add(c)
        lines.append(f"| {c} | " + " | ".join(cells) + " |")
    return lines, smoothed


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2
    import jstgates1 as jg

    jst = load()
    un = {c: jst["unemp"][c] for c in ALL18}
    dose, ncty = build_dose(un)
    span = list(range(GATE[0], GATE[1] + 1))
    assert all(y in dose for y in span), "dose not contiguous on the gate span"

    drop = {
        iso: frozenset(
            y for y in jst["eq_tr"][iso]
            if jg.dropped(iso, y, jg.hyper_years(jst["cpi"].get(iso, {})))
        )
        for iso in jst["eq_tr"]
    }  # fmt: skip
    markets = sorted(jst["eq_tr"])
    world = w36.world_mean(jst["eq_tr"], jst["bill_rate"], drop)
    y3 = w41.window_mean(world)
    gs = {c: w36.growth(jst["rgdpmad"][c]) for c in w38.COUNTRIES}
    gbar = {y: float(np.mean([gs[c][y] for c in w38.COUNTRIES]))
            for y in gs["USA"] if all(y in gs[c] for c in w38.COUNTRIES)}  # fmt: skip
    ctrl = w41.controls(world, gbar)
    dp = w42.market_mean(jst["eq_dp"], drop, markets)
    years = span
    rows = [t for t in years if t + HORIZON in y3 and all(t in c for c in ctrl) and t in dose]
    a1 = w36.acf1(dose, span)
    dv = np.array([dose[y] for y in span])
    sd = float(dv.std(ddof=1))
    iaaft_gates = a1 >= ACF_LINE
    lines, smoothed = screen_table(un)
    nrow_k = [w36.fit(years, dose, y3, ctrl, h=HORIZON, shift=k, lags=LAGS)[2] for k in SHIFTS]
    rho_k = [echo_back(dose, rows, k) for k in SHIFTS]
    first_def = min(y for y in dose if all(z in dose for z in range(y, GATE[0])))

    head = [
        "# W71 `contraction-prevalence` result (wide-43)",
        "",
        "Card: `research/cards/wide-43.md`. Code: `research/lib/wide43.py`. JST R6 (CC BY-NC-SA",
        "4.0): statistics only.",
        "",
        "## Smoothing screen (`smoothscreen1` on annual first differences of `unemp`, unbridged: "
        "missing years stay NaN; '-' = fewer than 8 years)",
        "",
        *lines,
        "",
        f"Countries `smoothed` in 1950-1984 or 1985-2020: {', '.join(sorted(smoothed)) or 'none'}.",
        "",
        "## Dry run (counts only)",
        "",
        f"- Gate rows {len(rows)} (dose years {rows[0]}-{rows[-1]}).",
        f"- Countries with a flag per gate dose year: min {min(ncty[y] for y in span):.0f}, max "
        f"{max(ncty[y] for y in span):.0f}; B defined without a gap from {first_def} "
        f"(first dose year {min(dose)}).",
        "- Bridged years used: 0.",
        f"- B on {GATE[0]}-{GATE[1]}: mean {dv.mean():.3f}, SD {sd:.3f}, lag-1 acf {a1:.2f} "
        f"({'>=' if iaaft_gates else '<'} {ACF_LINE}: IAAFT "
        f"{'gates' if iaaft_gates else 'shown only'}); |end - start| / SD "
        f"{abs(dv[-1] - dv[0]) / sd:.2f}.",
        f"- Shifted placebo rows (k {SHIFTS[0]}-{SHIFTS[-1]}): min {min(nrow_k)}, max "
        f"{max(nrow_k)}.",
        "- Echo rho_k = corr(B(t), B(t-k)) on the gate rows: "
        + ", ".join(f"{k}:{r:+.2f}" for k, r in zip(SHIFTS, rho_k, strict=True))
        + ".",
        f"- {w42.regime_line('W71', rows, dose, y3)}",
        f"- Era line (descriptive, cut {ERA_CUT}): "
        f"{w42.regime_line('W71', rows, dose, y3, ERA_CUT, 12)}",
        f"- Era means (descriptive): {era_means(rows, dose, y3)}.",
    ]
    if DRY:
        print("\n".join(head))
        return

    b, t, n = w36.fit(years, dose, y3, ctrl, h=HORIZON, lags=LAGS)
    ts_shift = [w36.fit(years, dose, y3, ctrl, h=HORIZON, shift=k, lags=LAGS)[1] for k in SHIFTS]
    gate_dose = {y: dose[y] for y in span}
    sur = gatenull2.surrogate_doses(gate_dose, "iaaft", N_SURR, SEED)
    ts_surr = [w36.fit(years, s, y3, ctrl, h=HORIZON, lags=LAGS)[1] for s in sur]
    sur_p = gatenull2.surrogate_doses(gate_dose, "phase", N_SURR, SEED)
    ts_phase = [w36.fit(years, s, y3, ctrl, h=HORIZON, lags=LAGS)[1] for s in sur_p]
    r_shift = w36.pos_rank(t, ts_shift)
    r_surr = w36.pos_rank(t, ts_surr)
    r_phase = w36.pos_rank(t, ts_phase)
    ok = passes(b, t, [r_shift, r_surr] if iaaft_gates else [r_shift])

    cells: list[str] = ["| Cell | b | t | Rows |", "|---|---:|---:|---:|"]

    def cell(label: str, d: Mapping[int, float] = dose, out: Mapping[int, float] = y3,
             cs: Sequence[Mapping[int, float]] | None = None, yrs: Sequence[int] = years,
             lags: int = LAGS, h: int = HORIZON) -> None:  # fmt: skip
        bb, tt, nn = w36.fit(yrs, d, out, ctrl if cs is None else cs, h=h, lags=lags)
        cells.append(f"| {label} | {bb:+.3f} | {tt:+.2f} | {nn} |")

    cells.append(f"| **Gate** | **{b:+.3f}** | **{t:+.2f}** | **{n}** |")
    cell("1. With the mean eq_dp of t+1 as a control", cs=[*ctrl, w42.lead1(dp)])
    cell("2. No controls", cs=[])
    cell("3. One-year outcome Y(t+2) (NW 2)", out=world, lags=2)
    # Controls one year earlier than the gate's: Y(t), Y(t-1), gbar(t) (Y(t+1) is the outcome).
    ctrl1 = [dict(world), {s + 1: v for s, v in world.items()}, dict(gbar)]
    cell("4. One-year outcome Y(t+1), controls Y(t), Y(t-1), gbar(t) (NW 2; 1-2 months of "
         "look-ahead in the dose and gbar, see card)",
         out=world, cs=ctrl1, lags=2, h=1)  # fmt: skip
    cell("5. Dose: cross-country mean change of unemp (pp), same 16", d=mean_change(un, COUNTRIES))
    d6, _ = build_dose(un, ALL18)
    cell("6. Dose: all 18 countries (PRT, IRL join)", d=d6)
    cell("7. Without the gbar control", cs=ctrl[:2])
    for lo, hi in HALVES:
        cell(f"8. Dose years {lo}-{hi}", yrs=list(range(lo, hi + 1)))
    if smoothed:
        rest = [c for c in COUNTRIES if c not in smoothed]
        ds, _ = build_dose(un, rest, min_n=min(MIN_COUNTRIES, len(rest)))
        cell(f"9. Without post-1950 screen-smoothed countries ({len(rest)} left)", d=ds)
    cyrs = [y for y in span if y in gbar]
    cc = float(np.corrcoef([dose[y] for y in cyrs], [gbar[y] for y in cyrs])[0, 1])

    rep_line = (
        "R71 not run (W71 did not pass): no b or t on dose years 1905-1934 was computed (carded)."
    )
    if ok:
        d18, _ = build_dose(un, ALL18)
        rspan = list(range(REP[0], REP[1] + 1))
        assert all(y in d18 for y in rspan), "R71 dose not contiguous"
        rb, rt, rn = w41.fit_forward(rspan, d18, y3, ctrl)
        rts = [w41.fit_forward(rspan, d18, y3, ctrl, k)[1] for k in SHIFTS]
        rdose = {y: d18[y] for y in rspan}
        ra1 = w36.acf1(d18, rspan)
        rsur = gatenull2.surrogate_doses(rdose, "iaaft", N_SURR, SEED)
        rtsu = [w41.fit_forward(rspan, s, y3, ctrl)[1] for s in rsur]
        rr1, rr2 = w36.pos_rank(rt, rts), w36.pos_rank(rt, rtsu)
        rok = passes(rb, rt, [rr1, rr2] if ra1 >= ACF_LINE else [rr1])
        rep_line = (f"R71: b {rb:+.3f}, t {rt:+.2f}, {rn} rows; rank {rr1} of 41 outcome-forward "
                    f"calendars, {rr2} of 41 IAAFT (acf1 {ra1:.2f}, IAAFT "
                    f"{'gates' if ra1 >= ACF_LINE else 'shown'}): {'PASS' if rok else 'FAIL'}. "
                    f"Shifted null: {w36.null_line(rts)}.")  # fmt: skip

    fam = "both gating" if iaaft_gates else "shifted gating, IAAFT shown (acf rule)"
    body = [
        "",
        "## Result",
        "",
        f"- **Gate: b {b:+.3f} log points a year per unit of B ({b * sd * 100:+.2f}% a year per "
        f"SD of {sd:.3f}), NW t {t:+.2f}, {n} rows; rank of t {r_shift} of 41 earlier-dose "
        f"calendars and {r_surr} of 41 IAAFT surrogates ({fam}): "
        f"{'PASS (kill-only)' if ok else 'FAIL'}.**",
        f"- Shown: rank among 40 phase surrogates {r_phase} of 41.",
        f"- Shifted null: {w36.null_line(ts_shift)}.",
        f"- IAAFT null: {w36.null_line(ts_surr)}.",
        f"- Phase null: {w36.null_line(ts_phase)}.",
        "- Shifted t by k (rows): "
        + ", ".join(f"{k}:{v:+.2f} ({m})" for k, v, m in zip(SHIFTS, ts_shift, nrow_k, strict=True))
        + ".",
        f"- {rep_line}",
        "",
        "## Shown cells (not gating)",
        "",
        *cells,
        "",
        f"- 10. Channel check (dose years {cyrs[0]}-{cyrs[-1]}): corr(B(t), gbar(t)) {cc:+.2f}.",
    ]
    text = "\n".join(head + body) + "\n"
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "contraction-prevalence.md").write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main()
