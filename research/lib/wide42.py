"""Lane wide-42, gate W69 `debt-breadth` (card pushed before any number: cards/wide-42.md).

Do government bonds earn more over bills after years in which many sovereigns carry public debt
that is high against their own past? Dose: B(t) = share of 16 JST countries whose `debtgdp` of
year t is >= the 2/3 quantile of its own earlier observed values (at least 10; unbridged). Debt
and GDP of year t are used from mid t+1, so the outcome is the mean equal-weight JST world
government-bond-minus-bill log return over years t+2..t+4. Predicted b > 0 (ranks on t, most
positive first). Gate dose years 1880-1934; R69 1950-2016 only if W69 passes.

    DRY=1 uv run python -I research/lib/wide42.py   # counts, acf, rho_k, screen, regime lines
    uv run python -I research/lib/wide42.py         # real run -> results/debt-breadth.md

Writes statistics only (JST R6 is CC BY-NC-SA 4.0).
"""

from __future__ import annotations

import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import wide36 as w36  # noqa: E402
import wide38 as w38  # noqa: E402
import wide41 as w41  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

COUNTRIES = ("AUS", "BEL", "CAN", "CHE", "DEU", "DNK", "ESP", "FRA", "GBR", "ITA", "JPN", "NLD",
             "NOR", "PRT", "SWE", "USA")  # fmt: skip
EARLY = ("AUS", "BEL", "CAN", "GBR", "ITA", "NLD", "PRT", "SWE", "USA")  # debtgdp from 1870
VARS = ["debtgdp", "rgdpmad", "bond_tr", "bill_rate", "ltrate", "stir", "cpi"]
QUANT = 2 / 3
MIN_HIST = 10
ROLL = 30  # shown cell 5: flag against the past 30 observed years only
MIN_COUNTRIES = 8
HORIZON = 2
WINDOW = 3  # outcome years t+2 .. t+4
LAGS = 3
GATE = (1880, 1934)
REP = (1950, 2016)
SHIFTS = tuple(range(3, 43))
N_SURR = 40
SEED = 4269
ACF_LINE = 0.8
SIGN = 1
CRASH = (1929, 1932)
SCREEN_PERIODS = ((1871, 1913), (1914, 1949), (1950, 1984), (1985, 2020))

Series = dict[int, float]
Panel = dict[str, Series]


# --- dose ---


def level_flags(
    x: Mapping[int, float],
    q: float = QUANT,
    min_hist: int = MIN_HIST,
    window: int | None = None,
) -> Series:
    """f(t) = 1 if x(t) >= the q quantile of the earlier observed x(s), s < t (the last `window`
    of them if given; at least `min_hist`), else 0. Missing years get no flag (no bridging)."""
    out: Series = {}
    hist: list[float] = []
    for y in sorted(x):
        past = hist if window is None else hist[-window:]
        if len(past) >= min_hist:
            out[y] = 1.0 if x[y] >= float(np.quantile(past, q)) else 0.0
        hist.append(x[y])
    return out


def change_k(x: Mapping[int, float], k: int = 5) -> Series:
    return {y: x[y] - x[y - k] for y in x if y - k in x}


def build_dose(
    levels: Mapping[str, Mapping[int, float]],
    countries: Sequence[str] = COUNTRIES,
    form: Callable[[Mapping[int, float]], Series] = dict,
    window: int | None = None,
    min_n: int = MIN_COUNTRIES,
) -> tuple[Series, Series]:
    """(B(t), number of countries with a flag)."""
    flags = [level_flags(form(levels[c]), window=window) for c in countries if c in levels]
    return w41.breadth(flags, min_n)


# --- outcome side ---


def market_mean(
    p: Mapping[str, Mapping[int, float]],
    keep: Mapping[str, frozenset[int]],
    markets: Sequence[str],
    min_n: int = MIN_COUNTRIES,
) -> Series:
    """Equal-weight mean of p over `markets` not dropped that year (at least `min_n`)."""
    by: dict[int, list[float]] = {}
    for iso in markets:
        for y, v in p.get(iso, {}).items():
            if not math.isnan(v) and y not in keep.get(iso, frozenset()):
                by.setdefault(y, []).append(v)
    return {y: float(np.mean(v)) for y, v in sorted(by.items()) if len(v) >= min_n}


