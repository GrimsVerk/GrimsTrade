"""Lane wide-33, card B: gate W58 `settlement-fails` (research/cards/wide-33b.md; rule pushed
before this script's first run).

Descriptive only: no strategy, no backtest. Train bars only (`harness.load_history("train")`
cuts at 2025-11-10). The cached NY Fed CSV and P8 JSON are untrusted downloads: run with
`python -I`.

Gate W58:  `uv run python -I research/lib/wide33b.py`   (DRY=1: counts only)
Output:    research/results/settlement-fails.md

Pure functions (fails series, segment-wise dose, outcome, par-bond proxy) are tested offline in
tests/test_wide33b.py.
"""

from __future__ import annotations

import bisect
import csv
import json
import math
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gatenull2  # noqa: E402
import wide11_events as w11  # noqa: E402
from snaps import (  # noqa: E402
    latest_dated,
    p8_guard,  # noqa: E402  (P8-origin: reproduction only, p8-slip-2)
    p8path,
)
from wide25 import null_stats  # noqa: E402

RESULTS = Path(__file__).resolve().parents[1] / "results"
DRY = bool(os.environ.get("DRY"))
PD_CSV = "wide-33/nyfed/pd_all.csv"
LAST = date(2025, 11, 10)  # harness.TRAIN_LAST_BAR
CUT = date(2013, 3, 27)  # last week of the old report form
OLD = {"deliver": "PDFASUFDA", "receive": "PDFASUFRA"}
NEW = {"deliver": "PDFTD-USTET", "receive": "PDFTR-USTET"}
BREAKS = (
    date(1998, 1, 28), date(2001, 7, 1), date(2013, 4, 1), date(2015, 1, 1),
    date(2022, 1, 5), date(2024, 7, 3),
)  # fmt: skip
GATE = (date(2004, 3, 17), date(2025, 10, 1))
R58 = (date(1998, 7, 29), date(2004, 2, 4))
WINDOW_WEEKS = 52
MIN_WEEKS = 26
ENTRY, EXIT, LATE = 9, 37, 7  # days after w; the exit bar may be at most LATE days late
CTRL_DAYS = (28, 91, 182, 364)
SHIFTS = tuple(range(27, 106, 2))  # 40 earlier-dose calendars, weeks
N_SURR = 40
SEED, SEED_R = 5858, 5859
LAGS = 4

Series = dict[date, float]


# --- dose ---


def read_pd(text: str, keys: Sequence[str]) -> dict[str, Series]:
    """{key: {as-of date: value}} for the given keys from the NY Fed `all/timeseries.csv`."""
    want = set(keys)
    out: dict[str, Series] = {k: {} for k in keys}
    rd = csv.reader(text.splitlines())
    next(rd, None)
    for r in rd:
        if len(r) >= 3 and r[1] in want and r[2].strip() not in ("", "*"):
            out[r[1]][date.fromisoformat(r[0])] = float(r[2])
    return out


def fails(old: Series, new: Series, cut: date = CUT) -> Series:
    """The old key up to `cut`, the new key after it."""
    out = {d: v for d, v in old.items() if d <= cut}
    out.update({d: v for d, v in new.items() if d > cut})
    return out


def segment(d: date, breaks: Sequence[date] = BREAKS) -> int:
    """Number of series breaks dated on or before d."""
    return bisect.bisect_right(list(breaks), d)


def dose(f: Series, window: int = WINDOW_WEEKS, min_weeks: int = MIN_WEEKS) -> Series:
    """x(w) = ln F(w) minus the mean of ln F over the weeks w - window .. w - 1 (by date: within
    window x 7 days before w) in w's segment; needs min_weeks such weeks and F > 0."""
    ds = sorted(d for d, v in f.items() if v > 0)
    lg = {d: math.log(f[d]) for d in ds}
    out: Series = {}
    for j, d in enumerate(ds):
        lo = bisect.bisect_left(ds, d - timedelta(days=7 * window))
        seg = segment(d)
        past = [lg[p] for p in ds[lo:j] if segment(p) == seg]
        if len(past) >= min_weeks:
            out[d] = lg[d] - sum(past) / len(past)
    return out


