"""Lane gate-null-6, Part B: the gate rows of the older single-series gates (W19 .. W51).

For the regime-shift diagnostic (`gatenull6.py`, card `research/cards/gate-null-6.md`) each
gate's rows are rebuilt exactly as its main fit used them (the true calendar, not placebos),
with the gate's own module: per row the dose (card) date, the dose and the outcome y as fitted.
Every gate is refitted with its own fit function and must reproduce its stored true t to two
decimals; a gate that cannot be rebuilt from the cache, or whose t does not match, is listed
with the reason instead.

    from gatenull6_rows import load_old
    gates, skipped = load_old()   # needs the cache (GRIMSTRADE_DATA) and research/data bars

Row dates: daily and weekly gates use the gate's own row date (TLT day, COT Tuesday, H.4.1
Wednesday, GPR Monday, Friday); monthly gates the first day of the dose (card) month; W24 the
first day of the survey quarter. Multi-asset gates give one row per (date, asset).
"""

from __future__ import annotations

import contextlib
import math
import os
import sys
from collections.abc import Callable, Hashable, Iterator, Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
from snaps import (  # noqa: E402
    FED_H41_PIN,
    PHILLY_SPF_PIN,
    p8path,  # noqa: E402
)

TOL = 0.01  # rebuilt t must be within this of the stored (two-decimal) t


@dataclass
class GateRows:
    gid: str
    name: str
    sign: int  # predicted sign of b: +1 or -1
    dates: list[date]
    dose: np.ndarray
    y: np.ndarray
    stored_t: float
    rebuilt_t: float
    note: str = ""


