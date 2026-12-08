"""Lane policy-surprise-1, gate W105 `policy-surprise-drift` (card
research/cards/policy-surprise-1.md, pushed before any number).

Does the long bond keep drifting over days +2 .. +20 after a scheduled FOMC day in the direction
of that day's 2-year Treasury yield change? OLS of the 20-year par bond's excess return over the
window on the day-0 change, HC1 t; placebos: shifted FOMC calendars (S) and same-weekday
non-FOMC days (R), both gating.

    uv run python -I research/lib/polsurp1.py dry    # dry run: counts and dose facts, no b or t
    uv run python -I research/lib/polsurp1.py real   # the one real run; writes the results file

Data (cached, nothing downloaded): the US Treasury daily par yield curve
(`snaps.TREASURY_CURVE_PIN`), the scheduled FOMC days parsed by survey-2 from the Federal
Reserve Board's calendar pages (`derived/survey-2/fomc.csv`), French daily factors
(`snaps.FRENCH_PIN`) and the cached Yahoo TLT file (`snaps.YAHOO_1D_PIN`, read as it is). No
row after LAST (the last Treasury session before the protocol's train cut) is loaded.
"""

from __future__ import annotations

import csv
import json
import math
import sys
import zipfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import gatenull6  # noqa: E402
import macro  # noqa: E402
import snaps  # noqa: E402

RESULTS = HERE.parent / "results" / "policy-surprise-1.md"
LAST = date(2025, 11, 7)  # last Treasury session before the train cut 2025-11-10
FIRST_YEAR = 1993
CANCELLED = (date(2020, 3, 18),)  # scheduled, cancelled (moved to the unscheduled 2020-03-15)
W0, W1 = 2, 20  # outcome window: days +2 .. +20
SHIFTS = tuple(k for j in range(3, 42, 2) for k in (-j, j))  # 40 shifted calendars
NEAR_S = 2  # family S: a shifted day0 within 2 sessions of a true FOMC day0 is dropped
NEAR_R = 3  # family R: drawn days at least 3 sessions from every true FOMC day0
N_R = 40
SEED_R = 10501
SIGN = -1  # predicted b < 0
CUT = date(2009, 1, 1)  # #272 regime cut


# --------------------------------------------------------------------------- pure functions


def par_price(y: float, coupon: float, years: float) -> float:
    """Price per 1 of face of a semiannual bond with `years` to maturity at yield y (decimals)."""
    n = round(2 * years)
    j = y / 2
    if abs(j) < 1e-12:
        return coupon / 2 * n + 1.0
    disc = (1 + j) ** -n
    return coupon / 2 * (1 - disc) / j + disc


def dur_conv(y: float, years: float, h: float = 1e-4) -> tuple[float, float]:
    """Modified duration and convexity of a par bond (coupon = y) at yield y, by central
    differences (works at zero and negative yields)."""
    p0 = par_price(y, y, years)
    up, dn = par_price(y + h, y, years), par_price(y - h, y, years)
    return -(up - dn) / (2 * h * p0), (up - 2 * p0 + dn) / (h * h * p0)


def excess_returns(
    days: Sequence[date], y: Sequence[float], bill: Sequence[float], years: float
) -> np.ndarray:
    """Daily excess return (percent) of a constant-maturity par bond, session t from t-1:
    carry y(t-1) d/365 - D dy + 0.5 C dy^2 - bill(t-1) d/365; yields in percent. r[0] = NaN."""
    out = np.full(len(days), np.nan)
    for t in range(1, len(days)):
        y0, y1, b0 = y[t - 1] / 100, y[t] / 100, bill[t - 1] / 100
        if not (math.isfinite(y0) and math.isfinite(y1) and math.isfinite(b0)):
            continue
        d = (days[t] - days[t - 1]).days
        dur, conv = dur_conv(y0, years)
        dy = y1 - y0
        out[t] = 100 * (y0 * d / 365 - dur * dy + 0.5 * conv * dy * dy - b0 * d / 365)
    return out


def ffill(x: Sequence[float]) -> np.ndarray:
    out = np.asarray(x, dtype=float).copy()
    for i in range(1, len(out)):
        if not math.isfinite(out[i]):
            out[i] = out[i - 1]
    return out


def cumsum0(r: np.ndarray) -> np.ndarray:
    """Row 0: c[i] = sum of r[1..i] with NaN read as 0 (r[0] ignored); row 1: the number of NaN
    in r[1..i]. `window_sum` returns NaN for a window that holds a NaN."""
    rr = np.asarray(r, dtype=float)[1:]
    bad = ~np.isfinite(rr)
    c = np.zeros((2, len(r)))
    c[0, 1:] = np.cumsum(np.where(bad, 0.0, rr))
    c[1, 1:] = np.cumsum(bad)
    return c