# --- outcome ---


def outcome(
    px: w11.Closes, w: date, entry: int = ENTRY, exit_: int = EXIT, last: date = LAST
) -> float:
    """ln(close at the first bar >= w + exit_ / close at the first bar >= w + entry); NaN if a
    bar is missing, the exit bar is more than LATE days late or after `last`."""
    a = px.first_on_or_after(w + timedelta(days=entry))
    b = px.first_on_or_after(w + timedelta(days=exit_))
    if a is None or b is None or b > last or b > w + timedelta(days=exit_ + LATE) or b <= a:
        return math.nan
    return math.log(px.c[b] / px.c[a])


def par_price(c: float, y: float, years: float) -> float:
    """Price per 1 of a semi-annual bond with coupon c and yield y (fractions), `years` to
    maturity (fractional periods allowed)."""
    n = 2 * years
    if abs(y) < 1e-12:
        return 1 + c / 2 * n
    v = 1 / (1 + y / 2)
    return (c / 2) * (1 - v**n) / (y / 2) + v**n


def proxy_closes(yields: Mapping[date, float]) -> w11.Closes:
    """A total-return index of a rolling par 10-year note from daily yields (fractions): each day
    the note bought at par at yesterday's yield is repriced at today's with tau = days/365.25
    less maturity, plus accrued coupon; chained."""
    ds = sorted(yields)
    lvl = {ds[0]: 1.0}
    for a, b in zip(ds, ds[1:], strict=False):
        tau = (b - a).days / 365.25
        c = yields[a]
        lvl[b] = lvl[a] * (par_price(c, yields[b], 10 - tau) + c * tau)
    return w11.Closes(lvl)


def load_ust10y(path: Path) -> dict[date, float]:  # pragma: no cover - needs the cache
    obs = json.loads(path.read_text())["observations"]
    return {
        date.fromisoformat(o["date"]): float(o["value"]) / 100
        for o in obs
        if o["value"] not in (".", "") and date.fromisoformat(o["date"]) <= LAST
    }


# --- fit ---


DoseFn = Callable[[date], float]


def weeks_between(lo: date, hi: date, dose_dates: Sequence[date]) -> list[date]:
    return [d for d in dose_dates if lo <= d <= hi]


def fit(
    px: w11.Closes,
    weeks: Sequence[date],
    xf: DoseFn,
    entry: int = ENTRY,
    exit_: int = EXIT,
    lags: int = LAGS,
    controls: bool = True,
) -> tuple[float, float, int]:
    """(b in % per unit of x, NW t over weeks, rows) of 100 y ~ x [+ four past returns] + 1."""
    y = np.array([100.0 * outcome(px, w, entry, exit_) for w in weeks])
    cols = [np.ones(len(weeks)), np.array([xf(w) for w in weeks])]
    if controls:
        for back in CTRL_DAYS:
            cols.append(
                np.array([w11.past_return(px, w + timedelta(days=entry - 1), back) for w in weeks])
            )
    wk = np.array([round((w - BREAKS[0]).days / 7) for w in weeks])
    beta, tt, n = w11.ols_dk(cols, y, wk, lags)
    return float(beta[1]), float(tt[1]), n


def getter(s: Mapping[date, float]) -> DoseFn:
    """w -> s[w], NaN where missing."""
    return lambda w: s.get(w, math.nan)


def rank_low(true: float, others: Sequence[float]) -> int:
    return 1 + sum(o < true for o in others if not math.isnan(o))


def passes(b: float, t: float, r_shift: int, r_surr: int | None) -> bool:
    """b < 0, t <= -2, -t rank <= 2 of 41 shifted and (when gating) of 41 surrogates."""
    return b < 0 and t <= -2 and r_shift <= 2 and (r_surr is None or r_surr <= 2)


