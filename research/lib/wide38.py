"""Lane wide-38, gate W65 `fincycle-sync` (card pushed before any number: cards/wide-38.md).

Does the world equity market earn more over government bonds after years in which national
financial (credit-to-GDP) cycles move in phase? Dose: the Kuramoto order parameter
r(t) = |mean_i exp(i theta_i(t))| of 12 countries' credit-cycle phases from JST `tloans`/`gdp`
(5-year log change minus its past 10-year mean, causal phase plane of wide-36, window 15). Credit
and GDP of year t are used from mid t+1, so the outcome is the equal-weight world JST equity
minus government bond log return of year t+2. Predicted b > 0 (ranks on t).

    DRY=1 uv run python -I research/lib/wide38.py   # counts, acf, screen, regime line only
    uv run python -I research/lib/wide38.py         # the one real run -> results/fincycle-sync.md

Writes statistics only (JST R6 is CC BY-NC-SA 4.0). R65 (dose years 1910-1936) runs only if the
gate passes (card).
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

import gatepower as gp  # noqa: E402
import wide36 as w36  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

COUNTRIES = ("AUS", "CAN", "CHE", "DEU", "DNK", "FIN", "GBR", "ITA", "JPN", "NOR", "SWE", "USA")
GAP_FREE = ("CAN", "CHE", "DNK", "FIN", "GBR", "ITA", "SWE", "USA")
HOUSE = ("AUS", "BEL", "CHE", "DNK", "FIN", "FRA", "NLD", "NOR", "SWE", "USA")
VARS = [
    "tloans", "gdp", "hpnom", "cpi", "rgdpmad", "eq_tr", "bond_tr", "bill_rate", "eq_dp",
    "crisisJST",
]  # fmt: skip
MAX_GAP = 6
CHANGE = 5  # d = L(t) - L(t-5)
TREND = 10  # x = d - mean of d over the past 10 years
SCALE = 15  # SDs of x and v over t-14 .. t
MIN_MARKETS = 8
HORIZON = 2
LAGS = 2
DOSE_SPAN = (1910, 2017)
GATE = (1952, 2017)
REP = (1910, 1936)
SHIFTS = tuple(range(3, 43))
N_SURR = 40
SEED = 3865
BAND = (8.0, 20.0)  # periods in years of the look-ahead reference
SCREEN_PERIODS = ((1881, 1913), (1914, 1949), (1950, 1984), (1985, 2017))
SIGN = 1

Series = dict[int, float]
Panel = dict[str, Series]


# --- dose ---


def bridge(s: Mapping[int, float], max_gap: int = MAX_GAP) -> Series:
    """Fill interior gaps of at most `max_gap` years by linear interpolation; longer gaps stay."""
    ys = sorted(s)
    out: Series = dict(s)
    for a, b in zip(ys, ys[1:], strict=False):
        gap = b - a - 1
        if 0 < gap <= max_gap:
            for y in range(a + 1, b):
                out[y] = s[a] + (s[b] - s[a]) * (y - a) / (b - a)
    return dict(sorted(out.items()))


def log_ratio(num: Mapping[int, float], den: Mapping[int, float]) -> Series:
    """ln(num / den) for years where both are positive."""
    return {
        y: math.log(num[y] / den[y]) for y in sorted(num) if y in den and num[y] > 0 and den[y] > 0
    }


def change(lv: Mapping[int, float], k: int = CHANGE) -> Series:
    return {y: lv[y] - lv[y - k] for y in lv if y - k in lv}


def cycle_x(lv: Mapping[int, float]) -> Series:
    """x(t) = d(t) - mean of d(t-10 .. t-1), d = 5-year change of the level."""
    return w36.cycle(change(lv), TREND)


def phases(levels: Mapping[str, Mapping[int, float]], countries: Sequence[str]) -> list[Series]:
    return [w36.phase(cycle_x(levels[c]), SCALE) for c in countries]


def build_dose(
    levels: Mapping[str, Mapping[int, float]], countries: Sequence[str] = COUNTRIES
) -> tuple[Series, Series, Series]:
    """(r, Re of the order parameter, cbar = mean x) over the years every country has."""
    th = phases(levels, countries)
    r = w36.order_parameter(th)
    re = {y: float(np.mean([math.cos(t[y]) for t in th])) for y in r}
    xs = [cycle_x(levels[c]) for c in countries]
    cbar = {y: float(np.mean([x[y] for x in xs])) for y in r if all(y in x for x in xs)}
    return r, re, cbar


def crisis_ahead(crisis: Mapping[str, Mapping[int, float]], countries: Sequence[str],
                 years: Sequence[int], lo: int = 1, hi: int = 3) -> Series:  # fmt: skip
    """Number of countries with a crisis start (value 1) in t+lo .. t+hi."""
    out: Series = {}
    for t in years:
        n = 0
        for c in countries:
            s = crisis.get(c, {})
            if any(s.get(t + j, 0.0) == 1.0 for j in range(lo, hi + 1)):
                n += 1
        out[t] = float(n)
    return out


def controls(world: Mapping[int, float], gbar: Mapping[int, float], cbar: Mapping[int, float],
             dp: Mapping[int, float], h: int = HORIZON) -> list[Series]:  # fmt: skip
    """Indexed by dose year t: c1 = Y(t+h-1), gbar(t), cbar(t), dp(t+h-1)."""
    c1, g, dpt = w36.gate_controls(world, gbar, dp, h)
    return [c1, g, dict(cbar), dpt]


def regime_line(years: Sequence[int], dose: Mapping[int, float], out: Mapping[int, float]) -> str:
    import gatenull6

    rows = [t for t in years if t in dose and t + HORIZON in out]
    rf = gatenull6.regime_flag(
        [date(t + HORIZON, 1, 1) for t in rows],
        [dose[t] for t in rows],
        [out[t + HORIZON] for t in rows],
        SIGN,
    )
    return gatenull6.dry_run_line("W65", rf, SIGN)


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


def screen_table(levels: Panel) -> tuple[list[str], set[str]]:  # pragma: no cover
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
            if cls == "smoothed" and a >= 1950:
                smoothed.add(c)
        lines.append(f"| {c} | " + " | ".join(cells) + " |")
    return lines, smoothed


def main() -> None:  # pragma: no cover - needs the cache
    import gatenull2
    import jstgates1 as jg

    jst = load()
    credit = {c: bridge(log_ratio(jst["tloans"][c], jst["gdp"][c])) for c in COUNTRIES}
    house = {
        c: bridge(log_ratio(jst["hpnom"][c], jst["cpi"][c])) for c in HOUSE
    }  # fmt: skip
    dose, re_dose, cbar = build_dose(credit)
    full = list(range(DOSE_SPAN[0], DOSE_SPAN[1] + 1))
    assert all(y in dose for y in full), f"dose not contiguous: first {min(dose)}"
    dv = np.array([dose[y] for y in full])
    sd = float(dv.std(ddof=1))
    mism = abs(dv[-1] - dv[0]) / sd
    a1 = w36.acf1(dose, full)

    keep = {
        iso: frozenset(
            y for y in jst["eq_tr"][iso]
            if jg.dropped(iso, y, jg.hyper_years(jst["cpi"].get(iso, {})))
        )
        for iso in jst["eq_tr"]
    }  # fmt: skip
    world = w36.world_mean(jst["eq_tr"], jst["bond_tr"], keep)
    eqx = w36.world_mean(jst["eq_tr"], jst["bill_rate"], keep)
    gs = {c: w36.growth(jst["rgdpmad"][c]) for c in COUNTRIES}
    gbar = {y: float(np.mean([gs[c][y] for c in COUNTRIES]))
            for y in gs["USA"] if all(y in gs[c] for c in COUNTRIES)}  # fmt: skip
    dp = w36.mean_by_year(jst["eq_dp"])
    ctrl = controls(world, gbar, cbar, dp)
    years = list(range(GATE[0], GATE[1] + 1))
    lines, smoothed = screen_table(credit)
    n_rows = sum(
        1 for t in years if t + HORIZON in world and all(t in c for c in ctrl) and t in dose
    )  # fmt: skip
    both = {s: sum(1 for iso in jst["eq_tr"]
                   if s in jst["eq_tr"][iso] and s in jst["bond_tr"].get(iso, {})
                   and s not in keep[iso]) for s in range(1912, 2020)}  # fmt: skip
    gate_out = range(GATE[0] + HORIZON, GATE[1] + HORIZON + 1)
    rep_out = [s for s in range(REP[0] + HORIZON, REP[1] + HORIZON + 1) if s in world]

    head = [
        "# W65 `fincycle-sync` result (wide-38)",
        "",
        "Card: `research/cards/wide-38.md`. Code: `research/lib/wide38.py`. JST R6 (CC BY-NC-SA",
        "4.0): statistics only.",
        "",
        "## Smoothing screen (`smoothscreen1` on annual tloans/gdp levels, gaps bridged: "
        "statistics of log changes)",
        "",
        *lines,
        "",
        f"Countries `smoothed` in 1950-2017: {', '.join(sorted(smoothed)) or 'none'}.",
        "",
        "## Dry run (counts only)",
        "",
        f"- Dose years {full[0]}-{full[-1]} contiguous ({len(full)}; first defined {min(dose)}); "
        f"gate rows {n_rows} (dose years {GATE[0]}-{GATE[1]}); markets per outcome year "
        f"{gate_out[0]}-{gate_out[-1]} min {min(both[s] for s in gate_out)}, max "
        f"{max(both[s] for s in gate_out)}; replication outcome years with >= 8 markets "
        f"{len(rep_out)}.",
        f"- D: mean {dv.mean():.3f}, SD {sd:.3f}, lag-1 acf {a1:.2f}; |end - start| / SD "
        f"{mism:.2f}; random-phase floor sqrt(pi/48) = {math.sqrt(math.pi / 48):.3f}.",
        f"- {regime_line(years, dose, world)}",
    ]
    if DRY:
        print("\n".join(head))
        return

    b, t, n = w36.fit(years, dose, world, ctrl)
    ts_shift = [w36.fit(years, dose, world, ctrl, shift=k)[1] for k in SHIFTS]
    sur = gatenull2.surrogate_doses(dose, "iaaft", N_SURR, SEED)
    ts_surr = [w36.fit(years, s, world, ctrl)[1] for s in sur]
    sur_p = gatenull2.surrogate_doses(dose, "phase", N_SURR, SEED)
    ts_phase = [w36.fit(years, s, world, ctrl)[1] for s in sur_p]
    r_shift, r_surr = w36.pos_rank(t, ts_shift), w36.pos_rank(t, ts_surr)
    r_phase = w36.pos_rank(t, ts_phase)
    ok = w36.passes(b, t, r_shift, r_surr)
    sdd = float(np.std([dose[y] for y in years], ddof=1))

    cells: list[str] = ["| Cell | b | t | Rows |", "|---|---:|---:|---:|"]

    def cell(label: str, d: Mapping[int, float] = dose, out: Mapping[int, float] = world,
             cs: Sequence[Mapping[int, float]] | None = None, yrs: Sequence[int] = years,
             h: int = HORIZON) -> None:  # fmt: skip
        bb, tt, nn = w36.fit(yrs, d, out, ctrl if cs is None else cs, h=h)
        cells.append(f"| {label} | {bb:+.3f} | {tt:+.2f} | {nn} |")

    cells.append(f"| **Gate** | **{b:+.3f}** | **{t:+.2f}** | **{n}** |")
    cell("No controls", cs=[])
    cell("Without cbar", cs=[ctrl[0], ctrl[1], ctrl[3]])
    cell("Outcome: world equity excess over bills", out=eqx,
         cs=controls(eqx, gbar, cbar, dp))  # fmt: skip
    cell("Outcome year t+1 (half a year of look-ahead)", cs=controls(world, gbar, cbar, dp, 1),
         h=1)  # fmt: skip
    hd, _, hcbar = build_dose(house, HOUSE)
    cell(f"House-price synchronisation ({len(HOUSE)} countries; cbar from house cycles)", d=hd,
         cs=[ctrl[0], ctrl[1], hcbar, ctrl[3]])  # fmt: skip
    gd, _, gcbar = build_dose(credit, GAP_FREE)
    cell(f"{len(GAP_FREE)} countries without credit gaps", d=gd,
         cs=[ctrl[0], ctrl[1], gcbar, ctrl[3]])  # fmt: skip
    cell("Crash-reading dose: Re of the order parameter (mean cos theta)", d=re_dose)
    lo, hi = 1881, 2017
    ph = []
    for c in COUNTRIES:
        dl = [credit[c][y] - credit[c][y - 1] for y in range(lo, hi + 1)]
        ph.append(dict(zip(range(lo, hi + 1), w36.analytic_phase(dl, BAND).tolist(), strict=True)))
    cell("Look-ahead reference: two-sided band-pass (8-20 y) Hilbert phases (NOT as-known)",
         d=w36.order_parameter(ph))  # fmt: skip
    cell("Dose years 1952-1984", yrs=list(range(1952, 1985)))
    cell("Dose years 1985-2017", yrs=list(range(1985, 2018)))
    cell("Without outcome years 2008-2010", yrs=[y for y in years if not 2008 <= y + 2 <= 2010])
    if smoothed:
        rest = [c for c in COUNTRIES if c not in smoothed]
        sd2, _, scbar = build_dose(credit, rest)
        cell(f"Without screen-smoothed countries ({len(rest)} left)", d=sd2,
             cs=[ctrl[0], ctrl[1], scbar, ctrl[3]])  # fmt: skip
    fyrs = [y for y in years if y in world and y - 1 in world]
    fx = np.array([[world[y], world[y - 1], 1.0] for y in fyrs])
    fy = np.array([dose[y] for y in fyrs])
    fb0 = gp.dk_fit(fx, fy, np.array(fyrs), LAGS, 0)
    fb1 = gp.dk_fit(fx, fy, np.array(fyrs), LAGS, 1)
    cyrs = list(range(1910, 2016))
    ca = crisis_ahead(jst["crisisJST"], COUNTRIES, cyrs)
    cc = float(np.corrcoef([dose[y] for y in cyrs], [ca[y] for y in cyrs])[0, 1])
    cre = float(np.corrcoef([re_dose[y] for y in cyrs], [ca[y] for y in cyrs])[0, 1])
    cg = float(np.corrcoef([dose[y] for y in years], [gbar[y] for y in years])[0, 1])
    ccb = float(np.corrcoef([dose[y] for y in years], [cbar[y] for y in years])[0, 1])

    rep_line = "R65 not run (the gate did not pass)."
    if ok:
        ryears = list(range(REP[0], REP[1] + 1))
        rb, rt, rn = w36.fit(ryears, dose, world, ctrl)
        rr = w36.pos_rank(rt, [w36.fit(ryears, s, world, ctrl)[1] for s in sur])
        rp = rb > 0 and rt >= 2 and rr <= 2
        rep_line = (f"R65: b {rb:+.3f}, t {rt:+.2f}, {rn} rows, rank {rr} of 41 IAAFT "
                    f"surrogates: {'PASS' if rp else 'FAIL'}.")  # fmt: skip

    body = [
        "",
        "## Result",
        "",
        f"- **Gate: b {b:+.3f} log points per unit of D ({b * sdd * 100:+.2f}% per SD of "
        f"{sdd:.3f}), NW t {t:+.2f}, {n} rows; rank of t {r_shift} of 41 earlier-dose calendars "
        f"and {r_surr} of 41 IAAFT surrogates (both gating): "
        f"{'PASS (kill-only)' if ok else 'FAIL'}.**",
        f"- Shown: rank among 40 phase surrogates {r_phase} of 41.",
        f"- Shifted null: {w36.null_line(ts_shift)}.",
        f"- IAAFT null: {w36.null_line(ts_surr)}.",
        f"- Phase null: {w36.null_line(ts_phase)}.",
        f"- Shifted t by k: {', '.join(f'{k}:{v:+.2f}' for k, v in zip(SHIFTS, ts_shift, strict=True))}.",  # noqa: E501
        f"- {rep_line}",
        "",
        "## Shown cells (not gating)",
        "",
        *cells,
        "",
        f"- Feedback: D(t) on Y(t): b {fb0[0]:+.3f}, t {fb0[1]:+.2f}; on Y(t-1): b "
        f"{fb1[0]:+.3f}, t {fb1[1]:+.2f} (dose years {GATE[0]}-{GATE[1]}).",
        f"- Channel check (dose years 1910-2015): corr(D(t), number of the 12 with a JST crisis "
        f"start in t+1..t+3) {cc:+.2f}; same for Re {cre:+.2f}.",
        f"- corr(D, gbar) {cg:+.2f}, corr(D, cbar) {ccb:+.2f} on gate years; D mean on gate "
        f"years {np.mean([dose[y] for y in years]):.3f}.",
    ]
    text = "\n".join(head + body) + "\n"
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "fincycle-sync.md").write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main()
