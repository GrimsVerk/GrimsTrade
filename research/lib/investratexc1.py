"""invest-rate-xc-1: Cochrane (1991) investment-return link across the JST countries, re-test of
W48's mechanism under the lead's power guard. Card: research/cards/invest-rate-xc-1.md.

    uv run python -I research/lib/investratexc1.py power   # dose-only: rows, dose acf, power
    uv run python -I research/lib/investratexc1.py run     # the one real run -> results/

`power` reads no outcome value: it counts rows by the presence of their cells and computes the
dose's own persistence, then the analytic power of ideas-triage-3. `run` fits the gate.
Statistics only (JST R6, CC BY-NC-SA 4.0; Jorda, Schularick and Taylor 2017); no rows printed.

Dose d(i, t) = 100 [iy(i, t) - mean of the latest 10 kept iy(i, u), u in t-15 .. t-1] (at least
8; kept = not a war, closure, hyperinflation or interpolated year, `jstgates1.dropped`), for a
kept year t. Outcome of year T = t + 2: ln(1 + eq_tr) - ln(1 + bill_rate) (`jstgates1.excess`).
Controls of year T - 1: the own excess return, its sum over T-3 .. T-1, eq_dp. Two-way fixed
effects (country, year), pooled OLS, Driscoll-Kraay t by year, 2 lags. Predicted b < 0.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

import gatepower as gp  # noqa: E402
import jstgates1 as jg  # noqa: E402
from partisanxc1 import demean_fe  # noqa: E402

OUT = HERE.parent / "results" / "invest-rate-xc-1.md"
VARS = ["iy", "eq_tr", "bill_rate", "eq_dp", "cpi", "bond_tr"]
LAGS = 2
FIRST, LAST = 1875, 2020  # outcome years
WIN, NEED, LOOK = 10, 8, 15
SHIFTS = list(range(5, 45))  # earlier-dose calendars, years (R106's)
N_SURR = 1000
SEED = 4801
HALF = 1950  # halves: outcome years <= 1950 / >= 1951
Z_BAR = 3.205  # one-sided z of the mechanism bar (ideas-triage-3)
DK_INFL = 1.08  # ideas-triage-3's DK inflation in the analytic power

Panel = dict[str, dict[int, float]]
Row = tuple[str, int, float, float, dict[str, float]]  # iso, outcome year, y, dose, controls
CTRL = ("y1", "y3", "dp")


# --- data ---


def load(path: Path | None = None) -> dict[str, Panel]:  # pragma: no cover - needs the cache
    import long_macro as lm
    import long_macro_build as lmb
    import long_x as lx

    p = path or lmb.root() / "jst" / "JSTdatasetR6.xlsx"
    j = lm.parse_jst(lx.xlsx_rows(p, "Sheet1"), VARS)
    return {v: {iso: {d.year: x for d, x in ser} for iso, ser in j[v].items()} for v in VARS}


def hyper(cpi: Panel) -> dict[str, frozenset[int]]:
    return {i: jg.hyper_years(c) for i, c in cpi.items()}


def dose(iy: Mapping[int, float], iso: str, hy: frozenset[int]) -> dict[int, float]:
    """d(t) = 100 [iy(t) - mean of the latest WIN kept iy(u), t-LOOK <= u <= t-1], >= NEED of
    them; t itself kept. Trailing only: no value after t enters d(t)."""
    kept = {t: v for t, v in iy.items() if not jg.dropped(iso, t, hy)}
    out: dict[int, float] = {}
    for t in sorted(kept):
        past = [kept[u] for u in range(t - 1, t - LOOK - 1, -1) if u in kept][:WIN]
        if len(past) >= NEED:
            out[t] = 100.0 * (kept[t] - float(np.mean(past)))
    return out


def doses(jst: Mapping[str, Panel], hy: Mapping[str, frozenset[int]]) -> Panel:
    return {i: dose(s, i, hy.get(i, frozenset())) for i, s in jst["iy"].items()}


def countries(jst: Mapping[str, Panel]) -> list[str]:
    """Countries with a dose series, equity returns, bill rates and eq_dp."""
    return sorted(
        i
        for i in jst["iy"]
        if jst["eq_tr"].get(i) and jst["bill_rate"].get(i) and jst["eq_dp"].get(i)
    )


def keys(
    cs: Sequence[str],
    y: Panel,
    d: Panel,
    dp: Panel,
    hy: Mapping[str, frozenset[int]],
    lag: int = 2,
    years: Sequence[int] | None = None,
) -> list[tuple[str, int]]:
    """(iso, T) with T kept, outcome of T present, dose of T - lag present, controls of T - 1
    present (outcome of T-3 .. T-1 and eq_dp of T-1). Presence only: no value is read."""
    out = []
    for i in cs:
        ys, ds, ps = y.get(i, {}), d.get(i, {}), dp.get(i, {})
        for t in years if years is not None else range(FIRST, LAST + 1):
            if jg.dropped(i, t, hy.get(i, frozenset())) or t not in ys or t - lag not in ds:
                continue
            if not all(u in ys for u in (t - 3, t - 2, t - 1)) or t - 1 not in ps:
                continue
            out.append((i, t))
    return out


def rows_of(
    ks: Sequence[tuple[str, int]], y: Panel, d: Panel, dp: Panel, lag: int = 2, shift: int = 0
) -> list[Row]:
    """Rows on keys `ks`; dose of T - lag - shift (rows whose shifted dose is missing drop)."""
    out: list[Row] = []
    for i, t in ks:
        u = t - lag - shift
        if u not in d.get(i, {}):
            continue
        yi = y[i]
        c = {"y1": yi[t - 1], "y3": yi[t - 3] + yi[t - 2] + yi[t - 1], "dp": dp[i][t - 1]}
        out.append((i, t, yi[t], d[i][u], c))
    return out


# --- dose-only diagnostics and power (no outcome value) ---


def acf1_on(d: Panel, ks: Sequence[tuple[str, int]], lag: int = 2) -> float:
    """Pooled lag-1 acf of the dose over the dose years the keys use (within country, demeaned)."""
    by: dict[str, dict[int, float]] = {}
    for i, t in ks:
        by.setdefault(i, {})[t - lag] = d[i][t - lag]
    return jg.acf1(by, sorted(by))


def acf1_twoway(d: Panel, ks: Sequence[tuple[str, int]], lag: int = 2) -> float:
    """Pooled lag-1 acf of the dose after removing country and year means on the keys' dose
    years (the variation the two-way regression uses)."""
    pts = sorted({(i, t - lag) for i, t in ks})
    v = np.array([d[i][u] for i, u in pts])
    ci = np.unique([i for i, _ in pts], return_inverse=True)[1]
    yi = np.array([u for _, u in pts])
    e = demean_fe(v, [ci, yi])[:, 0]
    by: dict[str, dict[int, float]] = {}
    for (i, u), x in zip(pts, e, strict=True):
        by.setdefault(i, {})[u] = float(x)
    num = sum(s[u] * s[u - 1] for s in by.values() for u in s if u - 1 in s)
    den = sum(x * x for s in by.values() for x in s.values())
    return num / den


def cap(ks: Sequence[tuple[str, int]], rho: float) -> float:
    """ideas-triage-3's cap: sum over countries of T_i (1 - rho) / (1 + rho)."""
    return len(ks) * (1 - rho) / (1 + rho)


