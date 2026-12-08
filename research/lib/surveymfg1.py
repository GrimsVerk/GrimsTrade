"""Lane survey-mfg-1, gate `survey-mfg` (card pushed before any number:
research/cards/survey-mfg-1.md).

Gate (predicted b < 0): French Mkt-RF of month m+2 on X(m) = D(m+1), where D(M) is the
Philadelphia Fed Manufacturing Business Outlook Survey's six-months-ahead general-activity
diffusion index, not seasonally adjusted (`gafdfna`, never revised), minus the mean of the same
calendar month in the five previous years. Survey M is released on M's third Thursday, inside
row m+1 = M (wide-28's frame: row m enters at the end of m+1). Controls c12, c1, rv; NW 2. Rows
1973-04 .. 2025-08 (surveys 1973-05 .. 2025-09).

The gate, rank and report code is newsunc1's (wide55's, copied there without P8-reading
imports), imported unchanged. Only cached files are read (inputs-wide-1's survey file,
`snaps.FRENCH_PIN`); no network.

    DRY=1 uv run python -I research/lib/surveymfg1.py   # dose heads, rho_k, regime lines
    uv run python -I research/lib/surveymfg1.py         # the one real run -> results/
"""

from __future__ import annotations

import csv
import io
import os
import sys
import zipfile
from collections.abc import Mapping
from dataclasses import replace
from datetime import date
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
SEED = 7311
YEARS = 5  # same-calendar-month norm over the five previous years
LAST_SURVEY = mi(2025, 9)  # survey 2025-09 -> row 2025-08 -> outcome 2025-10
ROWS = (mi(1973, 4), mi(2025, 8))
CUTS = (date(2009, 1, 1), date(1999, 7, 1))  # #272's cut (with the pre-window line); mid-sample
SIGN = -1
GID = "survey-mfg"
SURVEY_FILE = "inputs-wide-1/2026-12-08/philly-mbos/bos_history.csv"
SERIES = "gafdfna"  # general activity, future, diffusion index, not seasonally adjusted
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
_MON = {m: i for i, m in enumerate(MONTHS)}


def parse_month(s: str) -> int | None:
    """`Mon-YY` (the file's DATE) -> month index; YY >= 68 is 19YY, else 20YY (May-68 ..)."""
    try:
        mon, yy = s.strip().split("-")
        y = int(yy)
    except ValueError:
        return None
    if mon not in _MON or not 0 <= y <= 99:
        return None
    return 12 * (1900 + y if y >= 68 else 2000 + y) + _MON[mon]


def parse_survey(text: str, col: str, last: int = LAST_SURVEY) -> Mon:
    """CSV text with a `DATE` column -> {survey month: value of `col`} for months <= last;
    blank or non-numeric cells are skipped."""
    rd = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    out: Mon = {}
    for r in rd:
        m = parse_month(r.get("DATE") or "")
        try:
            v = float((r.get(col) or "").strip())
        except ValueError:
            continue
        if m is not None and m <= last and np.isfinite(v):
            out[m] = v
    return out


def same_month_gap(g: Mapping[int, float], years: int = YEARS) -> Mon:
    """D(M) = g(M) minus the mean of g(M - 12 j), j = 1 .. years (all needed). Uses only
    months <= M: an as-known seasonal correction of an unadjusted series."""
    out: Mon = {}
    for m in sorted(g):
        past = [g.get(m - 12 * j) for j in range(1, years + 1)]
        if all(p is not None for p in past):
            out[m] = g[m] - float(np.mean([p for p in past if p is not None]))
    return out


def change12(g: Mapping[int, float]) -> Mon:
    return {m: v - g[m - 12] for m, v in g.items() if m - 12 in g}


def to_rows(d: Mapping[int, float], lag: int = 1) -> Mon:
    """Survey-month dose -> row dose: X(m) = D(m + lag). lag 1 (the gate): survey M is released
    in row m+1 = M; lag 0 (shown cell 4): survey M before Mkt-RF of M+2."""
    return {m - lag: v for m, v in d.items()}