def mdate(m: int) -> date:
    """Month index (12 * year + month - 1) -> first day of that month."""
    return date(m // 12, m % 12 + 1, 1)


def qdate(q: int) -> date:
    """Quarter index (4 * year + quarter - 1) -> first day of that quarter."""
    return date(q // 4, 3 * (q % 4) + 1, 1)


# ------------------------------------------------------------------ capture of the fitted rows


@dataclass
class _Call:
    cols: list[np.ndarray]
    y: np.ndarray
    period: np.ndarray


@contextlib.contextmanager
def _capture() -> Iterator[list[_Call]]:  # pragma: no cover - needs the cache
    """Record every `wide11_events.ols_dk` call (the shared Driscoll-Kraay / Newey-West fit of
    most gates) while the gate's own fit runs."""
    import wide11_events as e11

    calls: list[_Call] = []
    orig = e11.ols_dk

    def rec(
        cols: Sequence[np.ndarray], y: np.ndarray, week: np.ndarray, lags: int
    ) -> tuple[np.ndarray, np.ndarray, int]:
        calls.append(_Call([np.asarray(c, dtype=float) for c in cols], np.asarray(y), week))
        return orig(cols, y, week, lags)

    e11.ols_dk = rec
    try:
        yield calls
    finally:
        e11.ols_dk = orig


def _rows(
    call: _Call, j: int, keys: Sequence[date] | None = None, to_date: Callable[[int], date] = mdate
) -> tuple[list[date], np.ndarray, np.ndarray]:
    """(dates, dose, y) of the rows `ols_dk` kept (no NaN in any column or y); regressor j is
    the dose. `keys` gives each input row's date in the fit's own row order; without it the
    period index is a month (or `to_date`'s) index."""
    x = np.column_stack(call.cols)
    ok = ~(np.isnan(x).any(axis=1) | np.isnan(call.y))
    if keys is not None:
        if len(keys) != len(call.y):
            raise ValueError(f"row keys {len(keys)} vs fitted rows {len(call.y)}")
        dates = [k for k, o in zip(keys, ok, strict=True) if o]
    else:
        dates = [to_date(int(p)) for p, o in zip(call.period, ok, strict=True) if o]
    return dates, call.cols[j][ok], call.y[ok]


def _harness() -> Any:  # pragma: no cover - needs the cache
    import harness

    return harness


def _one(calls: list[_Call]) -> _Call:
    if len(calls) != 1:
        raise RuntimeError(f"expected one fit call, saw {len(calls)}")
    return calls[0]


def _check(g: GateRows) -> GateRows:
    if not math.isfinite(g.rebuilt_t) or abs(g.rebuilt_t - g.stored_t) > TOL:
        raise ValueError(f"t mismatch: rebuilt {g.rebuilt_t:+.4f} vs stored {g.stored_t:+.2f}")
    if not (len(g.dates) == len(g.dose) == len(g.y)):
        raise ValueError("row arrays differ in length")
    return g


# ------------------------------------------------------------------ W19 .. W24 (fit in main)


def w19() -> GateRows:  # pragma: no cover - needs the cache
    import wide9_enso as w9
    import wide9_events as ev

    if not w9.ONI.exists():
        raise FileNotFoundError(
            "ONI file research/data/oni/oni.ascii.txt (gitignored, wide-9 lane) not in this "
            "worktree, and not in the shared cache"
        )
    oni = ev.parse_oni(w9.ONI.read_text())
    dbc = w9.Series("DBC")
    ds, xs, ys = [], [], []
    for m in ev.months(*w9.GATE):  # the loop of w9.points (true calendar, k = 0)
        x = ev.dose(oni, m, 0)
        y = ev.horizon_return(dbc.days, dbc.logc, m, w9.H, _harness().TRAIN_LAST_BAR)
        if not (math.isnan(x) or math.isnan(y)):
            ds.append(date(m[0], m[1], 1))
            xs.append(x)
            ys.append(y)
    x_a, y_a = np.array(xs), np.array(ys)
    xp, yp = w9.points(dbc, oni, w9.GATE)
    if not (np.array_equal(xp, x_a) and np.array_equal(yp, y_a)):
        raise RuntimeError("rows differ from wide9_enso.points")
    _b, t = w9.fit(x_a, y_a)
    note = "DBC, decision month m (x = ONI of the season ending m-1, y = 6-month return after m)"
    return GateRows("W19", "enso-commodity", 1, ds, x_a, y_a, -0.92, t, note)


def w20() -> GateRows:  # pragma: no cover - needs the cache
    import wide10_events as ev
    import wide10_fedflow as w10

    ops = w10.operations()
    if not ops:
        raise FileNotFoundError(
            "NY Fed operation files research/data/nyfed/ (gitignored, wide-10 lane) not in this "
            "worktree, and not in the shared cache"
        )
    tlt = w10.Series("TLT")
    x = ev.dose_series(tlt.days, ev.daily_par(ops, 20, None))
    g = tlt.mask(w10.GATE)
    _b, t, _n = w10.fit(x, tlt.oc, g)
    ok = g & ~(np.isnan(x) | np.isnan(tlt.oc))
    ds = [d for d, o in zip(tlt.days, ok, strict=True) if o]
    return GateRows("W20", "fed-purchase-flow", 1, ds, x[ok], tlt.oc[ok], 0.37, t, "TLT day d")


def w22() -> GateRows:  # pragma: no cover - needs the cache
    import macro
    import wide11_events as ev
    import wide11_hp as w

    folder = macro.cache_root() / "cftc" / "legacy"
    zips = [folder / "deacot1986_2016.zip"] + [folder / f"deacot{y}.zip" for y in range(2017, 2026)]
    hp = ev.read_zips(zips, w.ALL_CODES, w.LAST)
    z = {a: ev.zscores(m) for a, m in hp.items()}
    hist = _harness().load_history("train", syms=list(w.ALL_CODES))
    px = {a: ev.Closes({b.date: b.close for b in bars}) for a, bars in hist.items()}
    assets = w.GATE_ASSETS
    lo, hi = w.GATE
    # wide11_hp.main's nested fit(GATE_ASSETS, true_z), defaults (hold 35, NW 4, controls)
    rs = [(a, t) for a in assets for t in sorted(hp[a]) if lo <= t <= hi]
    y = np.array([ev.outcome(px[a], t, 35, w.LAST) for a, t in rs])
    cols = [np.array([1.0 if a == m else 0.0 for a, _ in rs]) for m in assets]
    cols.append(np.array([z[a].get(t, np.nan) for a, t in rs]))
    cols.append(np.array([ev.past_return(px[a], t, 28) for a, t in rs]))
    cols.append(np.array([ev.past_return(px[a], t, 364) for a, t in rs]))
    week = np.array([w.week_of(t) for _, t in rs])
    with _capture() as calls:
        beta, tt, _n = ev.ols_dk(cols, y, week, 4)
    ds, dose, yy = _rows(_one(calls), len(assets), [t for _, t in rs])
    note = "GLD/TLT/SPY/QQQ pooled, one row per (COT Tuesday, asset); dose = the asset's own z"
    return GateRows("W22", "hedging-pressure", 1, ds, dose, yy, 0.49, float(tt[len(assets)]), note)


def w23() -> GateRows:  # pragma: no cover - needs the cache
    import macro
    import wide11_events as w11
    import wide12_custody as w
    import wide12_events as ev

    h = ev.read_h41(macro.cache_root() / FED_H41_PIN / "H41.zip", ev.SERIES, w.LAST)
    z = w11.zscores(ev.flows(h))
    hist = _harness().load_history("train", syms=w.GATE_ASSETS + w.SHOWN)
    px = {a: w11.Closes({b.date: b.close for b in bars}) for a, bars in hist.items()}
    assets = w.GATE_ASSETS
    lo, hi = w.GATE
    # wide12_custody.main's nested fit(GATE_ASSETS, true_z), defaults (exit 33, NW 4, controls)
    rs = [(a, d) for a in assets for d in sorted(h) if lo <= d <= hi]
    y = np.array([ev.outcome(px[a], d, 33, w.LAST) for a, d in rs])
    cols = [np.array([1.0 if a == m else 0.0 for a, _ in rs]) for m in assets]
    cols.append(np.array([z.get(d, np.nan) for _, d in rs]))
    for back in w.CTRL_DAYS:
        cols.append(np.array([w11.past_return(px[a], d, back) for a, d in rs]))
    week = np.array([w.week_of(d) for _, d in rs])
    with _capture() as calls:
        _beta, tt, _n = w11.ols_dk(cols, y, week, 4)
    ds, dose, yy = _rows(_one(calls), len(assets), [d for _, d in rs])
    note = "TLT/IEF pooled, one row per (H.4.1 Wednesday, asset); same dose for both assets"
    return GateRows("W23", "custody-selling", 1, ds, dose, yy, -1.20, float(tt[len(assets)]), note)


def w24() -> GateRows:  # pragma: no cover - needs the cache
    import macro
    import wide11_events as w11
    import wide12_events as ev
    import wide12_spf as w

    book = macro.cache_root() / PHILLY_SPF_PIN / "Dispersion_1.xlsx"
    d10 = ev.quarter_column(ev.read_xlsx_sheet(book, "CPI10"), "CPI10_D1")
    d10 = {q: v for q, v in d10.items() if ev.entry_target(q) <= w.LAST}
    z10 = ev.zscores_q(d10)
    hist = _harness().load_history("train", syms=w.GATE_ASSETS + w.SHOWN)
    px = {a: w11.Closes({b.date: b.close for b in bars}) for a, bars in hist.items()}
    assets = w.GATE_ASSETS
    lo, hi = w.GATE
    # wide12_spf.main's nested fit(GATE_ASSETS, true_z): no controls, DK by quarter, 1 lag
    rs = [(a, q) for a in assets for q in range(lo, hi + 1)]
    y = np.array([ev.outcome_q(px[a], q, w.LAST) for a, q in rs])
    cols = [np.array([1.0 if a == m else 0.0 for a, _ in rs]) for m in assets]
    cols.append(np.array([z10.get(q, np.nan) for _, q in rs]))
    with _capture() as calls:
        _beta, tt, _n = w11.ols_dk(cols, y, np.array([q for _, q in rs]), 1)
    ds, dose, yy = _rows(_one(calls), len(assets), to_date=qdate)
    note = "TLT/IEF pooled, one row per (survey quarter, asset); date = first day of the quarter"
    return GateRows(
        "W24", "inflation-disagreement", 1, ds, dose, yy, -0.75, float(tt[len(assets)]), note
    )


# ------------------------------------------------------------------ W25, W26 (wide13.Panel.fit)


def _w13_px() -> dict[str, Any]:  # pragma: no cover - needs the cache
    """wide13.main's prices, but unadjusted: the wide-13 run had no research/data/adj files
    (its stored t are reproduced only with raw closes; adjusted TLT / XLF give W25 -1.04 and
    W26 -0.52)."""
    import harness
    import wide13_events as ev

    hist = harness.load_history("train", adjusted=False, syms=["GLD", "TLT", "SPY", "XLF", "IEF"])
    return {a: ev.Closes({b.date: b.close for b in bars}) for a, bars in hist.items()}


def w25() -> GateRows:  # pragma: no cover - needs the cache
    import datawide1 as dw
    import wide11_events as e11
    import wide13 as w
    import wide13_events as ev

    rows = [g for g in dw.read_gpr_xls(dw.snapshot("gpr") / "data_gpr_daily_recent.xls")]
    rows = [g for g in rows if g.day <= w.LAST]
    ends = ev.mondays(date(1985, 1, 7), w.LAST)
    za = e11.zscores(ev.weekly_log_mean({g.day: g.act for g in rows}, ends))
    gate_dates = ev.mondays(date(2005, 1, 3), date(2025, 10, 6))
    p = w.Panel(_w13_px(), date(2000, 1, 3), 9, 37)
    assets = ["GLD", "TLT"]
    with _capture() as calls:
        _b, t, _n = p.fit(assets, gate_dates, lambda d: za.get(d, np.nan), controls=False)
    keys = [d for _a in assets for d in gate_dates]
    ds, dose, y = _rows(_one(calls), len(assets), keys)
    note = (
        "GLD/TLT pooled, one row per (Monday, asset); same dose for both assets; unadjusted"
        " closes, as the wide-13 run (adjusted TLT gives t -1.04)"
    )
    return GateRows("W25", "act-haven", 1, ds, dose, y, -1.02, t, note)


def w26() -> GateRows:  # pragma: no cover - needs the cache
    import datawide1 as dw
    import wide13 as w
    import wide13_events as ev

    fs = dw.parse_fdic_failures((dw.snapshot("fdic") / "failures.json").read_text())
    fs = [f for f in fs if f.kind in ("FAILURE", "ASSISTANCE")]
    weeks = ev.fridays(date(1990, 1, 5), w.LAST)
    x = ev.failure_dose(((f.day, f.assets_k) for f in fs), weeks, w.LAST)
    gate_dates = ev.fridays(date(2000, 1, 7), date(2025, 10, 3))
    p = w.Panel(_w13_px(), date(2000, 1, 7), 3, 31)
    with _capture() as calls:
        _b, t, _n = p.fit(["XLF"], gate_dates, lambda d: x.get(d, np.nan), controls=True)
    ds, dose, y = _rows(_one(calls), 1, gate_dates)
    note = "XLF, Friday F; unadjusted closes, as the wide-13 run (adjusted XLF gives t -0.52)"
    return GateRows("W26", "failure-premium", 1, ds, dose, y, -0.48, t, note)


# ------------------------------------------------------------------ W27, W28 (wide15.Design.fit)


def _w15_px() -> dict[str, Any]:  # pragma: no cover - needs the cache
    import harness
    import wide13_events as e13

    hist = harness.load_history("train", syms=["SPY", "QQQ", "IWM", "BTC", "ETH"])
    return {a: e13.Closes({b.date: b.close for b in bars}) for a, bars in hist.items()}


def w27() -> GateRows:  # pragma: no cover - needs the cache
    import wide13_events as e13
    import wide15 as w
    import wide15_events as ev

    rolls = w.load_rollcalls()
    weeks = e13.fridays(date(1960, 1, 1), w.LAST)
    dose = ev.workload_dose(ev.weekly_counts(rolls, weeks))
    gate_dates = e13.fridays(date(1994, 2, 4), date(2025, 10, 3))
    d = w.Design(_w15_px(), date(1994, 2, 4), 3, 31)
    pair = [
        lambda t: ev.shifted_pair(dose, t, 0)[0],
        lambda t: ev.shifted_pair(dose, t, 0)[1],
    ]
    with _capture() as calls:
        _b, t, _n = d.fit(["SPY"], gate_dates, pair, controls=True)
    ds, x, y = _rows(_one(calls), 1, gate_dates)
    note = "SPY, Friday F; dose = the Anscombe count x (the session dummy is a second regressor)"
    return GateRows("W27", "congress-workload", 1, ds, x, y, -0.19, t, note)


def w28() -> GateRows:  # pragma: no cover - needs the cache
    import wide13_events as e13
    import wide15 as w
    import wide15_events as ev

    daily = w.load_refunds()
    weeks = e13.fridays(date(2005, 10, 7), w.LAST)
    surprise = ev.refund_surprise(ev.weekly_sums(daily, weeks), ev.year_totals(daily))
    u = ev.runoff(surprise, weeks)
    gate_dates = e13.fridays(date(2008, 1, 4), date(2025, 10, 3))
    d = w.Design(_w15_px(), date(2008, 1, 4), 5, 33)
    assets = ["QQQ", "IWM", "BTC", "ETH"]
    with _capture() as calls:
        _b, t, _n = d.fit(assets, gate_dates, [lambda f: e13.shifted(u, f, 0)], controls=False)
    keys = [f for _a in assets for f in gate_dates]
    ds, x, y = _rows(_one(calls), len(assets), keys)
    note = "QQQ/IWM/BTC/ETH pooled, one row per (Friday, asset); same dose for all assets"
    return GateRows("W28", "refund-runoff", 1, ds, x, y, 1.44, t, note)


# ------------------------------------------------------------------ W29, W30 (wide17.fit)


def _w17_px(syms: Sequence[str], last: date) -> dict[str, Any]:  # pragma: no cover
    import harness
    import wide13_events as e13

    hist = harness.load_history("train", syms=list(syms))
    return {
        s: e13.Closes({b.date: b.close for b in bars if b.date <= last}) for s, bars in hist.items()
    }


def w29() -> GateRows:  # pragma: no cover - needs the cache
    import wide17 as w
    import wide17_events as ev

    px = _w17_px(["SPY"], w.LAST)
    d = ev.temp_dose(w.load_gistemp())
    lo, hi = ev.month_index(date(1993, 2, 1)), ev.month_index(date(2025, 10, 1))
    dose_months = list(range(lo - 2, hi - 1))

    def y(s: str, m: Hashable) -> float:
        return ev.month_return(px[s], int(m) + 1, int(m) + 2, w.LAST)  # type: ignore[call-overload]

    def x(m: Hashable) -> float:
        return ev.shifted_month(d, int(m), 0)  # type: ignore[call-overload]

    def per(m: Hashable) -> int:
        return int(m)  # type: ignore[call-overload, no-any-return]

    with _capture() as calls:
        _b, t, _n = w.fit(["SPY"], dose_months, y, [x], per, 3)
    ds, dose, yy = _rows(_one(calls), 1)
    note = "SPY, dose month m (outcome month m+2)"
    return GateRows("W29", "temperature-premium", 1, ds, dose, yy, 1.63, t, note)


def w30() -> GateRows:  # pragma: no cover - needs the cache
    import wide13_events as e13
    import wide17 as w
    import wide17_events as ev

    px = _w17_px(["SPY"], w.LAST)
    days = w.load_don()
    weeks = e13.fridays(date(2004, 1, 9), w.LAST)
    x = ev.outbreak_dose(ev.weekly_counts(days, weeks))
    gate_dates = e13.fridays(date(2005, 1, 7), date(2025, 9, 26))
    ref = date(2005, 1, 7)

    def y(s: str, f: Hashable) -> float:
        return e13.window_return(px[s], f, 3, 31, 7, w.LAST)  # type: ignore[arg-type]

    def dose(f: Hashable) -> float:
        return e13.shifted(x, f, 0)  # type: ignore[arg-type]

    def per(f: Hashable) -> int:
        return round((f - ref).days / 7)  # type: ignore[operator, no-any-return]

    with _capture() as calls:
        _b, t, _n = w.fit(["SPY"], gate_dates, y, [dose], per, 4)
    ds, xx, yy = _rows(_one(calls), 1, gate_dates)
    return GateRows("W30", "outbreak-premium", 1, ds, xx, yy, 1.68, t, "SPY, Friday F")


# ------------------------------------------------------------------ W32, W33 (parkedgates1.fit)


def w32() -> GateRows:  # pragma: no cover - needs the cache
    import parkedgates1 as w
    import parkedgates1_events as ev
    import wide17_events as e17

    px = _w17_px(["TLT"], w.LAST)
    pdsi = ev.parse_pdsi(w._read(f"climdiv/{w.SNAP}/climdiv-pdsist-v1.0.0-20261105"), w.LAST)
    d = ev.drought_dose(pdsi)
    lo, hi = e17.month_index(date(2002, 7, 1)), e17.month_index(date(2025, 6, 1))
    months = list(range(lo, hi + 1))
    with _capture() as calls:
        _b, t, _n = w.fit(
            ["TLT"],
            months,
            lambda s, m: e17.month_return(px[s], m + 1, m + 4, w.LAST),
            [lambda _s, m: e17.shifted_month(d, m, 0)],
            3,
        )
    ds, x, y = _rows(_one(calls), 1)
    note = "TLT, dose month m (outcome months m+2..m+4)"
    return GateRows("W32", "drought-inflation", -1, ds, x, y, -3.71, t, note)


def w33() -> GateRows:  # pragma: no cover - needs the cache
    import parkedgates1 as w
    import parkedgates1_events as ev
    import wide17_events as e17

    px = _w17_px(["GSPC"], w.LAST)
    recv = ev.parse_p8(w._read(p8path(f"<P8>/{w.SNAP}/{w.RECV}.csv")), w.LAST)
    mv = ev.parse_p8(w._read(p8path(f"<P8>/{w.SNAP}/{w.MV}.csv")), w.LAST)
    s3 = ev.monthly_known(ev.susceptible_dose(recv, mv), 3)
    lo, hi = e17.month_index(date(1965, 1, 1)), e17.month_index(date(2025, 9, 1))
    months = list(range(lo, hi + 1))

    def r(a: str, m: int) -> float:
        return e17.month_return(px[a], m - 1, m, w.LAST)

    def f(a: str, m: int) -> float:
        return ev.fall(r(a, m))

    def s(_a: str, m: int) -> float:
        return e17.shifted_month(s3, m, 0)

    def c(a: str, m: int) -> float:
        return e17.month_return(px[a], m - 13, m - 1, w.LAST)

    # margin_susceptibles' regs(s3): [F x s, F, s, c, F x c]
    cols: list[Callable[[str, int], float]] = [
        lambda a, m: f(a, m) * s(a, m),
        f,
        s,
        c,
        lambda a, m: f(a, m) * c(a, m),
    ]
    with _capture() as calls:
        _b, t, _n = w.fit(["GSPC"], months, lambda a, m: r(a, m + 1), cols, 3)
    ds, x, y = _rows(_one(calls), 1)
    note = (
        "GSPC, decision month m; dose = the tested regressor F(m) x s(m) (this month's fall"
        " times the susceptibles z), not s alone"
    )
    return GateRows("W33", "margin-susceptibles", 1, ds, x, y, 0.05, t, note)


# ------------------------------------------------------------------ W35, W43, W51


def w35() -> GateRows:  # pragma: no cover - needs the cache
    import wide17_events as e17
    import wide21 as w
    import wide21_events as ev

    sn, sh = w.load()
    x = ev.trailing_dose(sn)
    lo = e17.month_index(date(1871, 1, 1))
    months = [m for m in range(lo, max(sh) + 1) if not math.isnan(ev.shiller_return(sh, m, 1))]
    with _capture() as calls:
        _b, t, _n = w.fit(
            months, lambda m: ev.shiller_return(sh, m, 1), lambda m: ev.shifted(x, m, 0), 12
        )
    ds, dose, y = _rows(_one(calls), 1)
    note = "Shiller S&P 500 (monthly averages), dose month m (y = month m+2 over m+1)"
    return GateRows("W35", "solar-max-recession", -1, ds, dose, y, -0.87, t, note)


def w43() -> GateRows:  # pragma: no cover - needs the cache
    import wide26 as w
    import wide26_events as ev

    data = w.load()
    mkt: dict[int, float] = data["mkt"]  # type: ignore[assignment]
    dose: dict[int, float] = data["d361"]  # type: ignore[assignment]
    y = w.ys(data["Food_vw"], mkt, w.GATE)  # type: ignore[arg-type]
    with _capture() as calls:
        _b, t, _n = ev.regress(w.months(w.GATE), y, dose, 3)
    ds, x, yy = _rows(_one(calls), 1)
    note = "French Food minus beta x market, dose month m (outcome months m+2..m+4)"
    return GateRows("W43", "drought-food-margin", -1, ds, x, yy, 0.07, t, note)


def w51() -> GateRows:  # pragma: no cover - needs the cache
    import zipfile

    import wide27
    import wide28
    import wide32 as w

    from grimstrade.cache import cache_root

    root = cache_root()
    vint = w.load_vintages()
    if not vint:
        raise FileNotFoundError("P8 vintage G.19 DTCTLR.M vintages not in the cache")
    first = vint[w.month_end(w.FIRST_E)]
    with zipfile.ZipFile(root / w.FACTORS) as z:
        mkt = wide27.parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / w.DAILY) as z:
        daily = wide28.parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    dose = w.reindex(w.dose_asknown(vint, first, w.mi(1968, 1), w.LAST))
    spec = wide28.Spec(h=12, lags=12, first=w.ROW_FIRST - 1, last=w.ROW_LAST - 1)
    grows = {m: r for m, r in wide28.build(mkt, daily, spec).items() if m in dose}
    _b, t, n = wide28.fit(grows, dose, spec)
    ms = [m for m in sorted(grows) if not math.isnan(dose[m])]
    if len(ms) != n:
        raise RuntimeError(f"rows {len(ms)} vs fitted {n}")
    ds = [mdate(m + 1) for m in ms]  # wide28 row month m' = decision month e - 1
    x = np.array([dose[m] for m in ms])
    y = np.array([grows[m][0] for m in ms])
    note = "French Mkt-RF over e+1..e+12, decision month e (wide28 row month + 1)"
    return GateRows("W51", "card-credit", -1, ds, x, y, -0.42, t, note)


# ------------------------------------------------------------------ all


BUILDERS: tuple[tuple[str, Callable[[], GateRows]], ...] = (
    ("W19", w19),
    ("W20", w20),
    ("W22", w22),
    ("W23", w23),
    ("W24", w24),
    ("W25", w25),
    ("W26", w26),
    ("W27", w27),
    ("W28", w28),
    ("W29", w29),
    ("W30", w30),
    ("W32", w32),
    ("W33", w33),
    ("W35", w35),
    ("W43", w43),
    ("W51", w51),
)


@contextlib.contextmanager
def _env_cache_root() -> Iterator[None]:  # pragma: no cover - needs the cache
    """With GRIMSTRADE_DATA set, every cache-root helper the gate modules use returns it (as
    `macro.cache_root` already does), so a worktree without `local.toml` or
    `research/macro.local.json` still reads the shared cache. Restored on exit."""
    env = os.environ.get("GRIMSTRADE_DATA")
    if not env:
        yield
        return
    import datawide1

    import grimstrade.cache as gc

    root = Path(env).expanduser()
    saved = (gc.cache_root, datawide1.cache_root)

    def fixed(config: Path | None = None) -> Path:
        return root

    gc.cache_root = fixed
    datawide1.cache_root = fixed
    try:
        yield
    finally:
        gc.cache_root, datawide1.cache_root = saved


def load_old() -> tuple[list[GateRows], list[tuple[str, str]]]:  # pragma: no cover - cache
    """(rebuilt gates, [(gid, reason) for gates not rebuilt])"""
    done: list[GateRows] = []
    skipped: list[tuple[str, str]] = []
    with _env_cache_root():
        for gid, build in BUILDERS:
            try:
                done.append(_check(build()))
            except (Exception, SystemExit) as e:  # one gate's failure must not stop the rest
                skipped.append((gid, f"{type(e).__name__}: {e}"))
    return done, skipped


def main() -> None:  # pragma: no cover - needs the cache
    gates, skipped = load_old()
    print("| Gate | rows | first | last | stored t | rebuilt t | note |")
    print("|---|---:|---|---|---:|---:|---|")
    for g in gates:
        print(
            f"| {g.gid} {g.name} | {len(g.y)} | {min(g.dates)} | {max(g.dates)} |"
            f" {g.stored_t:+.2f} | {g.rebuilt_t:+.4f} | {g.note} |"
        )
    for gid, why in skipped:
        print(f"not rebuilt {gid}: {why}")


if __name__ == "__main__":
    main()
