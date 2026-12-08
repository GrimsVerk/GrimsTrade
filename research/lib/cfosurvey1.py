"""Lane cfo-survey-1, gate `cfo-survey` (card pushed before any number:
research/cards/cfo-survey-1.md).

Gate (predicted b < 0, Greenwood and Shleifer 2014): French Mkt-RF over months m+2 .. m+13 on
X(m), the CFO Survey's mean one-year expected S&P 500 return of the latest wave made public by
the end of month m+1, minus the mean of its own survey design (Duke 2001Q4-2019Q4; Richmond /
Atlanta / Duke from 2020Q3). Controls c12, c1, rv (F2: the market's own past year and month up
to entry); NW 12. Gating rows: those whose wave closed in 2012 or later (after Greenwood and
Shleifer's sample), to 2024-08 (French data to 2025-10).

As-known day of a wave (`cfosurvey1_dates`): Duke press-release day 2004-2019; Richmond Fed
release day from 2020; the conservative fallback (last day of the month after the wave's
quarter) where no dated document exists (2001Q4-2003Q4).

The gate, rank and report code is newsunc1's, imported unchanged. Only cached files are read;
no network. Survey values are never printed row by row.

    DRY=1 uv run python -I research/lib/cfosurvey1.py   # dates, dose heads, rho_k, lines
    uv run python -I research/lib/cfosurvey1.py         # the one real run -> results/
"""

from __future__ import annotations

import math
import os
import sys
import zipfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))

from newsunc1 import (  # noqa: E402
    Gate,
    Mon,
    Rows,
    cell,
    dose_head,
    keep,
    m_end,
    m_label,
    result_block,
    run_gate,
)
from wide27 import mi  # noqa: E402
from wide28 import Spec, fit  # noqa: E402

RESULTS = HERE.parent / "results"
DRY = bool(os.environ.get("DRY"))
SHIFTS = tuple(range(25, 104, 2))  # 40 earlier-dose calendars, k months
SEED = 1201
SIGN = -1
GID = "cfo-survey"
GATE_FROM_YEAR = 2012  # waves closed from 2012 (Greenwood-Shleifer's CFO sample ends 2011-12)
LAST_ROW = mi(2024, 8)  # outcome m+2 .. m+13 ends 2025-10 (French data read to 2025-10)
CUTS = (date(2018, 7, 1), date(2020, 7, 1))  # mid-gate-sample; the design change
WORKBOOK = "inputs-wide-1/2026-12-08/richmond-cfo/current_historical_cfo_data.xlsx"
ARCHIVE = "cfo-survey-1/2026-12-08/richmond/archive.html"


@dataclass(frozen=True)
class Wave:
    year: int
    q: int
    design: str  # "duke" (to 2019Q4) or "new" (from 2020Q3)
    e1: float | None  # mean expected S&P 500 return, next 12 months (%)
    e10: float | None  # mean expected average annual return, next 10 years (%)
    closed: date | None
    known: date
    how: str  # "release" (dated document) or "fallback"


def as_known_dose(waves: Sequence[Wave], value: str, first: int, last: int) -> Mon:
    """X(m) for row months first..last: the `value` of the latest wave with known <= end of
    month m+1, minus the mean of that wave's design over the waves known by the end of
    last+1. Rows before any wave is known are left out."""
    horizon = m_end(last + 1)
    used = [w for w in waves if w.known <= horizon and getattr(w, value) is not None]
    means: dict[str, float] = {}
    for d in {w.design for w in used}:
        means[d] = float(np.mean([getattr(w, value) for w in used if w.design == d]))
    out: Mon = {}
    for m in range(first, last + 1):
        cut = m_end(m + 1)
        known = [w for w in used if w.known <= cut]
        if not known:
            continue
        w = max(known, key=lambda w: (w.known, w.year, w.q))
        out[m] = float(getattr(w, value)) - means[w.design]
    return out


def raw_dose(waves: Sequence[Wave], value: str, first: int, last: int) -> Mon:
    """X(m) without the design demeaning (shown cell)."""
    out: Mon = {}
    for m in range(first, last + 1):
        known = [w for w in waves if w.known <= m_end(m + 1) and getattr(w, value) is not None]
        if known:
            w = max(known, key=lambda w: (w.known, w.year, w.q))
            out[m] = float(getattr(w, value))
    return out


def wave_of_row(waves: Sequence[Wave], m: int) -> Wave | None:
    known = [w for w in waves if w.known <= m_end(m + 1) and w.e1 is not None]
    return max(known, key=lambda w: (w.known, w.year, w.q)) if known else None


def staler(waves: Sequence[Wave], months: int) -> list[Wave]:
    """Every wave's as-known day moved to the end of the month `months` later (shown cell)."""
    out = []
    for w in waves:
        k = mi(w.known.year, w.known.month) + months
        out.append(replace(w, known=m_end(k)))
    return out