def survey_cut(lo: int, hi: int, lag: int = 1) -> tuple[int, int]:
    """Survey-month span -> row span."""
    return lo - lag, hi - lag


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
    text = (root / SURVEY_FILE).read_text(encoding="utf-8")
    ser = {c: parse_survey(text, c) for c in (SERIES, "gafdfsa", "cefdfna", "gacdfna")}
    g0 = ser[SERIES]

    dose = to_rows(same_month_gap(g0))
    spec = Spec(h=1, lags=2, ctrl=("c12", "c1", "rv"), first=ROWS[0], last=ROWS[1])
    rows = build(mkt, daily, spec)
    g = Gate(GID, GID, rows, dose, SEED, SHIFTS, spec, SIGN, m_label, lambda m: m_end(m + 1))
    s12 = replace(spec, h=12, lags=12)
    rows12 = build(mkt, daily, s12)
    rc = keep(rows, 0, 10**9)
    corr_c1 = float(np.corrcoef([dose[m] for m in rc], [rc[m][1]["c1"] for m in rc])[0, 1])
    head = [
        f"survey file {m_label(min(g0))} .. {m_label(max(g0))} read to {m_label(LAST_SURVEY)} "
        f"({len(g0)} months of `{SERIES}`); coverage of shown series: "
        + ", ".join(
            f"`{c}` {m_label(min(v))} .. {m_label(max(v))} ({len(v)})"
            for c, v in ser.items()
            if c != SERIES
        ),  # fmt: skip
        "row m reads survey month m+1 (released on its third Thursday, inside row m+1)",
        *dose_head(g, CUTS, ("c12", "rv")),
        f"corr(dose, c1) {corr_c1:+.3f} on gate rows (c1 = Mkt-RF of the release month)",
        step_lines(g, rows, "rule (b), gate (h 1)", 1, None),
        step_lines(g, rows12, "rule (b), shown cell 1 (h 12)", 12, None),
    ]

    RESULTS.mkdir(exist_ok=True)
    if DRY:
        out = [
            "# survey-mfg-1 dry run (dose, nulls, regime lines; no dose-outcome fit at shift 0)",
            "",
            f"## Gate `{GID}`",
            "",
            *[f"- {x}" for x in head],
            "",
        ]
        (RESULTS / "survey-mfg-1-dry.md").write_text("\n".join(out))
        print("\n".join(out))
        return

    r = run_gate(g)
    t12 = fit(rows12, dose, s12)[1]
    cells: list[str] = []
    cells.append(f"1. horizon 12 months, NW 12: {cell(g, rows12, spec=s12)}")
    cells.append("   " + step_lines(g, rows12, "rule (b) on cell 1 (descriptive)", 12, t12))
    cells.append(f"2. no controls: {cell(g, spec=replace(spec, ctrl=()))}")
    a = survey_cut(mi(1973, 5), mi(2003, 2))
    b = survey_cut(mi(2003, 3), mi(2025, 9))
    cells.append(
        f"3. surveys 1973-05 .. 2003-02 (Campbell-Diebold's years): {cell(g, keep(rows, *a))}; "
        f"surveys 2003-03 .. 2025-09 (after their sample): {cell(g, keep(rows, *b))}"
    )
    rows0 = build(mkt, daily, replace(spec, first=ROWS[0] + 1, last=ROWS[1]))
    cells.append(
        "4. outcome one month later (survey M before Mkt-RF of M+2; surveys 1973-05 .. 2025-08): "
        f"{cell(g, rows0, dose=to_rows(same_month_gap(g0), lag=0))}"
    )
    cells.append(f"5. 12-month change: {cell(g, dose=to_rows(change12(g0)))}")
    cells.append(f"6. raw unadjusted level: {cell(g, dose=to_rows(g0))}")
    cells.append(
        f"7. adjusted level `gafdfsa` (revised seasonal factors): "
        f"{cell(g, dose=to_rows(ser['gafdfsa']))}"
    )
    cells.append(
        f"8. future capital expenditures `cefdfna`, same transform: "
        f"{cell(g, dose=to_rows(same_month_gap(ser['cefdfna'])))}"
    )
    cells.append(
        f"9. current general activity `gacdfna`, same transform: "
        f"{cell(g, dose=to_rows(same_month_gap(ser['gacdfna'])))}"
    )
    drops = ((mi(2008, 9), mi(2009, 6)), (mi(2020, 3), mi(2021, 12)))
    cells.append(
        "10. "
        + "; ".join(
            f"without surveys {m_label(lo)} .. {m_label(hi)}: "
            f"{cell(g, keep(rows, 0, 10**9, survey_cut(lo, hi)))}"
            for lo, hi in drops
        )
    )
    out = [
        f"# Gate `{GID}` (survey-mfg-1; card research/cards/survey-mfg-1.md)",
        "",
        "Code `research/lib/surveymfg1.py`, one real run. Inputs: Manufacturing Business Outlook "
        "Survey (Federal Reserve Bank of Philadelphia; informational, educational and research "
        "use; file not committed), cached French factors. No Yahoo file, no P8 file, no network.",
        "", "## Dry run (as pushed before the real run)", "", *[f"- {x}" for x in head], "",
        "## Gate", "", *[f"- {x}" for x in result_block(g, r)], "",
        "## Shown cells (not gating)", "", *[f"- {x}" for x in cells], "",
        "Earlier-dose t's: " + ", ".join(
            f"{k}: {x:+.2f}" for k, x in zip(SHIFTS, r["ts_shift"], strict=True)),  # type: ignore[call-overload]
        "",
    ]  # fmt: skip
    (RESULTS / "survey-mfg.md").write_text("\n".join(out))
    print("\n".join(out))


if __name__ == "__main__":  # pragma: no cover
    main()