def window_sum(c: np.ndarray, pos: int, a: int, b: int) -> float:
    """Sum of r over sessions pos+a .. pos+b from `cumsum0` (NaN if out of range or a gap)."""
    lo, hi = pos + a - 1, pos + b
    if lo < 0 or hi >= c.shape[1] or c[1, hi] - c[1, lo] > 0:
        return math.nan
    return float(c[0, hi] - c[0, lo])


def ols_hc1(y: Sequence[float], x: Sequence[float], z: np.ndarray | None = None) -> tuple:
    """OLS of y on [1, x, z]; (b, HC1 t of b, n). Rows with any NaN dropped."""
    yy = np.asarray(y, dtype=float)
    xx = np.asarray(x, dtype=float)
    cols = [np.ones(len(yy)), xx]
    if z is not None:
        cols += [np.asarray(c, dtype=float) for c in np.atleast_2d(z.T)]
    X = np.column_stack(cols)
    ok = np.isfinite(yy) & np.isfinite(X).all(axis=1)
    X, yy = X[ok], yy[ok]
    n, k = X.shape
    if n <= k + 1:
        return math.nan, math.nan, n
    xtx = np.linalg.inv(X.T @ X)
    beta = xtx @ X.T @ yy
    e = yy - X @ beta
    meat = (X * e[:, None] ** 2).T @ X
    v = xtx @ meat @ xtx * n / (n - k)
    return float(beta[1]), float(beta[1] / math.sqrt(v[1, 1])), n


def shifted(pos: Sequence[int], k: int, true_pos: Sequence[int], n: int, near: int) -> list[int]:
    """Family S: every event moved by k sessions; dropped when within `near` sessions of a true
    FOMC day0, or when day -1 or day +W1 falls outside the n loaded sessions."""
    tp = np.asarray(sorted(true_pos))
    out = []
    for p in pos:
        q = p + k
        if q - 1 < 0 or q + W1 > n - 1:
            continue
        if np.abs(tp - q).min() <= near:
            continue
        out.append(q)
    return out


def weekday_draws(
    pos: Sequence[int],
    days: Sequence[date],
    true_pos: Sequence[int],
    n_draws: int,
    seed: int,
    near: int = NEAR_R,
) -> tuple[list[list[int]], int]:
    """Family R: per draw, each event replaced by a session of the same year and weekday, drawn
    without replacement inside the draw, at least `near` sessions from every true FOMC day0,
    with day -1 and day +W1 loaded. A year short of candidates borrows from the nearest year
    (smallest abs year gap, earlier first). Returns (draws, shortfall count over all draws)."""
    rng = np.random.default_rng(seed)
    tp = np.asarray(sorted(true_pos))
    n = len(days)
    pool: dict[tuple[int, int], list[int]] = {}
    for i, d in enumerate(days):
        if i - 1 < 0 or i + W1 > n - 1 or np.abs(tp - i).min() < near:
            continue
        pool.setdefault((d.year, d.weekday()), []).append(i)
    years = sorted({y for y, _ in pool})
    draws, short = [], 0
    for _ in range(n_draws):
        left = {key: list(v) for key, v in pool.items()}
        out = []
        for p in pos:
            y, w = days[p].year, days[p].weekday()
            order = sorted(years, key=lambda yr, y=y: (abs(yr - y), yr))
            for yr in order:
                cand = left.get((yr, w), [])
                if cand:
                    if yr != y:
                        short += 1
                    out.append(cand.pop(int(rng.integers(len(cand)))))
                    break
        draws.append(sorted(out))
    return draws, short


def rank_pred(t: float, placebo: Sequence[float], sign: int) -> int:
    """1 + number of finite placebo t at least as extreme on the predicted side."""
    p = np.asarray([v for v in placebo if math.isfinite(v)])
    return int(1 + ((p <= t).sum() if sign < 0 else (p >= t).sum()))


def null_text(ts: Sequence[float]) -> str:
    a = np.asarray([v for v in ts if math.isfinite(v)])
    q = np.quantile(a, [0.05, 0.5, 0.95])
    return (
        f"SD {a.std(ddof=1):.2f}, share abs(t) >= 2 {np.mean(np.abs(a) >= 2):.0%}, "
        f"5/50/95% {q[0]:+.2f} / {q[1]:+.2f} / {q[2]:+.2f}, min {a.min():+.2f}, max {a.max():+.2f}"
    )


