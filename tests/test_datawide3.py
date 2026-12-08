"""Offline tests for research/lib/datawide3.py (data-wide-3 describers) and its fetch list."""

from __future__ import annotations

import importlib
import sys
from datetime import date
from pathlib import Path
from typing import Any

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _mod(name: str) -> Any:
    sys.path.insert(0, str(LIB))
    try:
        return importlib.import_module(name)
    finally:
        sys.path.remove(str(LIB))


dw = _mod("datawide3")
fetch = _mod("datawide3_fetch")


def test_parse_date_formats() -> None:
    assert dw.parse_date(192607) == date(1926, 7, 1)
    assert dw.parse_date("192607.0") == date(1926, 7, 1)
    assert dw.parse_date("19260702") == date(1926, 7, 2)
    assert dw.parse_date("2024-03-31") == date(2024, 3, 31)
    assert dw.parse_date("2024-03-31 00:00:00") == date(2024, 3, 31)
    assert dw.parse_date("1985-01") == date(1985, 1, 1)
    assert dw.parse_date("1940-Q2") == date(1940, 4, 1)
    assert dw.parse_date("12/31/1999") == date(1999, 12, 31)
    assert dw.parse_date(36525.0) == date(1999, 12, 31)  # Excel serial
    for bad in (None, "", ".", "DATE", "abc", True, "201913"):
        assert dw.parse_date(bad) is None


def test_describe_table_spans_and_starts() -> None:
    header = ["DATE", "A", "B", "C"]
    rows = [
        ["notes", None, None, None],
        [190001, 1.0, None, "x"],
        [190002, 2.0, ".", None],
        [190003, 3.0, 0.5, None],
        [190004, None, 0.7, None],
    ]
    s = dw.describe_table("t", header, rows)
    assert s.rows == 4
    assert s.series == 2  # C has no numeric value
    assert (s.first, s.last) == (date(1900, 1, 1), date(1900, 4, 1))
    assert (s.start_min, s.start_max) == (date(1900, 1, 1), date(1900, 3, 1))
    assert s.freq == "monthly"
    assert "2 series" in s.line()


def test_guess_freq() -> None:
    days = [date(2020, 1, d) for d in (1, 2, 3, 6, 7, 8)]
    assert dw.guess_freq(days) == "daily"
    assert dw.guess_freq([date(y, 1, 1) for y in range(1990, 1995)]) == "annual"
    assert dw.guess_freq([date(2020, 1, 1)]) == "?"


def test_find_header_skips_notes() -> None:
    rows = [
        ["Title of the sheet"],
        ["Source: the authors", None],
        ["DATE", "USA", "JPN"],
        ["01/31/1990", 0.1, 0.2],
    ]
    assert dw.find_header(rows) == 2


def test_long_panel_stats() -> None:
    rows = [
        {"c": "usa", "d": "1926-07-31"},
        {"c": "usa", "d": "2025-12-31"},
        {"c": "jpn", "d": "1986-01-31"},
        {"c": "jpn", "d": "bad"},
    ]
    st = dw.long_panel_stats(rows, "c", "d")
    assert st["usa"] == (2, date(1926, 7, 31), date(2025, 12, 31))
    assert st["jpn"] == (2, date(1986, 1, 31), date(1986, 1, 31))


def test_fetch_list_uses_pins_and_unique_names() -> None:
    for name, (pin, files) in fetch.SOURCES.items():
        assert pin.startswith(f"data-wide-3/{name}/"), name
        names = [f for f, _ in files]
        assert len(names) == len(set(names)), name
        for _, url in files:
            assert url.startswith("https://"), url
            assert "yahoo" not in url.lower()


def test_jkp_names_bracketed() -> None:
    fname, url = fetch._jkp("usa", "mkt", "monthly", "vw_cap")
    assert fname == "usa_mkt_monthly_vw_cap.zip"
    assert url.endswith("%5Busa%5D_%5Bmkt%5D_%5Bmonthly%5D_%5Bvw_cap%5D.zip")


def test_done_names_reads_manifest(tmp_path: Path) -> None:
    m = tmp_path / "manifest.jsonl"
    assert fetch.done_names(m) == set()
    m.write_text('{"file": "a.csv", "bytes": 1}\n\n{"file": "b.zip", "bytes": 2}\n')
    assert fetch.done_names(m) == {"a.csv", "b.zip"}


def test_year_month_columns_and_bare_years() -> None:
    assert dw.parse_date(1800.0) == date(1800, 1, 1)
    header = ["Year", "Month", "EQ", None, "FI"]
    rows = [
        [1800.0, 1.0, 0.1, None, None],
        [1800.0, 2.0, 0.2, None, 0.3],
        [1800.0, 3.0, 0.1, None, 0.3],
    ]
    s = dw.describe_table("bsv-like", header, rows)
    assert (s.rows, s.series, s.freq) == (3, 2, "monthly")
    assert (s.first, s.start_max) == (date(1800, 1, 1), date(1800, 2, 1))
    daily = dw.describe_table(
        "epu-like", ["day", "month", "year", "x"], [[1, 1, 1985, 5], [2, 1, 1985, 6]]
    )
    assert (daily.first, daily.last, daily.series) == (date(1985, 1, 1), date(1985, 1, 2), 1)


def test_find_header_with_empty_first_cell() -> None:
    rows = [["Inflation expectations"], [], [None, "Median 1y", "Median 3y"], [201306.0, 3.1, 3.4]]
    assert dw.find_header(rows) == 2