def fmt(v: float, d: int = 2) -> str:
    return "nan" if math.isnan(v) else f"{v:+.{d}f}"


def spread(ns: Mapping[str, float]) -> str:
    return (
        f"SD {ns['sd']:.2f}, share |t| >= 2 {ns['share2']:.0%}, 5/50/95% {ns['q05']:+.2f} / "
        f"{ns['q50']:+.2f} / {ns['q95']:+.2f}, extremes {ns['min']:+.2f} / {ns['max']:+.2f}"
    )


def main() -> None:  # pragma: no cover - needs the cache
    import harness
    import macro

    root = macro.cache_root()
    raw = read_pd((root / PD_CSV).read_text(), [*OLD.values(), *NEW.values()])
    f = fails(raw[OLD["deliver"]], raw[NEW["deliver"]])
    x = dose(f)
    xd = sorted(x)
    hist = harness.load_history("train", syms=["TLT", "IEF"])
    px = {a: w11.Closes({b.date: b.close for b in bars}) for a, bars in hist.items()}
    tlt = px["TLT"]
    weeks = weeks_between(*GATE, xd)

    def tx(w: date) -> float:
        return x.get(w, math.nan)

    def shifted(k: int) -> DoseFn:
        return lambda w: x.get(w - timedelta(days=7 * k), math.nan)

    xa = np.array([x[d] for d in xd])
    acf = gatenull2.acf1(xa)
    gating = acf >= 0.8
    xg = np.array([x[w] for w in weeks])
    skew = float(((xg - xg.mean()) ** 3).mean() / xg.std() ** 3)
    now = f"{datetime.now(UTC):%Y-%m-%d %H:%M}"
    lines = [f"# W58 `settlement-fails` (wide-33, card B), run {now} UTC", ""]
    lines += ["## Counts (dry run)", ""]
    lines.append(
        f"Fails weeks {len(f)} ({min(f)} .. {max(f)}); dose weeks {len(x)} ({xd[0]} .. {xd[-1]}); "
        f"gate weeks {len(weeks)} ({weeks[0]} .. {weeks[-1]}); lag-1 acf of x (all dose weeks, "
        f"in time order) {acf:+.3f}: surrogate family {'GATES' if gating else 'shown only'}; "
        f"skewness of x over gate weeks {skew:+.2f}."
    )
    per_seg: dict[int, int] = {}
    for d in xd:
        per_seg[segment(d)] = per_seg.get(segment(d), 0) + 1
    lines.append(
        "Dose weeks per segment: "
        + ", ".join(f"{BREAKS[s - 1]}: {n}" for s, n in sorted(per_seg.items()))
        + "."
    )
    ok_rows = sum(
        not math.isnan(
            outcome(tlt, w) + sum(w11.past_return(tlt, w + timedelta(days=8), b) for b in CTRL_DAYS)
        )
        for w in weeks
    )
    lines.append(f"Gate rows with outcome and controls: {ok_rows}.")
    mins = min(sum(not math.isnan(shifted(k)(w)) for w in weeks) for k in SHIFTS)
    lines.append(f"Fewest gate weeks with a shifted dose (k up to 105): {mins}.")
    lines.append("")
    if DRY:
        print("\n".join(lines))
        return

    b, t, n = fit(tlt, weeks, tx)
    pt = [fit(tlt, weeks, shifted(k))[1] for k in SHIFTS]
    r_shift = rank_low(t, pt)
    sur = gatenull2.surrogate_doses(x, "iaaft", N_SURR, seed=SEED)
    st = [fit(tlt, weeks, getter(s))[1] for s in sur]
    r_surr = rank_low(t, st)
    ok = passes(b, t, r_shift, r_surr if gating else None)
    sd_x = float(xg.std(ddof=1))
    lines += ["## Gate", ""]
    lines.append(
        f"**b {fmt(b, 3)}% over four weeks per unit of x ({fmt(b * sd_x, 3)}% per SD of x, SD "
        f"{sd_x:.3f}), NW t {fmt(t)}, rows {n}; -t rank {r_shift} of {1 + len(pt)} earlier-dose "
        f"calendars, rank {r_surr} of {1 + len(st)} IAAFT surrogates "
        f"({'gating' if gating else 'shown only'}); gate {'PASS' if ok else 'FAIL'}.**"
    )
    lines.append("")
    lines.append(f"Earlier-dose null (k = 27..105 weeks, odd): {spread(null_stats(pt))}.")
    lines.append(f"IAAFT surrogate null (seed {SEED}): {spread(null_stats(st))}.")
    lines.append("")
    lines.append(
        "Shifted t by k: "
        + ", ".join(f"{k}: {fmt(v)}" for k, v in zip(SHIFTS, pt, strict=True))
        + "."
    )
    lines.append("")

    cells: list[tuple[str, float, float, int]] = [("Gate (TLT, 4 weeks)", b, t, n)]
    cells.append(("1 week (exit w + 16), NW 1", *fit(tlt, weeks, tx, exit_=16, lags=1)))
    cells.append(("13 weeks (exit w + 100), NW 13", *fit(tlt, weeks, tx, exit_=100, lags=13)))
    cells.append(("No controls", *fit(tlt, weeks, tx, controls=False)))
    cells.append(
        ("Entry a week later (w + 16 .. w + 44)", *fit(tlt, weeks, tx, entry=16, exit_=44))
    )
    fr = dose(fails(raw[OLD["receive"]], raw[NEW["receive"]]))
    cells.append(("Fails to receive", *fit(tlt, weeks, lambda w: fr.get(w, math.nan))))
    cells.append(("IEF", *fit(px["IEF"], weeks, tx)))
    dg = latest_dated(
        p8_guard(root / p8path("<P8>/api/latest/H.15 RIFLGFCY10_N.B"), "W58"), ".json"
    )
    ten = proxy_closes(load_ust10y(dg))
    cells.append(("Par 10-year proxy (P8 H.15 RIFLGFCY10_N.B)", *fit(ten, weeks, tx)))
    sub = {
        "Weeks from 2009-05-01 (fails charge)": [w for w in weeks if w >= date(2009, 5, 1)],
        "Without 2008-09-01 .. 2009-04-30": [
            w for w in weeks if not date(2008, 9, 1) <= w <= date(2009, 4, 30)
        ],
        "Without 2020-03-01 .. 2020-06-30": [
            w for w in weeks if not date(2020, 3, 1) <= w <= date(2020, 6, 30)
        ],
        "2004-2014": [w for w in weeks if w.year <= 2014],
        "2015-2025": [w for w in weeks if w.year >= 2015],
    }
    for name, ws in sub.items():
        cells.append((name, *fit(tlt, ws, tx)))
    lines += ["## Shown cells (not gating)", "", "| Cell | b | t | rows |", "|---|---:|---:|---:|"]
    for name, bb, tt, nn in cells:
        lines.append(f"| {name} | {fmt(bb, 3)} | {fmt(tt)} | {nn} |")
    lines.append("")
    if ok:
        lines += ["## R58 (pass only)", ""]
        rw = weeks_between(*R58, xd)
        rb, rt, rn = fit(ten, rw, tx)
        xr = {w: x[w] for w in xd if R58[0] <= w <= R58[1]}
        rs = [
            fit(ten, rw, getter(s))[1]
            for s in gatenull2.surrogate_doses(xr, "iaaft", N_SURR, seed=SEED_R)
        ]
        rr = rank_low(rt, rs)
        verdict = "PASS" if rb < 0 and rt <= -2 and rr <= 2 else "FAIL"
        lines.append(f"R58: b {fmt(rb, 3)}, t {fmt(rt)}, rows {rn}, -t rank {rr} of 41; {verdict}.")
        lines.append("")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "settlement-fails.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