def acf1(x: Sequence[float]) -> float:
    a = np.asarray(x, dtype=float)
    a = a[np.isfinite(a)] - np.nanmean(a)
    return float((a[1:] * a[:-1]).sum() / (a * a).sum())


# --------------------------------------------------------------------------- data


@dataclass
class Curve:
    days: list[date]
    y3m: np.ndarray
    y2: np.ndarray
    y10: np.ndarray
    y20: np.ndarray


def _num(s: str | None) -> float:
    s = (s or "").strip()
    return float(s) if s else math.nan


def load_curve(root: Path | None = None) -> Curve:
    base = (root or macro.cache_root()) / snaps.TREASURY_CURVE_PIN
    rows: dict[date, dict[str, str]] = {}
    for yr in range(FIRST_YEAR, LAST.year + 1):
        with (base / f"yield-curve-{yr}.csv").open() as f:
            for r in csv.DictReader(f):
                d = datetime.strptime(r["Date"], "%m/%d/%Y").date()
                if d <= LAST and math.isfinite(_num(r.get("2 Yr"))):
                    rows[d] = r
    days = sorted(rows)
    col = {c: np.array([_num(rows[d].get(c)) for d in days]) for c in ("3 Mo", "2 Yr")}
    col |= {c: np.array([_num(rows[d].get(c)) for d in days]) for c in ("10 Yr", "20 Yr")}
    return Curve(days, ffill(col["3 Mo"]), col["2 Yr"], col["10 Yr"], col["20 Yr"])


def fomc_days(root: Path | None = None) -> list[date]:
    path = (root or macro.cache_root()) / "derived" / "survey-2" / "fomc.csv"
    with path.open() as f:
        return [date.fromisoformat(r["day0"]) for r in csv.DictReader(f)]


def load_french(root: Path | None = None) -> tuple[list[date], np.ndarray]:
    """French daily Mkt-RF (percent), sessions <= LAST."""
    path = (
        (root or macro.cache_root()) / snaps.FRENCH_PIN / "F-F_Research_Data_Factors_daily_CSV.zip"
    )
    z = zipfile.ZipFile(path)
    lines = z.read(z.namelist()[0]).decode("latin1").splitlines()
    days, mkt = [], []
    for line in lines:
        p = [x.strip() for x in line.split(",")]
        if len(p) == 5 and len(p[0]) == 8 and p[0].isdigit():
            d = date(int(p[0][:4]), int(p[0][4:6]), int(p[0][6:]))
            if d <= LAST:
                days.append(d)
                mkt.append(float(p[1]))
    return days, np.array(mkt)


def load_tlt(root: Path | None = None) -> tuple[list[date], np.ndarray]:
    """Cached Yahoo TLT adjusted closes (read as they are), sessions <= LAST."""
    path = (root or macro.cache_root()) / snaps.YAHOO_1D_PIN / "TLT.json"
    r = json.loads(path.read_text())["chart"]["result"][0]
    adj = r["indicators"]["adjclose"][0]["adjclose"]
    days, px = [], []
    for ts, a in zip(r["timestamp"], adj, strict=True):
        d = datetime.fromtimestamp(ts, tz=UTC).date()
        if d <= LAST and a is not None and a > 0:
            days.append(d)
            px.append(float(a))
    return days, np.array(px)


# --------------------------------------------------------------------------- the design


@dataclass
class Design:
    cv: Curve
    pos: dict[date, int]  # session index of each date on the Treasury calendar
    events: list[int]  # gate events (positions)
    true_pos: list[int]  # every scheduled FOMC day0 on the loaded calendar (exclusion set)
    dose2: np.ndarray  # 2-year change at each session
    dose3m: np.ndarray
    c20: np.ndarray  # cumulative daily excess returns
    c10: np.ndarray
    c2: np.ndarray


def build(root: Path | None = None) -> Design:
    cv = load_curve(root)
    pos = {d: i for i, d in enumerate(cv.days)}
    fomc = fomc_days(root)
    true_pos = [pos[d] for d in fomc if d in pos]
    n = len(cv.days)
    events = [
        pos[d]
        for d in fomc
        if d in pos and d not in CANCELLED and pos[d] - 1 >= 0 and pos[d] + W1 <= n - 1
    ]
    d2 = np.full(n, np.nan)
    d2[1:] = np.diff(cv.y2)
    d3 = np.full(n, np.nan)
    d3[1:] = np.diff(cv.y3m)
    r20 = excess_returns(cv.days, cv.y20, cv.y3m, 20)
    r10 = excess_returns(cv.days, cv.y10, cv.y3m, 10)
    r2 = excess_returns(cv.days, cv.y2, cv.y3m, 2)
    return Design(cv, pos, events, true_pos, d2, d3, cumsum0(r20), cumsum0(r10), cumsum0(r2))