def power(ir: float, n_eff: float) -> float:
    """ideas-triage-3: P = Phi(IR sqrt(N_eff) / 1.08 - 3.205)."""
    return 0.5 * math.erfc(-(ir * math.sqrt(n_eff) / DK_INFL - Z_BAR) / math.sqrt(2))


def interp_power(p_lo: float, p_hi: float, ir_lo: float, ir: float) -> float:
    """Power at `ir` from two points of a gate's t >= 3.19 power at IR ir_lo and 2 ir_lo (r 1%
    and 4% in gate-power-2), with t ~ N(delta IR / ir_lo, sigma): solves delta and sigma."""
    from statistics import NormalDist

    nd = NormalDist()
    a, b = nd.inv_cdf(p_lo), nd.inv_cdf(p_hi)  # (delta - c)/s, (2 delta - c)/s
    c = 3.19
    ds = b - a  # delta / s
    s = c / (ds - a)
    delta = ds * s
    return nd.cdf((delta * ir / ir_lo - c) / s)


# --- the statistic ---


@dataclass(frozen=True)
class Fit:
    b: float
    t: float
    n: int
    years: int


def fit(rows: Sequence[Row], ctrl: Sequence[str] = CTRL, fe: str = "both", lags: int = LAGS) -> Fit:
    """Pooled OLS of y on the dose and controls with fixed effects ("both": country and year;
    "country"); DK t by outcome year, `lags` Bartlett lags. b per percentage point of GDP."""
    if len(rows) < 20:
        return Fit(math.nan, math.nan, len(rows), 0)
    y = np.array([r[2] for r in rows])
    d = np.array([r[3] for r in rows])
    c = np.array([[r[4][k] for k in ctrl] for r in rows]).reshape(len(rows), len(ctrl))
    yr = np.array([r[1] for r in rows])
    ci = np.unique([r[0] for r in rows], return_inverse=True)[1]
    groups = {"both": [ci, yr], "country": [ci]}[fe]
    z = demean_fe(np.column_stack([y, d, c]), groups)
    b, t = gp.dk_fit(z[:, 1:], z[:, 0], yr, lags, 0)
    return Fit(b, t, len(rows), len(set(yr.tolist())))


