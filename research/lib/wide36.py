"""Lane wide-36, gate W62 `cycle-sync` (card pushed before any number: research/cards/wide-36.md).

Does the world equity market earn more after years in which national business cycles move in
phase? Dose: the Kuramoto order parameter r(t) = |mean_i exp(i theta_i(t))| of 17 countries'
growth-cycle phases, from JST real GDP per capita (`rgdpmad`) with a causal phase plane. GDP of
year t is used from mid t+1, so the outcome is the equal-weight world JST equity excess return
over bills of year t+2. Predicted b > 0 (ranks on t).

    DRY=1 uv run python -I research/lib/wide36.py   # counts, acf, end mismatch, screen only
    uv run python -I research/lib/wide36.py         # the one real run -> results/cycle-sync.md

Writes statistics only (JST R6 is CC BY-NC-SA 4.0). R62 (dose years 1901-1936) runs only if the
gate passes (card).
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

import gatepower as gp  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))

COUNTRIES = (
    "AUS", "BEL", "CAN", "CHE", "DEU", "DNK", "ESP", "FIN", "FRA",
    "GBR", "ITA", "JPN", "NLD", "NOR", "PRT", "SWE", "USA",
)  # fmt: skip
VARS = ["rgdpmad", "eq_tr", "bill_rate", "eq_dp", "cpi"]
TREND = 10  # x = g - mean of g over the past 10 years
SCALE = 20  # SDs of x and v over t-19 .. t
MIN_MARKETS = 8
HORIZON = 2
LAGS = 2
DOSE_SPAN = (1901, 2020)
GATE = (1950, 2018)
REP = (1901, 1936)
SHIFTS = tuple(range(3, 43))
N_SURR = 40
SEED = 3662
BAND = (2.5, 10.0)  # periods in years of the look-ahead reference
SCREEN_PERIODS = ((1871, 1913), (1914, 1949), (1950, 1984), (1985, 2020))

Series = dict[int, float]
Panel = dict[str, Series]


# --- dose ---


def growth(level: Mapping[int, float]) -> Series:
    return {
        y: math.log(level[y]) - math.log(level[y - 1])
        for y in level
        if y - 1 in level and level[y] > 0 and level[y - 1] > 0
    }


def cycle(g: Mapping[int, float], n: int = TREND) -> Series:
    """x(t) = g(t) - mean of g(t-n .. t-1); needs all n past values."""
    out: Series = {}
    for y in g:
        past = [g.get(y - j) for j in range(1, n + 1)]
        if all(v is not None for v in past):
            out[y] = g[y] - float(np.mean(past))
    return out


def phase(x: Mapping[int, float], n: int = SCALE) -> Series:
    """theta(t) = atan2(-v/sv, x/sx), v(t) = x(t) - x(t-1), SDs over t-n+1 .. t (causal)."""
    v = {y: x[y] - x[y - 1] for y in x if y - 1 in x}
    out: Series = {}
    for y in v:
        xs = [x.get(y - j) for j in range(n)]
        vs = [v.get(y - j) for j in range(n)]
        if any(a is None for a in xs) or any(a is None for a in vs):
            continue
        sx = float(np.std(np.array(xs, dtype=float), ddof=1))
        sv = float(np.std(np.array(vs, dtype=float), ddof=1))
        if sx > 0 and sv > 0:
            out[y] = math.atan2(-v[y] / sv, x[y] / sx)
    return out


def order_parameter(thetas: Sequence[Mapping[int, float]]) -> Series:
    """r(t) = |mean exp(i theta)| over the series, for years every series has."""
    years = set.intersection(*(set(t) for t in thetas))
    return {y: float(abs(np.mean([np.exp(1j * t[y]) for t in thetas]))) for y in sorted(years)}


def analytic_phase(g: Sequence[float] | np.ndarray, band: tuple[float, float] = BAND) -> np.ndarray:
    """Two-sided (look-ahead) phase: FFT band-pass to periods in `band`, analytic signal."""
    a = np.asarray(g, dtype=float)
    a = a - a.mean()
    n = len(a)
    f = np.fft.fftfreq(n)
    spec = np.fft.fft(a)
    keep = (f > 1 / band[1]) & (f < 1 / band[0])
    h = np.zeros(n, dtype=complex)
    h[keep] = 2 * spec[keep]
    return np.angle(np.fft.ifft(h))


def concordance(xs: Sequence[Mapping[int, float]], y: int, n: int = 10) -> float:
    """Mean pairwise correlation of the cycles over y-n+1 .. y (NaN if any value is missing)."""
    m = np.array([[x.get(y - j, math.nan) for j in range(n)] for x in xs])
    if np.isnan(m).any():
        return math.nan
    c = np.corrcoef(m)
    iu = np.triu_indices(len(xs), 1)
    return float(c[iu].mean())


def build_dose(gdp: Panel, countries: Sequence[str] = COUNTRIES) -> tuple[Series, Panel, Panel]:
    gs = {c: growth(gdp[c]) for c in countries}
    xs = {c: cycle(gs[c]) for c in countries}
    th = [phase(xs[c]) for c in countries]
    return order_parameter(th), gs, xs


# --- outcome ---


def world_mean(
    num: Panel, bill: Panel, keep: Mapping[str, frozenset[int]], min_n: int = MIN_MARKETS
) -> Series:
    """Equal-weight mean of ln(1 + num) - ln(1 + bill) over markets not dropped that year."""
    by: dict[int, list[float]] = {}
    for iso, s in num.items():
        b = bill.get(iso, {})
        for y, v in s.items():
            if y in b and y not in keep.get(iso, frozenset()):
                by.setdefault(y, []).append(math.log1p(v) - math.log1p(b[y]))
    return {y: float(np.mean(v)) for y, v in by.items() if len(v) >= min_n}


def mean_by_year(p: Panel, years: Sequence[int] | None = None) -> Series:
    by: dict[int, list[float]] = {}
    for s in p.values():
        for y, v in s.items():
            if not math.isnan(v):
                by.setdefault(y, []).append(v)
    return {y: float(np.mean(v)) for y, v in by.items() if years is None or y in years}


# --- statistic ---


def fit(
    years: Sequence[int],
    dose: Mapping[int, float],
    out: Mapping[int, float],
    controls: Sequence[Mapping[int, float]],
    h: int = HORIZON,
    shift: int = 0,
    lags: int = LAGS,
) -> tuple[float, float, int]:
    """(b, NW t, rows) of y = out(t+h) on dose(t-shift), controls(t), constant."""
    rows, ys, ps = [], [], []
    for t in years:
        d = dose.get(t - shift)
        y = out.get(t + h)
        cs = [c.get(t) for c in controls]
        if d is None or y is None or any(c is None for c in cs):
            continue
        rows.append([d, *cs, 1.0])
        ys.append(y)
        ps.append(t)
    if len(rows) < len(controls) + 4:
        return math.nan, math.nan, len(rows)
    b, tt = gp.dk_fit(np.array(rows), np.array(ys), np.array(ps), lags, 0)
    return b, tt, len(rows)


def gate_controls(world: Mapping[int, float], gbar: Mapping[int, float], dp: Mapping[int, float],
                  h: int = HORIZON) -> list[Series]:  # fmt: skip
    """Controls indexed by dose year t: c1 = Y(t+h-1), gbar(t), dp(t+h-1)."""
    c1 = {y - (h - 1): v for y, v in world.items()}
    dpt = {y - (h - 1): v for y, v in dp.items()}
    return [c1, dict(gbar), dpt]


def pos_rank(t: float, others: Sequence[float]) -> int:
    """1 + number of placebo t strictly above t (1 = most positive)."""
    return 1 + sum(1 for o in others if not math.isnan(o) and o > t)


def passes(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    ok = b > 0 and t >= 2 and r_shift <= 2
    return ok and (r_surr is None or r_surr <= 2)


def null_line(ts: Sequence[float]) -> str:
    a = np.array([t for t in ts if not math.isnan(t)])
    q = np.quantile(a, [0.05, 0.5, 0.95])
    return (
        f"SD {a.std(ddof=1):.2f}, |t| >= 2 {np.mean(np.abs(a) >= 2):.0%}, 5/50/95% "
        f"{q[0]:+.2f}/{q[1]:+.2f}/{q[2]:+.2f}, extremes {a.min():+.2f}/{a.max():+.2f}"
    )


def acf1(d: Mapping[int, float], years: Sequence[int]) -> float:
    a = np.array([d[y] for y in years if y in d and y - 1 in d])
    b = np.array([d[y - 1] for y in years if y in d and y - 1 in d])
    return float(np.corrcoef(a, b)[0, 1])


# --- main ---


def load() -> dict[str, Panel]:  # pragma: no cover - needs the cache
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    p = lmb.root() / "jst" / "JSTdatasetR6.xlsx"
    j = lm.parse_jst(lx.xlsx_rows(p, "Sheet1"), VARS)
    return {v: {iso: {d.year: x for d, x in ser} for iso, ser in j[v].items()} for v in VARS}


def screen_table(gdp: Panel) -> tuple[list[str], set[str]]:  # pragma: no cover
    import smoothscreen1 as ss

    lines = ["| Country | " + " | ".join(f"{a}-{b}" for a, b in SCREEN_PERIODS) + " |",
             "|---|" + "---|" * len(SCREEN_PERIODS)]  # fmt: skip
    smoothed: set[str] = set()
    for c in COUNTRIES:
        cells = []
        for a, b in SCREEN_PERIODS:
            lev = np.array([gdp[c].get(y, math.nan) for y in range(a - 1, b + 1)])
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
    gdp = jst["rgdpmad"]
    dose, gs, xs = build_dose(gdp)
    full = [y for y in range(DOSE_SPAN[0], DOSE_SPAN[1] + 1)]
    assert all(y in dose for y in full), "dose not contiguous"
    dv = np.array([dose[y] for y in full])
    sd = float(dv.std(ddof=1))
    mism = abs(dv[-1] - dv[0]) / sd
    family = "iaaft" if mism > 1 else "phase"
    other = "phase" if family == "iaaft" else "iaaft"
    a1 = acf1(dose, full)
    gating = a1 >= 0.8

    keep = {
        iso: frozenset(
            y for y in jst["eq_tr"][iso]
            if jg.dropped(iso, y, jg.hyper_years(jst["cpi"].get(iso, {})))
        )
        for iso in jst["eq_tr"]
    }  # fmt: skip
    world = world_mean(jst["eq_tr"], jst["bill_rate"], keep)
    infl = {iso: {y: s[y] / s[y - 1] - 1 for y in s if y - 1 in s} for iso, s in jst["cpi"].items()}
    real = world_mean(jst["eq_tr"], infl, keep)
    gbar = {y: float(np.mean([gs[c][y] for c in COUNTRIES])) for y in gs["USA"]}
    dp = mean_by_year({k: v for k, v in jst["eq_dp"].items()})
    ctrl = gate_controls(world, gbar, dp)
    years = list(range(GATE[0], GATE[1] + 1))
    lines, smoothed = screen_table(gdp)
    n_rows = sum(
        1 for t in years
        if t + HORIZON in world and all(t in c for c in ctrl) and t in dose
    )  # fmt: skip
    mk = {s: sum(1 for iso in jst["eq_tr"]
                 if s in jst["eq_tr"][iso] and s in jst["bill_rate"].get(iso, {})
                 and s not in keep[iso]) for s in range(1903, 2021)}  # fmt: skip

    head = [
        "# W62 `cycle-sync` result (wide-36)",
        "",
        "Card: `research/cards/wide-36.md`. Code: `research/lib/wide36.py`. JST R6 (CC BY-NC-SA",
        "4.0): statistics only.",
        "",
        "## Smoothing screen (`smoothscreen1` on annual log `rgdpmad` levels: "
        "statistics of log growth)",
        "",
        *lines,
        "",
        f"Countries `smoothed` in 1950-2020: {', '.join(sorted(smoothed)) or 'none'}.",
        "",
        "## Dry run (counts only)",
        "",
        f"- Dose years {full[0]}-{full[-1]} contiguous ({len(full)}); gate rows {n_rows} "
        f"(dose years {GATE[0]}-{GATE[1]}); markets per outcome year 1952-2020 min "
        f"{min(mk[s] for s in range(1952, 2021))}, max {max(mk[s] for s in range(1952, 2021))}.",
        f"- D: mean {dv.mean():.3f}, SD {sd:.3f}, lag-1 acf {a1:.2f} (surrogates "
        f"{'gate' if gating else 'shown only'}); |end - start| / SD {mism:.2f} -> {family}; "
        f"random-phase floor sqrt(pi/68) = {math.sqrt(math.pi / 68):.3f}.",
    ]
    if DRY:
        print("\n".join(head))
        return

    b, t, n = fit(years, dose, world, ctrl)
    ts_shift = [fit(years, dose, world, ctrl, shift=k)[1] for k in SHIFTS]
    sur = gatenull2.surrogate_doses(dose, family, N_SURR, SEED)
    ts_surr = [fit(years, s, world, ctrl)[1] for s in sur]
    sur_o = gatenull2.surrogate_doses(dose, other, N_SURR, SEED)
    ts_other = [fit(years, s, world, ctrl)[1] for s in sur_o]
    r_shift, r_surr, r_other = pos_rank(t, ts_shift), pos_rank(t, ts_surr), pos_rank(t, ts_other)
    ok = passes(b, t, r_shift, r_surr if gating else None)
    sdd = float(np.std([dose[y] for y in years], ddof=1))

    cells: list[str] = ["| Cell | b | t | Rows |", "|---|---:|---:|---:|"]

    def cell(label: str, d: Mapping[int, float] = dose, out: Mapping[int, float] = world,
             cs: Sequence[Mapping[int, float]] | None = None, yrs: Sequence[int] = years,
             h: int = HORIZON) -> None:  # fmt: skip
        bb, tt, nn = fit(yrs, d, out, ctrl if cs is None else cs, h=h)
        cells.append(f"| {label} | {bb:+.3f} | {tt:+.2f} | {nn} |")

    cells.append(f"| **Gate** | **{b:+.3f}** | **{t:+.2f}** | **{n}** |")
    cell("No controls", cs=[])
    cell("Without gbar", cs=[ctrl[0], ctrl[2]])
    r3 = {y: float(np.mean([dose[y - j] for j in range(3)]))
          for y in dose if all(y - j in dose for j in range(3))}  # fmt: skip
    cell("3-year mean of r", d=r3)
    rdev = {y: dose[y] - float(np.mean([dose[y - j] for j in range(1, 11)]))
            for y in dose if all(y - j in dose for j in range(1, 11))}  # fmt: skip
    cell("r minus its past 10-year mean", d=rdev)
    yrs_all = list(range(1871, 2021))
    ph = []
    for c in COUNTRIES:
        g = [gs[c][y] for y in yrs_all]
        ph.append(dict(zip(yrs_all, analytic_phase(g).tolist(), strict=True)))
    cell("Look-ahead reference: two-sided band-pass Hilbert phases (NOT as-known)",
         d=order_parameter(ph))  # fmt: skip
    conc = {y: concordance([xs[c] for c in COUNTRIES], y) for y in range(1890, 2021)}
    conc = {y: v for y, v in conc.items() if not math.isnan(v)}
    cell("Concordance: mean pairwise corr of x over t-9..t", d=conc)
    cell("Outcome year t+1 (half a year of look-ahead)", cs=gate_controls(world, gbar, dp, 1),
         h=1)  # fmt: skip
    cell("Real total return outcome", out=real,
         cs=[{y - 1: v for y, v in real.items()}, gbar, ctrl[2]])  # fmt: skip
    cell("Dose years 1950-1983", yrs=list(range(1950, 1984)))
    cell("Dose years 1984-2018", yrs=list(range(1984, 2019)))
    cell("Without outcome years 2008-2010", yrs=[y for y in years if not 2008 <= y + 2 <= 2010])
    if smoothed:
        rest = [c for c in COUNTRIES if c not in smoothed]
        d2, _, _ = build_dose(gdp, rest)
        cell(f"Without screen-smoothed countries ({len(rest)} left)", d=d2)
    # feedback: D(t) on Y(t), Y(t-1)
    fx = [[world[y], world[y - 1], 1.0] for y in years if y in world and y - 1 in world]
    fy = [dose[y] for y in years if y in world and y - 1 in world]
    fp = [y for y in years if y in world and y - 1 in world]
    fb0 = gp.dk_fit(np.array(fx), np.array(fy), np.array(fp), LAGS, 0)
    fb1 = gp.dk_fit(np.array(fx), np.array(fy), np.array(fp), LAGS, 1)
    cg = float(np.corrcoef([dose[y] for y in years], [gbar[y] for y in years])[0, 1])

    rep_line = "R62 not run (the gate did not pass)."
    if ok:
        ryears = list(range(REP[0], REP[1] + 1))
        rb, rt, rn = fit(ryears, dose, world, ctrl)
        rr = pos_rank(rt, [fit(ryears, s, world, ctrl)[1] for s in sur])
        rp = rb > 0 and rt >= 2 and rr <= 2
        rep_line = (f"R62: b {rb:+.3f}, t {rt:+.2f}, {rn} rows, rank {rr} of 41 surrogates: "
                    f"{'PASS' if rp else 'FAIL'}.")  # fmt: skip

    body = [
        "",
        "## Result",
        "",
        f"- **Gate: b {b:+.3f} log points per unit of D ({b * sdd * 100:+.2f}% per SD of "
        f"{sdd:.3f}), NW t {t:+.2f}, {n} rows; rank of t {r_shift} of 41 earlier-dose calendars "
        f"and {r_surr} of 41 {family} surrogates ({'gating' if gating else 'shown only'}): "
        f"{'PASS (kill-only)' if ok else 'FAIL'}.**",
        f"- Shown: rank among 40 `{other}` surrogates {r_other} of 41.",
        f"- Shifted null: {null_line(ts_shift)}.",
        f"- {family} null: {null_line(ts_surr)}.",
        f"- {other} null: {null_line(ts_other)}.",
        f"- Shifted t by k: {', '.join(f'{k}:{v:+.2f}' for k, v in zip(SHIFTS, ts_shift, strict=True))}.",  # noqa: E501
        f"- {rep_line}",
        "",
        "## Shown cells (not gating)",
        "",
        *cells,
        "",
        f"- Feedback: D(t) on Y(t): b {fb0[0]:+.3f}, t {fb0[1]:+.2f}; on Y(t-1): b "
        f"{fb1[0]:+.3f}, t {fb1[1]:+.2f} (dose years 1950-2018).",
        f"- corr(D, gbar) on gate years {cg:+.2f}; D mean on gate years "
        f"{np.mean([dose[y] for y in years]):.3f}.",
    ]
    text = "\n".join(head + body) + "\n"
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "cycle-sync.md").write_text(text)
    print(text)


if __name__ == "__main__":  # pragma: no cover
    main()