def stat(
    ds: Design,
    positions: Sequence[int],
    dose: np.ndarray | None = None,
    c: np.ndarray | None = None,
    window: tuple[int, int] = (W0, W1),
    controls: Callable[[int], Sequence[float]] | None = None,
) -> tuple[float, float, int]:
    """The gate's statistic for a list of day0 positions: (b, HC1 t, n). One code path for the
    true events and every placebo."""
    dose = ds.dose2 if dose is None else dose
    c = ds.c20 if c is None else c
    x = [dose[p] for p in positions]
    y = [window_sum(c, p, *window) for p in positions]
    z = np.array([controls(p) for p in positions]) if controls else None
    return ols_hc1(y, x, z)


def outcome_other(
    ds: Design, days: Sequence[date], r: np.ndarray, positions: Sequence[int]
) -> tuple[list[float], list[float]]:
    """(dose, outcome) for an outcome on another calendar: day0 located on that calendar by date,
    window +2 .. +20 of its own sessions; events whose day0 is not a session there are skipped."""
    idx = {d: i for i, d in enumerate(days)}
    c = cumsum0(r)
    xs, ys = [], []
    for p in positions:
        d0 = ds.cv.days[p]
        if d0 in idx:
            xs.append(float(ds.dose2[p]))
            ys.append(window_sum(c, idx[d0], W0, W1))
    return xs, ys


def placebos(ds: Design) -> tuple[list[list[int]], list[list[int]], int]:
    n = len(ds.cv.days)
    fam_s = [shifted(ds.events, k, ds.true_pos, n, NEAR_S) for k in SHIFTS]
    fam_r, short = weekday_draws(ds.events, ds.cv.days, ds.true_pos, N_R, SEED_R)
    return fam_s, fam_r, short


def regime_line(ds: Design) -> str:
    dates = [ds.cv.days[p] for p in ds.events]
    x = [ds.dose2[p] for p in ds.events]
    y = [window_sum(ds.c20, p, W0, W1) for p in ds.events]
    rf = gatenull6.regime_flag(dates, x, y, SIGN, cut=CUT)
    return gatenull6.dry_run_line("W105", rf, SIGN)


def dry() -> None:
    ds = build()
    ev = ds.events
    x = np.array([ds.dose2[p] for p in ev])
    y = np.array([window_sum(ds.c20, p, W0, W1) for p in ev])
    print(f"sessions {len(ds.cv.days)} {ds.cv.days[0]} .. {ds.cv.days[-1]}")
    print(f"events {len(ev)} {ds.cv.days[ev[0]]} .. {ds.cv.days[ev[-1]]}")
    print(f"finite dose {np.isfinite(x).sum()}, finite outcome {np.isfinite(y).sum()}")
    print(f"dose SD {np.nanstd(x, ddof=1):.3f} pp, acf1 across events {acf1(x):+.3f}")
    print(f"events with abs(dose) >= 0.25: {(np.abs(x) >= 0.25).sum()}")
    print(f"outcome SD {np.nanstd(y, ddof=1):.2f} %")
    fam_s, fam_r, short = placebos(ds)
    ns = [len(s) for s in fam_s]
    nr = [len(s) for s in fam_r]
    print(f"family S events per calendar: min {min(ns)} max {max(ns)}")
    print(f"family R events per draw: min {min(nr)} max {max(nr)}; shortfall {short}")
    print(regime_line(ds))