def add_c24(rows: Rows, mkt: Mapping[int, float]) -> Rows:
    """Add c24 = sum of Mkt-RF over m-22 .. m-11 (the year before c12's window)."""
    out: Rows = {}
    for m, (y, c) in rows.items():
        past = [mkt.get(u) for u in range(m - 22, m - 10)]
        if any(x is None for x in past):
            continue
        out[m] = (y, {**c, "c24": float(sum(x for x in past if x is not None))})
    return out


def ols_nw(x: Sequence[float], y: Sequence[float], lags: int) -> tuple[float, float, int]:
    """Slope and NW t of y on x and a constant (descriptive F2 check)."""
    from gatepower import dk_fit

    xa = np.column_stack([np.asarray(x, float), np.ones(len(x))])
    b, t = dk_fit(xa, np.asarray(y, float), np.arange(len(y)), lags, 0)
    return b, t, len(y)


# ---------------------------------------------------------------------------------- inputs


def excel_day(x: object) -> date | None:
    try:
        v = float(x)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return date(1899, 12, 30) + timedelta(days=int(v))


def _f(x: object) -> float | None:
    try:
        v = float(x)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def read_waves(root: Path) -> tuple[list[Wave], list[str]]:  # pragma: no cover - needs cache
    import cfosurvey1_dates as cd
    from datawide2 import read_xlsx_rows

    wb = root / WORKBOOK
    notes: list[str] = []
    # Duke waves 2004-2020: one archive page per wave, mapped to the workbook's quarter by
    # the page month (April -> Q1; January 2004 is a special survey and is skipped)
    duke = cd.read_waves(root)
    by_q: dict[tuple[int, int], object] = {}
    checks = {"dated": 0, "with a close day": 0, "close in page quarter": 0,
              "release by end of page month": 0}  # fmt: skip
    for w in duke:
        key = cd.page_quarter(w.page)
        if key is None:
            notes.append(f"page {w.page}: special survey, not a quarterly wave (skipped)")
            continue
        if key in by_q:
            notes.append(f"{key}: two archive pages; the later is used")
        by_q[key] = w
        if w.released is not None:
            checks["dated"] += 1
            py, pm = cd.page_month(w.page)
            checks["release by end of page month"] += (
                w.released <= cd.month_after_end(py, pm - 1)
                if pm > 1
                else w.released <= date(py, 1, 31)
            )
            if w.closed is not None:
                checks["with a close day"] += 1
                checks["close in page quarter"] += cd.quarter(w.closed) == key
        if "header year" in w.source:
            notes.append(f"page {w.page}: {w.source.split(' ', 1)[1]}")
    notes.append("checks on dated Duke waves: " + ", ".join(f"{k} {v}" for k, v in checks.items()))
    waves: list[Wave] = []
    old = read_xlsx_rows(wb, "through_Q1_2020")
    h = [str(c) for c in old[0]]
    iy, iq, i1, i10 = h.index("year"), h.index("quarter"), h.index("sp_1_exp"), h.index("sp_10_exp")
    for r in old[1:]:
        y, q = _f(r[iy]), _f(r[iq])
        if y is None or q is None:
            continue
        e1 = _f(r[i1]) if len(r) > i1 else None
        e10 = _f(r[i10]) if len(r) > i10 else None
        if e1 is None and e10 is None:
            continue
        key = (int(y), int(q))
        pw = by_q.get(key)
        if pw is not None and pw.released is not None:  # type: ignore[attr-defined]
            waves.append(
                Wave(*key, "duke", e1, e10, pw.closed, pw.released, "release")  # type: ignore[attr-defined]
            )
        elif pw is not None:
            py, pm = cd.page_month(pw.page)  # type: ignore[attr-defined]
            waves.append(
                Wave(*key, "duke", e1, e10, None, cd.month_after_end(py, pm), "page month + 1")
            )
        else:
            waves.append(Wave(*key, "duke", e1, e10, None, cd.fallback_known(*key), "fallback"))
    # new survey from 2020Q3: close day from the workbook, release day from the archive page
    rel = cd.richmond_releases((root / ARCHIVE).read_text(encoding="utf-8", errors="replace"))
    dates = {}
    for r in read_xlsx_rows(wb, "CFO_survey_dates")[1:]:
        q, y = _f(r[0]), _f(r[1])
        if q is not None and y is not None:
            dates[(int(y), int(q))] = (excel_day(r[2]), excel_day(r[3]))
    new = read_xlsx_rows(wb, "CFO_SP500")
    h = [str(c) for c in new[0]]
    iy, iq, i1, i10 = (h.index(k) for k in ("year", "quarter", "sp_12moexp_2", "sp_10yrexp_2"))
    for r in new[1:]:
        y, q = _f(r[iy]), _f(r[iq])
        if y is None or q is None:
            continue
        key = (int(y), int(q))
        _, closed = dates.get(key, (None, None))
        known = cd.first_on_or_after(rel, closed) if closed else None
        if closed is None or known is None:
            notes.append(f"{key}: no close day or no release after it; wave left out")
            continue
        waves.append(Wave(key[0], key[1], "new", _f(r[i1]), _f(r[i10]), closed, known, "release"))
    waves.sort(key=lambda w: (w.year, w.q))
    return waves, notes


