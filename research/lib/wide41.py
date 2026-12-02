"""Lane wide-41, gate W68 `credit-boom-breadth` (card pushed before any number: cards/wide-41.md).

Do world equities do worse than government bonds after years in which many countries are in a
credit boom at once? Dose: B(t) = share of 12 JST countries whose one-sided HP credit-to-GDP gap
(ln tloans/gdp, lambda 1562.5, contiguous unbridged run ending at t) is in the top tercile of its
own earlier gaps. Credit and GDP of year t are used from mid t+1, so the outcome is the mean
equal-weight JST world equity-minus-government-bond log return over years t+2..t+4. Predicted
b < 0 (ranks on t, most negative first). Gate dose years 1889-1934; R68 1950-2016 only if W68
passes.

    DRY=1 uv run python -I research/lib/wide41.py   # counts, acf, screen, regime lines only
    uv run python -I research/lib/wide41.py         # real run -> results/credit-boom-breadth.md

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
from scipy.linalg import solve_banded

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import wide36 as w36  # noqa: E402
import wide38 as w38  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

COUNTRIES = w38.COUNTRIES
VARS = ["tloans", "gdp", "rgdpmad", "eq_tr", "bond_tr", "bill_rate", "eq_dp", "crisisJST", "cpi"]
LAMBDA = 400_000 / 4**4  # Basel's quarterly lambda scaled to annual (Ravn-Uhlig): 1562.5
MIN_RUN = 10  # years in the contiguous run behind a gap
MIN_HIST = 10  # earlier gaps behind a flag
QUANT = 2 / 3
MIN_COUNTRIES = 8
HORIZON = 2
WINDOW = 3  # outcome years t+2 .. t+4
LAGS = 3
GATE = (1889, 1934)
REP = (1950, 2016)
SHIFTS = tuple(range(3, 43))
N_SURR = 40
SEED = 4168
ACF_LINE = 0.8
SIGN = -1
CRASH = (1929, 1932)
SCREEN_PERIODS = ((1871, 1913), (1914, 1949), (1950, 1984), (1985, 2017))

Series = dict[int, float]
Panel = dict[str, Series]


# --- dose ---


def hp_trend(y: Sequence[float] | np.ndarray, lam: float = LAMBDA) -> np.ndarray:
    """Two-sided HP trend of one series: solve (I + lam D'D) tau = y, D the second difference."""
    a = np.asarray(y, dtype=float)
    n = len(a)
    if n < 3:
        return a.copy()
    d = np.zeros((n - 2, n))
    for i in range(n - 2):
        d[i, i : i + 3] = (1.0, -2.0, 1.0)
    m = np.eye(n) + lam * d.T @ d  # pentadiagonal: solve as a banded system (exact, fast)
    ab = np.zeros((5, n))
    for u in range(-2, 3):
        diag = np.diagonal(m, u)
        if u >= 0:
            ab[2 - u, u:] = diag
        else:
            ab[2 - u, : n + u] = diag
    return np.asarray(solve_banded((2, 2), ab, a))


def one_sided_gap(lv: Mapping[int, float], lam: float = LAMBDA, min_run: int = MIN_RUN) -> Series:
    """gap(t) = L(t) - last point of the HP trend fitted on the contiguous observed run ending at
    t (no bridging); defined once that run holds at least `min_run` years."""
    out: Series = {}
    run: list[float] = []
    prev: int | None = None
    for y in sorted(lv):
        if prev is None or y != prev + 1:
            run = []
        run.append(lv[y])
        prev = y
        if len(run) >= min_run:
            out[y] = run[-1] - float(hp_trend(run, lam)[-1])
    return out


def boom_flags(gap: Mapping[int, float], q: float = QUANT, min_hist: int = MIN_HIST) -> Series:
    """f(t) = 1 if gap(t) >= the q quantile of the earlier gaps gap(s), s < t (at least
    `min_hist` of them), else 0."""
    out: Series = {}
    hist: list[float] = []
    for y in sorted(gap):
        if len(hist) >= min_hist:
            out[y] = 1.0 if gap[y] >= float(np.quantile(hist, q)) else 0.0
        hist.append(gap[y])
    return out


def change_k(lv: Mapping[int, float], k: int = 5) -> Series:
    return {y: lv[y] - lv[y - k] for y in lv if y - k in lv}


def breadth(
    flags: Sequence[Mapping[int, float]], min_n: int = MIN_COUNTRIES
) -> tuple[Series, Series]:
    """(B(t) = mean of the defined flags, number of countries with a flag) where >= min_n."""
    years = sorted(set().union(*(set(f) for f in flags)))
    b: Series = {}
    n: Series = {}
    for y in years:
        v = [f[y] for f in flags if y in f]
        if len(v) >= min_n:
            b[y] = float(np.mean(v))
            n[y] = float(len(v))
    return b, n


def build_dose(
    levels: Mapping[str, Mapping[int, float]],
    countries: Sequence[str] = COUNTRIES,
    form: Callable[[Mapping[int, float]], Series] = one_sided_gap,
    min_n: int = MIN_COUNTRIES,
) -> tuple[Series, Series]:
    return breadth([boom_flags(form(levels[c])) for c in countries if c in levels], min_n)


# --- outcome and controls ---


def window_mean(y: Mapping[int, float], n: int = WINDOW) -> Series:
    """Y_n(s) = mean of Y(s), ..., Y(s+n-1), all required; indexed by the first year s."""
    return {
        s: float(np.mean([y[s + j] for j in range(n)]))
        for s in y
        if all(s + j in y for j in range(n))
    }


def controls(world: Mapping[int, float], gbar: Mapping[int, float]) -> list[Series]:
    """Indexed by dose year t: Y(t+1), Y(t), gbar(t)."""
    return [{s - 1: v for s, v in world.items()}, dict(world), dict(gbar)]


def fit_forward(years: Sequence[int], dose: Mapping[int, float], out: Mapping[int, float],
                ctrl: Sequence[Mapping[int, float]], k: int = 0, h: int = HORIZON,
                lags: int = LAGS) -> tuple[float, float, int]:  # fmt: skip
    """Outcome-forward earlier-dose calendar: dose(t) against out(t+k+h) and controls of t+k for
    the same dose years t (k = 0 is the true statistic). Same function `wide36.fit`."""
    return w36.fit([t + k for t in years], dose, out, ctrl, h=h, shift=k, lags=lags)


def neg_rank(t: float, others: Sequence[float]) -> int:
    """1 + number of placebo t strictly below t (1 = most negative)."""
    return 1 + sum(1 for o in others if not math.isnan(o) and o < t)


def passes(b: float, t: float, ranks: Sequence[int]) -> bool:
    return b < 0 and t <= -2 and all(r <= 2 for r in ranks)


def acf1_span(d: Mapping[int, float], lo: int, hi: int) -> float:
    return w36.acf1(d, list(range(lo, hi + 1)))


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
            lev = np.array([math.exp(levels[c][y]) if y in levels[c] else math.nan
                            for y in range(a - 1, b + 1)])  # fmt: skip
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
    credit = {c: w38.log_ratio(jst["tloans"][c], jst["gdp"][c]) for c in jst["tloans"]
              if c in jst["gdp"]}  # fmt: skip
    dose, ncty = build_dose(credit)
    span = list(range(GATE[0], GATE[1] + 1))
    assert all(y in dose for y in span), f"dose not contiguous on the gate span: first {min(dose)}"
    gaps = {c: one_sided_gap(credit[c]) for c in COUNTRIES}
    lost = {c: [y for y in range(1880, 2018) if y in credit[c] and y not in gaps[c]
                and min(credit[c]) + MIN_RUN - 1 < y] for c in COUNTRIES}  # fmt: skip

    drop = {
        iso: frozenset(
            y for y in jst["eq_tr"][iso]
            if jg.dropped(iso, y, jg.hyper_years(jst["cpi"].get(iso, {})))
        )
        for iso in jst["eq_tr"]
    }  # fmt: skip
    world = w36.world_mean(jst["eq_tr"], jst["bond_tr"], drop)
    eqx = w36.world_mean(jst["eq_tr"], jst["bill_rate"], drop)
    y3 = window_mean(world)
    gs = {c: w36.growth(jst["rgdpmad"][c]) for c in COUNTRIES}
    gbar = {y: float(np.mean([gs[c][y] for c in COUNTRIES]))
            for y in gs["USA"] if all(y in gs[c] for c in COUNTRIES)}  # fmt: skip
    ctrl = controls(world, gbar)
    dp = w36.mean_by_year(jst["eq_dp"])
    years = span
    rows = [t for t in years if t + HORIZON in y3 and all(t in c for c in ctrl) and t in dose]
    a1 = acf1_span(dose, *GATE)
    dv = np.array([dose[y] for y in span])
    sd = float(dv.std(ddof=1))
    iaaft_gates = a1 >= ACF_LINE
    lines, smoothed = screen_table(credit)
    nrow_k = [fit_forward(years, dose, y3, ctrl, k)[2] for k in SHIFTS]

    head = [
        "# W68 `credit-boom-breadth` result (wide-41)",
        "",
        "Card: `research/cards/wide-41.md`. Code: `research/lib/wide41.py`. JST R6 (CC BY-NC-SA",
        "4.0): statistics only.",
        "",
        "## Smoothing screen (`smoothscreen1` on annual tloans/gdp levels, unbridged: missing "
        "years stay NaN)",
        "",
        *lines,
        "",
        f"Countries `smoothed` in 1871-1913 or 1914-1949: {', '.join(sorted(smoothed)) or 'none'}.",
        "",
        "## Dry run (counts only)",
        "",
        f"- Gate rows {len(rows)} (dose years {GATE[0]}-{GATE[1]}): {rows[0]}-"
        f"{max(r for r in rows if r < 1914)} and {min(r for r in rows if r > 1914)}-{rows[-1]}.",
        f"- Countries with a flag per gate dose year: min {min(ncty[y] for y in span):.0f}, max "
        f"{max(ncty[y] for y in span):.0f}; first dose year {min(dose)}, last {max(dose)}.",
        "- Bridged years used: 0. Country-years with credit but no gap (restart after a missing "
        "year, 1880-2017): " + ", ".join(f"{c} {len(v)}" for c, v in lost.items() if v) + ".",
        f"- B on {GATE[0]}-{GATE[1]}: mean {dv.mean():.3f}, SD {sd:.3f}, lag-1 acf {a1:.2f} "
        f"({'>=' if iaaft_gates else '<'} {ACF_LINE}: IAAFT "
        f"{'gates' if iaaft_gates else 'shown only'}); "
        f"|end - start| / SD {abs(dv[-1] - dv[0]) / sd:.2f}.",
        f"- Shifted placebo rows (k {SHIFTS[0]}-{SHIFTS[-1]}): min {min(nrow_k)}, max "
        f"{max(nrow_k)}.",
        f"- {regime_line('W68', rows, dose, y3)}",
        f"- Descriptive, cut 1914: {regime_line('W68', rows, dose, y3, date(1914, 1, 1), 12)}",
    ]
    if DRY:
        print("\n".join(head))
        return

    b, t, n = fit_forward(years, dose, y3, ctrl)
    ts_shift = [fit_forward(years, dose, y3, ctrl, k)[1] for k in SHIFTS]
    gate_dose = {y: dose[y] for y in span}
    sur = gatenull2.surrogate_doses(gate_dose, "iaaft", N_SURR, SEED)
    ts_surr = [fit_forward(years, s, y3, ctrl)[1] for s in sur]
    sur_p = gatenull2.surrogate_doses(gate_dose, "phase", N_SURR, SEED)
    ts_phase = [fit_forward(years, s, y3, ctrl)[1] for s in sur_p]
    r_shift, r_surr, r_phase = neg_rank(t, ts_shift), neg_rank(t, ts_surr), neg_rank(t, ts_phase)
    ok = passes(b, t, [r_shift, r_surr] if iaaft_gates else [r_shift])

    cells: list[str] = ["| Cell | b | t | Rows |", "|---|---:|---:|---:|"]

    def cell(label: str, d: Mapping[int, float] = dose, out: Mapping[int, float] = y3,
             cs: Sequence[Mapping[int, float]] | None = None, yrs: Sequence[int] = years,
             lags: int = LAGS) -> None:  # fmt: skip
        bb, tt, nn = w36.fit(yrs, d, out, ctrl if cs is None else cs, h=HORIZON, lags=lags)
        cells.append(f"| {label} | {bb:+.3f} | {tt:+.2f} | {nn} |")

    cells.append(f"| **Gate** | **{b:+.3f}** | **{t:+.2f}** | **{n}** |")
    dpt = {s - 1: v for s, v in dp.items()}
    cell("1. With mean dividend yield eq_dp(t+1) as a control", cs=[*ctrl, dpt])
    cell("2. No controls", cs=[])
    cell("3. One-year outcome Y(t+2) (NW 2)", out=world, lags=2)
    ex3 = window_mean(eqx)
    cell("4. Outcome: world equity over bills, t+2..t+4", out=ex3, cs=controls(eqx, gbar))
    d5, _ = build_dose(credit, form=change_k)
    cell("5. Dose: breadth of the 5-year change of L in its own top tercile", d=d5)
    dall, nall = build_dose(credit, tuple(sorted(credit)))
    cell(f"6. All JST countries with a flag (up to {len(credit)}; gate years max "
         f"{max(nall.get(y, 0) for y in span):.0f})", d=dall)  # fmt: skip
    cell("7a. Pre-war dose years 1889-1909", yrs=list(range(1889, 1910)))
    cell("7b. Interwar dose years 1919-1934", yrs=list(range(1919, 1935)))
    cell("8. Without outcome windows touching 1929-1932",
         yrs=[y for y in years if not (y + 2 <= CRASH[1] and y + 4 >= CRASH[0])])  # fmt: skip
    if smoothed:
        rest = [c for c in COUNTRIES if c not in smoothed]
        ds, _ = build_dose(credit, rest, min_n=min(MIN_COUNTRIES, len(rest)))
        cell(f"9. Without pre-1950 screen-smoothed countries ({len(rest)} left)", d=ds)
    cyrs = [y for y in range(1889, 1936) if y in dose]
    ca = w38.crisis_ahead(jst["crisisJST"], COUNTRIES, cyrs)
    cc = float(np.corrcoef([dose[y] for y in cyrs], [ca[y] for y in cyrs])[0, 1])

    rep_line = (
        "R68 not run (W68 did not pass): no dose year after 1934 was fitted; the forward "
        "placebos' outcomes reach 1980 (carded)."
    )
    if ok:
        ryears = list(range(REP[0], REP[1] + 1))
        rb, rt, rn = w36.fit(ryears, dose, y3, ctrl, h=HORIZON, lags=LAGS)
        rts = [w36.fit(ryears, dose, y3, ctrl, h=HORIZON, shift=k, lags=LAGS)[1] for k in SHIFTS]
        rdose = {y: dose[y] for y in ryears}
        ra1 = acf1_span(dose, *REP)
        rsur = gatenull2.surrogate_doses(rdose, "iaaft", N_SURR, SEED)
        rtsu = [w36.fit(ryears, s, y3, ctrl, h=HORIZON, lags=LAGS)[1] for s in rsur]
        rr1, rr2 = neg_rank(rt, rts), neg_rank(rt, rtsu)
        rok = passes(rb, rt, [rr1, rr2] if ra1 >= ACF_LINE else [rr1])
        rep_line = (f"R68: b {rb:+.3f}, t {rt:+.2f}, {rn} rows; rank {rr1} of 41 earlier-dose "
                    f"calendars, {rr2} of 41 IAAFT (acf1 {ra1:.2f}, IAAFT "
                    f"{'gates' if ra1 >= ACF_LINE else 'shown'}): {'PASS' if rok else 'FAIL'}. "
                    f"Shifted null: {w36.null_line(rts)}. "
                    f"{regime_line('R68', ryears, dose, y3)}")  # fmt: skip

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
        f"- 10. Channel check (dose years {cyrs[0]}-{cyrs[-1]}): corr(B(t), number of the 12 "
        f"with a JST crisis start in t+1..t+3) {cc:+.2f}.",
    ]
    text = "\n".join(head + body) + "\n"
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "credit-boom-breadth.md").write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main()
