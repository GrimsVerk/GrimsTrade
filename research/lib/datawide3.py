"""Describe the files fetched by research run data-wide-3 (statistics only, no raw rows).

`research/data-wide-3.md` needs, per cached source: tables, series counts, date spans and when
the series start. Several sources are licensed for research use only (JKP: CC BY-NC 4.0;
Baltussen et al.: commercial use needs the authors' consent; AQR: no redistribution), so this
module never prints or writes a data row: `describe_table` reduces a table to counts and dates.

- `parse_date` reads the date labels these files use (YYYYMM, YYYYMMDD, ISO dates, m/d/Y,
  Excel serials, year + month columns are handled by the caller).
- `describe_table(header, rows)` finds the date column, then per series column its first and
  last non-missing date; the summary is `TableStats`.
- `find_header` picks the header row of a sheet that has notes above its table (AQR, BSV).

Raw files are untrusted downloads in the git-ignored cache; xlsx is read with the stdlib reader
of `datawide2` (no macro or formula is evaluated). Run with `python -I`. Nothing here computes a
return statistic or a strategy.
"""

from __future__ import annotations

import re
import statistics
import zipfile
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

from datawide2 import excel_serial

MISSING = {"", ".", "NA", "N/A", "NaN", "nan", "-99.99", "-999", "#N/A", "None"}


def parse_date(x: object) -> date | None:
    """A date from one label cell, or None. A bare year 1600-2099 (January 1), YYYYMM, YYYYMMDD, ISO
    `YYYY-MM-DD` (with or without a time), `m/d/YYYY`, and Excel serials (floats 1..80,000
    that are not YYYYMM-shaped). Monthly labels give the first of the month."""
    if x is None or isinstance(x, bool):
        return None
    if isinstance(x, date):
        return x
    s = str(x).strip()
    if s in MISSING:
        return None
    if re.fullmatch(r"\d+\.0+", s):
        s = s.split(".")[0]
    try:
        if re.fullmatch(r"(1[6-9]|20)\d{2}", s):  # a bare year (before the Excel-serial rule)
            return date(int(s), 1, 1)
        if re.fullmatch(r"(1[6-9]|20)\d{2}(0[1-9]|1[0-2])", s):
            return date(int(s[:4]), int(s[4:]), 1)
        if re.fullmatch(r"(1[6-9]|20)\d{6}", s):
            return date(int(s[:4]), int(s[4:6]), int(s[6:8]))
        m = re.fullmatch(r"((?:1[6-9]|20)\d{2})-Q([1-4])", s)
        if m:
            return date(int(m[1]), 3 * int(m[2]) - 2, 1)
        m = re.match(r"((?:1[6-9]|20)\d{2})-(\d{1,2})(?:-(\d{1,2}))?", s)
        if m:
            return date(int(m[1]), int(m[2]), int(m[3] or 1))
        m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/((?:1[6-9]|20)\d{2})", s)
        if m:
            return date(int(m[3]), int(m[1]), int(m[2]))
        if re.fullmatch(r"\d+(\.\d+)?", s) and 1 <= float(s) < 80_000:
            return excel_serial(float(s))
    except ValueError:
        return None
    return None


def is_value(x: object) -> bool:
    if x is None:
        return False
    if isinstance(x, (int, float)):
        return x == x  # not NaN
    s = str(x).strip()
    if s in MISSING:
        return False
    try:
        float(s.replace(",", ""))
    except ValueError:
        return False
    return True


@dataclass
class TableStats:
    name: str
    rows: int  # rows with a date
    series: int  # columns with at least one value
    first: date | None
    last: date | None
    start_min: date | None  # earliest series start
    start_median: date | None
    start_max: date | None
    freq: str  # "daily", "weekly", "monthly", "quarterly", "annual" or "?"

    def line(self) -> str:
        def d(x: date | None) -> str:
            return x.isoformat() if x else "-"

        return (
            f"{self.name}: {self.rows} dated rows, {self.series} series, {self.freq}, "
            f"{d(self.first)}..{d(self.last)}; series start min {d(self.start_min)}, "
            f"median {d(self.start_median)}, max {d(self.start_max)}"
        )