def first_gate_row(waves: Sequence[Wave]) -> int:
    for m in range(mi(2011, 1), LAST_ROW):
        w = wave_of_row(waves, m)
        if w is not None and (w.closed or w.known).year >= GATE_FROM_YEAR:
            return m
    raise ValueError("no gate row")


def step_lines(  # pragma: no cover - needs the cache
    g: Gate, rows: Rows, label: str, horizon: int, t: float | None
) -> str:
    import gatenull6 as g6

    ms = [m for m in sorted(rows) if m in g.dose]
    dates = [g.day(m) for m in ms]
    x = [g.dose[m] for m in ms]
    y = [rows[m][0] for m in ms]
    sq = None if t is None else bool(g.sign * t >= 2)
    sc = g6.regime_step_check(x, y, dates, g.sign, "monthly", horizon, sq)
    rf = g6.regime_flag(dates, x, y, g.sign)
    return f"{label}: {g6.dry_run_line(g.gid, rf, g.sign, step=sc)}"


def dates_block(waves: Sequence[Wave], notes: Sequence[str]) -> list[str]:
    lag = [(w.known - w.closed).days for w in waves if w.closed and w.how == "release"]
    fb = [f"{w.year}Q{w.q}" for w in waves if w.how == "fallback"]
    pm = [f"{w.year}Q{w.q}" for w in waves if w.how == "page month + 1"]
    late = [
        f"{w.year}Q{w.q} ({w.known})"
        for w in waves
        if w.how == "release" and (w.year, (w.known.month - 1) // 3 + 1) != (w.year, w.q)
    ]
    return [
        f"waves with a value: {len(waves)} ({sum(w.design == 'duke' for w in waves)} Duke "
        f"{waves[0].year}Q{waves[0].q} .. 2019Q4, {sum(w.design == 'new' for w in waves)} new "
        f"from 2020Q3)",
        f"dated by a release document: {sum(w.how == 'release' for w in waves)}; archive page "
        f"month + 1 (page, no dated release): {len(pm)} ({', '.join(pm) or '-'}); fallback "
        f"(no page; end of the month after the quarter): {len(fb)} ({', '.join(fb) or '-'})",
        f"days from close to release (waves with both): n {len(lag)}, min {min(lag)}, median "
        f"{int(np.median(lag))}, max {max(lag)}",
        f"waves released after their own quarter: {', '.join(late) or 'none'}",
        *[f"note: {n}" for n in notes],
    ]


def main() -> None:  # pragma: no cover - needs the cache
    from snaps import FRENCH_PIN
    from wide27 import parse_factors
    from wide28 import build, parse_daily

    from grimstrade.cache import cache_root

    root = cache_root()
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_CSV.zip") as z:
        mkt = parse_factors(z.read(z.namelist()[0]).decode("latin-1"))
    with zipfile.ZipFile(root / f"{FRENCH_PIN}/F-F_Research_Data_Factors_daily_CSV.zip") as z:
        daily = parse_daily(z.read(z.namelist()[0]).decode("latin-1"))
    waves, notes = read_waves(root)
    if os.environ.get("DATES"):  # dates only: no survey value, no return
        print("\n".join(dates_block(waves, notes)))
        for w in waves:
            print(f"{w.year}Q{w.q} {w.design} closed {w.closed} known {w.known} ({w.how})")
        return
    first_dose = mi(2001, 1)
    dose = as_known_dose(waves, "e1", first_dose, LAST_ROW)
    g0 = first_gate_row(waves)
    spec = Spec(h=12, lags=12, ctrl=("c12", "c1", "rv"), first=g0, last=LAST_ROW)
    rows = build(mkt, daily, spec)
    g = Gate(GID, GID, rows, dose, SEED, SHIFTS, spec, SIGN, m_label, lambda m: m_end(m + 1))
    full = build(mkt, daily, replace(spec, first=min(dose)))

    # F2 feedback (descriptive): each wave's e1 (design-demeaned) on the market's own excess
    # return over the 12 months before the month the wave closed (or was known).
    means = {d: np.mean([w.e1 for w in waves if w.design == d and w.e1 is not None])
             for d in ("duke", "new")}  # fmt: skip
    fx, fy = [], []
    for w in waves:
        if w.e1 is None:
            continue
        a = w.closed or w.known
        mm = mi(a.year, a.month) - 1
        past = [mkt.get(u) for u in range(mm - 11, mm + 1)]
        if all(p is not None for p in past):
            fx.append(float(sum(p for p in past if p is not None)))
            fy.append(float(w.e1 - means[w.design]))
    fb, ft, fn = ols_nw(fx, fy, 4)
    fcorr = float(np.corrcoef(fx, fy)[0, 1])
    head = [
        *dates_block(waves, notes),
        f"gate rows from {m_label(g0)} (first row whose wave closed in {GATE_FROM_YEAR} or "
        f"later) to {m_label(LAST_ROW)}",
        f"F2 feedback (descriptive, all {fn} waves): e1 on the market's excess return over the "
        f"12 months before the close month: slope {fb:+.4f} per % , NW(4) t {ft:+.2f}, "
        f"corr {fcorr:+.3f}",
        *dose_head(g, CUTS, ("c12", "rv", "c1")),
        step_lines(g, rows, "rule (b), gate (h 12)", 12, None),
        step_lines(g, full, "rule (b), shown cell 1 (all rows, h 12)", 12, None),
    ]
    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = [
            "# cfo-survey-1 dry run (dates, dose, nulls, regime lines; no dose-outcome fit at "
            "shift 0)",
            "",
            f"## Gate `{GID}`",
            "",
            *[f"- {x}" for x in head],
            "",
        ]
        (RESULTS / "cfo-survey-1-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    r = run_gate(g)
    cells: list[str] = []
    tf = fit(full, dose, replace(spec, first=min(dose)))[1]
    cells.append(f"1. all rows {m_label(min(full))} .. {m_label(LAST_ROW)}: {cell(g, full)}")
    cells.append("   " + step_lines(g, full, "rule (b) on cell 1 (descriptive)", 12, tf))
    gs_rows = {m: v for m, v in full.items() if m < g0}
    cells.append(f"2. rows before the gate (waves to 2011, Greenwood-Shleifer's years): "
                 f"{cell(g, gs_rows)}")  # fmt: skip
    cells.append(f"3. no controls (the raw Greenwood-Shleifer regression): "
                 f"{cell(g, spec=replace(spec, ctrl=()))}")  # fmt: skip
    r24 = add_c24(rows, mkt)
    s24 = replace(spec, ctrl=("c12", "c1", "rv", "c24"))
    cells.append(f"4. c24 added (the market's year before c12's window): {cell(g, r24, spec=s24)}")
    s3 = replace(spec, h=3, lags=3)
    cells.append(f"5. horizon 3 months, NW 3: {cell(g, build(mkt, daily, s3), spec=s3)}")
    cells.append(f"6. raw level (no design demeaning): "
                 f"{cell(g, dose=raw_dose(waves, 'e1', first_dose, LAST_ROW))}")  # fmt: skip
    cells.append(f"7. ten-year expectation (design-demeaned): "
                 f"{cell(g, dose=as_known_dose(waves, 'e10', first_dose, LAST_ROW))}")  # fmt: skip
    cells.append(f"8. without rows 2020-01 .. 2021-12: "
                 f"{cell(g, keep(rows, 0, 10**9, (mi(2020, 1), mi(2021, 12))))}")  # fmt: skip
    new_first = min(m for m in rows if (w := wave_of_row(waves, m)) and w.design == "new")
    cells.append(
        f"9. by design: Duke waves (rows {m_label(g0)} .. {m_label(new_first - 1)}): "
        f"{cell(g, keep(rows, g0, new_first - 1))}; new survey (rows {m_label(new_first)} .. "
        f"{m_label(LAST_ROW)}): {cell(g, keep(rows, new_first, LAST_ROW))}"
    )
    late = as_known_dose(staler(waves, 1), "e1", first_dose, LAST_ROW)
    cells.append(f"10. every wave one month staler: {cell(g, dose=late)}")
    out = [
        f"# Gate `{GID}` (cfo-survey-1; card research/cards/cfo-survey-1.md)",
        "",
        "Code `research/lib/cfosurvey1.py`, one real run. Inputs: The CFO Survey current and "
        "historical data (Duke University and the Federal Reserve Banks of Richmond and Atlanta; "
        "non-commercial, credited; file not committed), the survey's own release archive "
        "(dates only), cached French factors. No Yahoo file, no P8 file, no network.",
        "", "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
        "## Gate", "", *[f"- {x}" for x in result_block(g, r)], "",
        "## Shown cells (not gating)", "", *[f"- {x}" for x in cells], "",
        "Earlier-dose t's: " + ", ".join(
            f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
        "",
    ]  # fmt: skip
    (RESULTS / "cfo-survey.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