def fit_many(rows: Sequence[Row], dd: np.ndarray, lags: int = LAGS) -> np.ndarray:
    """DK t of each column of `dd` (n, s) swapped in for the dose, two-way FE, same rows."""
    y = np.array([r[2] for r in rows])
    c = np.array([[r[4][k] for k in CTRL] for r in rows])
    yr = np.array([r[1] for r in rows])
    ci = np.unique([r[0] for r in rows], return_inverse=True)[1]
    yc = demean_fe(np.column_stack([y, c]), [ci, yr])
    dm = demean_fe(dd, [ci, yr])
    out = np.empty(dd.shape[1])
    for j in range(dd.shape[1]):
        out[j] = gp.dk_fit(np.column_stack([dm[:, j], yc[:, 1:]]), yc[:, 0], yr, lags, 0)[1]
    return out


def surrogates(rows: Sequence[Row], s: int, seed: int = SEED) -> np.ndarray:
    """(n, s) shared-phase surrogates of the dose (paneldksize1.shared_phase, one random phase
    per frequency common to all countries, rank-remapped to each country's own values,
    demeaned=False) on the grid of the rows' outcome years x countries."""
    import paneldksize1 as pk

    cs = sorted({r[0] for r in rows})
    ts = [r[1] for r in rows]
    lo, hi = min(ts), max(ts)
    grid = np.zeros((hi - lo + 1, len(cs)))
    mask = np.zeros_like(grid, dtype=bool)
    idx = [(r[1] - lo, cs.index(r[0])) for r in rows]
    for (g, j), r in zip(idx, rows, strict=True):
        grid[g, j] = r[3]
        mask[g, j] = True
    sp = pk.shared_phase(np.random.default_rng(seed), grid, mask, s, demeaned=False)
    return np.array([sp[g, j, :] for g, j in idx])


def rank_low(true: float, others: Sequence[float]) -> int:
    """Rank among itself and others, most negative = 1."""
    return 1 + sum(1 for o in others if not math.isnan(o) and o < true)


def verdict(
    f: Fit, r_cal: int, q05: float, aq95: float, halves: tuple[Fit, Fit], nosus: Fit
) -> tuple[bool, list[str]]:
    """Kill-only pass: all of b < 0, t <= -2, calendar rank <= 2 of 41, t below the shared-phase
    null's 5% quantile and |t| above its 95% |t| quantile, both halves b < 0, b < 0 without
    the suspect periods. Returns (pass, the conditions missed)."""
    miss = []
    if not f.b < 0:
        miss.append("sign")
    if not f.t <= -2:
        miss.append("t")
    if not r_cal <= 2:
        miss.append("calendar rank")
    if not (f.t < q05 and abs(f.t) > aq95):
        miss.append("#284 shared-phase")
    if not (halves[0].b < 0 and halves[1].b < 0):
        miss.append("halves")
    if not nosus.b < 0:
        miss.append("suspect periods")
    return (not miss, miss)


# --- reports ---


def power_report(jst: Mapping[str, Panel]) -> str:  # pragma: no cover - needs the cache
    hy = hyper(jst["cpi"])
    y = jg.excess(jst["eq_tr"], jst["bill_rate"])
    d = doses(jst, hy)
    cs = countries(jst)
    ks = keys(cs, y, d, jst["eq_dp"], hy)
    per = {i: sum(1 for k in ks if k[0] == i) for i in cs}
    yrs = sorted({t for _, t in ks})
    rho = acf1_on(d, ks)
    rho2 = acf1_twoway(d, ks)
    lines = [
        f"- countries ({len(cs)}): {', '.join(cs)}",
        f"- gate rows (presence only) {len(ks)}; outcome years {yrs[0]} .. {yrs[-1]} ({len(yrs)} "
        f"distinct); per country: " + ", ".join(f"{i} {n}" for i, n in per.items()),
        f"- dose pooled lag-1 acf (gate dose years) {rho:+.3f}; after country and year means "
        f"{rho2:+.3f}",
    ]
    pairs = (("dose acf (central, triage's rule)", rho), ("two-way-demeaned dose acf", rho2))
    for name, r in pairs:
        ne = cap(ks, r)
        lines.append(
            f"- N_eff cap with {name} {r:.3f}: {ne:.0f}; power IR 0.15 / 0.30 / 0.50: "
            f"{power(0.15, ne):.3f} / {power(0.30, ne):.3f} / {power(0.50, ne):.3f}"
        )
    return "\n".join(lines)


def main(argv: Sequence[str]) -> None:  # pragma: no cover - needs the cache
    cmd = argv[1] if len(argv) > 1 else ""
    jst = load()
    if cmd == "power":
        print(power_report(jst))
        return
    if cmd == "run":
        from investratexc1_run import run

        text = run(jst)
        OUT.parent.mkdir(exist_ok=True)
        OUT.write_text(text)
        print(text)
        return
    raise SystemExit("usage: investratexc1.py power|run")


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv)