def real() -> None:
    ds = build()
    ev = ds.events
    b, t, n = stat(ds, ev)
    fam_s, fam_r, short = placebos(ds)
    ts_s = [stat(ds, s)[1] for s in fam_s]
    ts_r = [stat(ds, s)[1] for s in fam_r]
    rk_s, rk_r = rank_pred(t, ts_s, SIGN), rank_pred(t, ts_r, SIGN)
    ok = b < 0 and t <= -2 and rk_s <= 2 and rk_r <= 2
    verdict = "PASS (kill-only, unreplicated)" if ok else "FAIL"
    x = np.array([ds.dose2[p] for p in ev])
    out = [
        "# policy-surprise-1: W105 `policy-surprise-drift`, the real run",
        "",
        "Card `research/cards/policy-surprise-1.md`; written by `research/lib/polsurp1.py real`.",
        "",
        f"- Events {n} ({ds.cv.days[ev[0]]} .. {ds.cv.days[ev[-1]]}); dose SD "
        f"{np.nanstd(x, ddof=1):.3f} pp, acf1 {acf1(x):+.3f}.",
        f"- **Gate: 20-year par bond excess return, days +2 .. +20, on the day-0 2-year change: "
        f"b {b:+.3f} % per pp ({b / 10:+.3f} % per 10 bp), HC1 t {t:+.2f} (predicted b < 0).**",
        f"- Family S (40 shifted calendars, k = +-3 .. +-41 odd): rank {rk_s} of 41; "
        + null_text(ts_s),
        f"- Family R (40 same-weekday draws, seed {SEED_R}; shortfall {short}): rank {rk_r} of 41; "
        + null_text(ts_r),
        f"- **Verdict: {verdict}.**",
        f"- {regime_line(ds)}",
        "",
        "Shift-by-shift t (family S): "
        + ", ".join(f"{k:+d}: {v:+.2f}" for k, v in zip(SHIFTS, ts_s, strict=True)),
        "",
        "## Shown cells (not gating)",
        "",
        "| # | Cell | b (% per pp) | HC1 t | n |",
        "|---|---|---:|---:|---:|",
    ]

    def row(i: str, name: str, r: tuple[float, float, int]) -> None:
        out.append(f"| {i} | {name} | {r[0]:+.3f} | {r[1]:+.2f} | {r[2]} |")

    row("1", "2-year par bond excess return", stat(ds, ev, c=ds.c2))
    row("2", "10-year par bond excess return", stat(ds, ev, c=ds.c10))
    tdays, tpx = load_tlt()
    tr = np.full(len(tdays), np.nan)
    bill_at = {d: ds.cv.y3m[i] for i, d in enumerate(ds.cv.days)}
    last_bill = math.nan
    bills = []
    for d in tdays:
        last_bill = bill_at.get(d, last_bill)
        bills.append(last_bill)
    for i in range(1, len(tdays)):
        dd = (tdays[i] - tdays[i - 1]).days
        tr[i] = 100 * (tpx[i] / tpx[i - 1] - 1) - bills[i - 1] * dd / 365
    t0 = tdays[0]
    ev_tlt = [p for p in ev if ds.cv.days[p + 1] >= t0]
    xs, ys = outcome_other(ds, tdays, tr, ev_tlt)
    row(
        "3",
        f"TLT excess return (cached Yahoo), events from {ds.cv.days[ev_tlt[0]]}",
        ols_hc1(ys, xs),
    )
    fdays, mkt = load_french()
    fr = np.concatenate([[np.nan], mkt[1:]])
    xs, ys = outcome_other(ds, fdays, fr, ev)
    row("4", "US market (French Mkt-RF), no sign predicted", ols_hc1(ys, xs))
    row("5", "dose: 3-month bill change", stat(ds, ev, dose=ds.dose3m))
    for name, lo, hi in (
        ("events 1994-2007", date(1994, 1, 1), date(2007, 12, 31)),
        ("events 2008-2025", date(2008, 1, 1), LAST),
        ("events 2019-2025", date(2019, 1, 1), LAST),
    ):
        row("6", name, stat(ds, [p for p in ev if lo <= ds.cv.days[p] <= hi]))
    big = set(sorted(ev, key=lambda p: -abs(ds.dose2[p]))[:5])
    row("7", "without the 5 largest abs(dose)", stat(ds, [p for p in ev if p not in big]))
    row("8", "window +2 .. +10", stat(ds, ev, window=(2, 10)))

    def ctrl(p: int) -> list[float]:
        return [window_sum(ds.c20, p, -20, -1), ds.cv.y20[p - 1] - ds.cv.y3m[p - 1]]

    row(
        "9",
        "controls: own return -20 .. -1, 20y - 3m spread at day -1",
        stat(ds, ev, controls=ctrl),
    )
    out.append("")
    out.append(
        "Largest abs(dose) events (dropped in cell 7): "
        + ", ".join(f"{ds.cv.days[p]} ({ds.dose2[p]:+.2f})" for p in sorted(big))
    )
    text = "\n".join(out) + "\n"
    RESULTS.write_text(text)
    print(text)


def _main(argv: Mapping[int, str] | Sequence[str]) -> None:
    cmd = argv[1] if len(argv) > 1 else "dry"
    {"dry": dry, "real": real}[cmd]()


if __name__ == "__main__":
    _main(sys.argv)