def spread_panel(lt: Mapping[str, Mapping[int, float]],
                 st: Mapping[str, Mapping[int, float]]) -> Panel:  # fmt: skip
    return {c: {y: v - st[c][y] for y, v in lt[c].items() if y in st[c]} for c in lt if c in st}


def lead1(s: Mapping[int, float]) -> Series:
    """Index a series of year t+1 by t (a control known by the start of t+2)."""
    return {y - 1: v for y, v in s.items()}


def echo(dose: Mapping[int, float], rows: Sequence[int], k: int) -> float:
    """rho_k = corr(B(t), B(t+k)) over the rows with both defined."""
    a = [(dose[t], dose[t + k]) for t in rows if t in dose and t + k in dose]
    if len(a) < 3:
        return math.nan
    x = np.array(a)
    return float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])


def passes(b: float, t: float, ranks: Sequence[int]) -> bool:
    return b > 0 and t >= 2 and all(r <= 2 for r in ranks)


def regime_line(gid: str, years: Sequence[int], dose: Mapping[int, float],
                out: Mapping[int, float], cut: date | None = None,
                min_side: int = 24) -> str:  # fmt: skip
    import gatenull6

    rows = [t for t in years if t in dose and t + HORIZON in out]
    kw = {} if cut is None else {"cut": cut}
    rf = gatenull6.regime_flag(
        [date(t + HORIZON, 1, 1) for t in rows],
        [dose[t] for t in rows],
        [out[t + HORIZON] for t in rows],
        SIGN,
        min_side=min_side,
        **kw,
    )
    line = gatenull6.dry_run_line(gid, rf, SIGN)
    if cut is not None:
        line = line.replace(str(gatenull6.CUT), str(cut)).replace("post-2008", f"from-{cut.year}")
        line = line.replace("needs 24", f"needs {min_side}")
    return line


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
            s = ss.screen(lev, "price", annual=True)
            cls, fl = ss.classify(s)
            cells.append(f"{cls} ({' '.join(fl) or '-'}; acf1 {s.acf1.rho:+.2f})")
            if cls == "smoothed" and b < 1950:
                smoothed.add(c)
        lines.append(f"| {c} | " + " | ".join(cells) + " |")
    return lines, smoothed


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2
    import jstgates1 as jg

    jst = load()
    debt = {c: jst["debtgdp"][c] for c in COUNTRIES}
    dose, ncty = build_dose(debt)
    span = list(range(GATE[0], GATE[1] + 1))
    assert all(y in dose for y in span), f"dose not contiguous on the gate span: first {min(dose)}"

    drop = {
        iso: frozenset(
            y for y in jst["bond_tr"][iso]
            if jg.dropped(iso, y, jg.hyper_years(jst["cpi"].get(iso, {})))
        )
        for iso in jst["bond_tr"]
    }  # fmt: skip
    markets = sorted(jst["bond_tr"])
    world = w36.world_mean(jst["bond_tr"], jst["bill_rate"], drop)
    y3 = w41.window_mean(world)
    gs = {c: w36.growth(jst["rgdpmad"][c]) for c in w38.COUNTRIES}
    gbar = {y: float(np.mean([gs[c][y] for c in w38.COUNTRIES]))
            for y in gs["USA"] if all(y in gs[c] for c in w38.COUNTRIES)}  # fmt: skip
    ctrl = w41.controls(world, gbar)
    spr = market_mean(spread_panel(jst["ltrate"], jst["stir"]), drop, markets)
    infl = market_mean({c: w36.growth(jst["cpi"][c]) for c in markets if c in jst["cpi"]},
                       drop, markets)  # fmt: skip
    years = span
    rows = [t for t in years if t + HORIZON in y3 and all(t in c for c in ctrl) and t in dose]
    a1 = w36.acf1(dose, span)
    dv = np.array([dose[y] for y in span])
    sd = float(dv.std(ddof=1))
    iaaft_gates = a1 >= ACF_LINE
    lines, smoothed = screen_table(debt)
    nrow_k = [w41.fit_forward(years, dose, y3, ctrl, k)[2] for k in SHIFTS]
    rho_k = [echo(dose, rows, k) for k in SHIFTS]
    pre = [r for r in rows if r < 1914]
    post = [r for r in rows if r > 1914]

    head = [
        "# W69 `debt-breadth` result (wide-42)",
        "",
        "Card: `research/cards/wide-42.md`. Code: `research/lib/wide42.py`. JST R6 (CC BY-NC-SA",
        "4.0): statistics only.",
        "",
        "## Smoothing screen (`smoothscreen1` on annual debtgdp levels, unbridged: missing years "
        "stay NaN)",
        "",
        *lines,
        "",
        f"Countries `smoothed` in 1871-1913 or 1914-1949: {', '.join(sorted(smoothed)) or 'none'}.",
        "",
        "## Dry run (counts only)",
        "",
        f"- Gate rows {len(rows)} (dose years {GATE[0]}-{GATE[1]}): {pre[0]}-{pre[-1]} "
        f"({len(pre)}) and {post[0]}-{post[-1]} ({len(post)}).",
        f"- Countries with a flag per gate dose year: min {min(ncty[y] for y in span):.0f}, max "
        f"{max(ncty[y] for y in span):.0f}; first dose year {min(dose)}, last {max(dose)}.",
        "- Bridged years used: 0.",
        f"- B on {GATE[0]}-{GATE[1]}: mean {dv.mean():.3f}, SD {sd:.3f}, lag-1 acf {a1:.2f} "
        f"({'>=' if iaaft_gates else '<'} {ACF_LINE}: IAAFT "
        f"{'gates' if iaaft_gates else 'shown only'}); "
        f"|end - start| / SD {abs(dv[-1] - dv[0]) / sd:.2f}; mean on pre-war gate rows "
        f"{np.mean([dose[r] for r in pre]):.3f}, interwar {np.mean([dose[r] for r in post]):.3f}.",
        f"- Shifted placebo rows (k {SHIFTS[0]}-{SHIFTS[-1]}): min {min(nrow_k)}, max "
        f"{max(nrow_k)}.",
        "- Echo rho_k = corr(B(t), B(t+k)) on the gate rows: "
        + ", ".join(f"{k}:{r:+.2f}" for k, r in zip(SHIFTS, rho_k, strict=True))
        + ".",
        f"- {regime_line('W69', rows, dose, y3)}",
        f"- Descriptive, cut 1914: {regime_line('W69', rows, dose, y3, date(1914, 1, 1), 12)}",
    ]
    if DRY:
        print("\n".join(head))
        return

    b, t, n = w41.fit_forward(years, dose, y3, ctrl)
    ts_shift = [w41.fit_forward(years, dose, y3, ctrl, k)[1] for k in SHIFTS]
    gate_dose = {y: dose[y] for y in span}
    sur = gatenull2.surrogate_doses(gate_dose, "iaaft", N_SURR, SEED)
    ts_surr = [w41.fit_forward(years, s, y3, ctrl)[1] for s in sur]
    sur_p = gatenull2.surrogate_doses(gate_dose, "phase", N_SURR, SEED)
    ts_phase = [w41.fit_forward(years, s, y3, ctrl)[1] for s in sur_p]
    r_shift = w36.pos_rank(t, ts_shift)
    r_surr = w36.pos_rank(t, ts_surr)
    r_phase = w36.pos_rank(t, ts_phase)
    ok = passes(b, t, [r_shift, r_surr] if iaaft_gates else [r_shift])

    cells: list[str] = ["| Cell | b | t | Rows |", "|---|---:|---:|---:|"]

    def cell(label: str, d: Mapping[int, float] = dose, out: Mapping[int, float] = y3,
             cs: Sequence[Mapping[int, float]] | None = None, yrs: Sequence[int] = years,
             lags: int = LAGS) -> None:  # fmt: skip
        bb, tt, nn = w36.fit(yrs, d, out, ctrl if cs is None else cs, h=HORIZON, lags=lags)
        cells.append(f"| {label} | {bb:+.3f} | {tt:+.2f} | {nn} |")

    cells.append(f"| **Gate** | **{b:+.3f}** | **{t:+.2f}** | **{n}** |")
    cell("1. With the mean term spread (ltrate - stir) of t+1 as a control", cs=[*ctrl, lead1(spr)])
    cell("2. No controls", cs=[])
    cell("3. One-year outcome Y(t+2) (NW 2)", out=world, lags=2)
    d4, _ = build_dose(debt, form=change_k)
    cell("4. Dose: breadth of the 5-year change of debtgdp in its own top tercile", d=d4)
    d5, _ = build_dose(debt, window=ROLL)
    cell(f"5. Dose: flag against the past {ROLL} observed years only", d=d5)
    d6, _ = build_dose(debt, EARLY, min_n=7)
    cell(f"6. Dose: the {len(EARLY)} countries with debtgdp from 1870 only", d=d6)
    cell("7a. Pre-war dose years 1880-1909", yrs=list(range(1880, 1910)))
    cell("7b. Interwar dose years 1919-1934", yrs=list(range(1919, 1935)))
    cell("8. With world inflation of t+1 as a control", cs=[*ctrl, lead1(infl)])
    if smoothed:
        rest = [c for c in COUNTRIES if c not in smoothed]
        ds, _ = build_dose(debt, rest, min_n=min(MIN_COUNTRIES, len(rest)))
        cell(f"9. Without pre-1950 screen-smoothed countries ({len(rest)} left)", d=ds)
    cyrs = [y for y in span if y + 1 in spr]
    cc = float(np.corrcoef([dose[y] for y in cyrs], [spr[y + 1] for y in cyrs])[0, 1])

    rep_line = (
        "R69 not run (W69 did not pass): no dose year after 1934 was fitted; the forward "
        "placebos' outcomes reach 1980 and rho_k read B to 1976 (carded)."
    )
    if ok:
        ryears = list(range(REP[0], REP[1] + 1))
        rb, rt, rn = w36.fit(ryears, dose, y3, ctrl, h=HORIZON, lags=LAGS)
        rts = [w36.fit(ryears, dose, y3, ctrl, h=HORIZON, shift=k, lags=LAGS)[1] for k in SHIFTS]
        rdose = {y: dose[y] for y in ryears}
        ra1 = w36.acf1(dose, ryears)
        rsur = gatenull2.surrogate_doses(rdose, "iaaft", N_SURR, SEED)
        rtsu = [w36.fit(ryears, s, y3, ctrl, h=HORIZON, lags=LAGS)[1] for s in rsur]
        rr1, rr2 = w36.pos_rank(rt, rts), w36.pos_rank(rt, rtsu)
        rok = passes(rb, rt, [rr1, rr2] if ra1 >= ACF_LINE else [rr1])
        rep_line = (f"R69: b {rb:+.3f}, t {rt:+.2f}, {rn} rows; rank {rr1} of 41 earlier-dose "
                    f"calendars, {rr2} of 41 IAAFT (acf1 {ra1:.2f}, IAAFT "
                    f"{'gates' if ra1 >= ACF_LINE else 'shown'}): {'PASS' if rok else 'FAIL'}. "
                    f"Shifted null: {w36.null_line(rts)}. "
                    f"{regime_line('R69', ryears, dose, y3)}")  # fmt: skip

    fam = "both gating" if iaaft_gates else "shifted gating, IAAFT shown (acf rule)"
    body = [
        "",
        "## Result",
        "",
        f"- **Gate: b {b:+.3f} log points a year per unit of B ({b * sd * 100:+.2f}% a year per "
        f"SD of {sd:.3f}), NW t {t:+.2f}, {n} rows; rank of t {r_shift} of 41 outcome-forward "
        f"earlier-dose calendars and {r_surr} of 41 IAAFT surrogates ({fam}): "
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
        f"- 10. Channel check (dose years {cyrs[0]}-{cyrs[-1]}): corr(B(t), mean term spread of "
        f"t+1) {cc:+.2f}.",
    ]
    text = "\n".join(head + body) + "\n"
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "debt-breadth.md").write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main()