def guess_freq(dates: Sequence[date]) -> str:
    if len(dates) < 3:
        return "?"
    ds = sorted(set(dates))
    gaps = [(b - a).days for a, b in zip(ds, ds[1:], strict=False)]
    g = statistics.median(gaps)
    for name, lo, hi in (
        ("daily", 1, 4),
        ("weekly", 5, 9),
        ("monthly", 27, 32),
        ("semiannual", 175, 190),
        ("quarterly", 85, 95),
        ("annual", 360, 370),
    ):
        if lo <= g <= hi:
            return name
    return "?"


def _ymd_cols(header: Sequence[object]) -> tuple[int, int | None, int | None] | None:
    """Positions of `year`, `month`, `day` columns (by header name), or None without a year."""
    names = [str(h).strip().lower() if h is not None else "" for h in header]
    if "year" not in names:
        return None
    pos = {n: names.index(n) for n in ("year", "month", "day") if n in names}
    return pos["year"], pos.get("month"), pos.get("day")


def _row_date(
    r: Sequence[object], date_col: int, ymd: tuple[int, int | None, int | None] | None
) -> date | None:
    if ymd is None:
        return parse_date(r[date_col]) if len(r) > date_col else None
    try:
        y, m, d = (int(float(str(r[i]))) if i is not None and i < len(r) else 1 for i in ymd)
        return date(y, m, d)
    except (TypeError, ValueError):
        return None


def describe_table(
    name: str, header: Sequence[object], rows: Sequence[Sequence[object]], date_col: int = 0
) -> TableStats:
    """Counts and dates of one table. The date is built from `year`/`month`/`day` columns when
    the header has a `year` column, else read from `date_col`. Rows without a date are skipped;
    every other column with a numeric value somewhere is one series."""
    ymd = _ymd_cols(header)
    skip = {i for i in ymd if i is not None} if ymd else {date_col}
    dated: list[tuple[date, Sequence[object]]] = []
    for r in rows:
        d = _row_date(r, date_col, ymd)
        if d is not None:
            dated.append((d, r))
    starts: list[date] = []
    for j in range(len(header)):
        if j in skip:
            continue
        ds = [d for d, r in dated if len(r) > j and is_value(r[j])]
        if ds:
            starts.append(min(ds))
    dates = [d for d, _ in dated]
    starts.sort()
    return TableStats(
        name=name,
        rows=len(dated),
        series=len(starts),
        first=min(dates) if dates else None,
        last=max(dates) if dates else None,
        start_min=starts[0] if starts else None,
        start_median=starts[len(starts) // 2] if starts else None,
        start_max=starts[-1] if starts else None,
        freq=guess_freq(dates),
    )


def find_header(rows: Sequence[Sequence[object]], max_rows: int = 60) -> int:
    """Index of the header row: the first row with 2+ filled cells, whose first cell is empty or
    a non-date label (or `Year`), and whose next row starts with a date or a year."""
    for i in range(min(max_rows, len(rows) - 1)):
        r, nxt = rows[i], rows[i + 1]
        filled = [c for c in r if c not in (None, "")]
        if (
            len(filled) >= 2
            and (not r or r[0] in (None, "") or parse_date(r[0]) is None)
            and nxt
            and parse_date(nxt[0]) is not None
        ):
            return i
    raise ValueError("no header row found")


def xlsx_sheet_names(path: Path) -> list[str]:
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
    return [s.get("name", "") for s in wb.findall("m:sheets/m:sheet", ns)]


def long_panel_stats(
    rows: Sequence[dict[str, str]], key: str, date_key: str
) -> dict[str, tuple[int, date | None, date | None]]:
    """Per key value (country, factor, ...) of a long table: (rows, first date, last date)."""
    out: dict[str, tuple[int, date | None, date | None]] = {}
    for r in rows:
        d = parse_date(r.get(date_key))
        k = r.get(key, "")
        n, lo, hi = out.get(k, (0, None, None))
        if d is not None:
            lo = d if lo is None or d < lo else lo
            hi = d if hi is None or d > hi else hi
        out[k] = (n + 1, lo, hi)
    return out
