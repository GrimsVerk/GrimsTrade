"""bea-fetch-1: URL guard, request bodies, download form and table parsing (synthetic, offline)."""

from __future__ import annotations

import base64
import importlib
import json
import sys
from pathlib import Path
from urllib.parse import unquote

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

bf = importlib.import_module("beafetch1")


def test_allowed_only_itable_paths_on_apps_bea() -> None:
    assert bf.allowed("https://apps.bea.gov/robots.txt")
    assert bf.allowed("https://apps.bea.gov/iTable/core/data/app/GetSteps")
    assert bf.allowed("https://apps.bea.gov/itable/js/x.js")
    assert not bf.allowed("https://apps.bea.gov/national/Release/TXT/NipaDataA.txt")
    assert not bf.allowed("https://apps.bea.gov/api/data")  # robots allows it, the key rule not
    assert not bf.allowed("http://apps.bea.gov/iTable/")
    assert not bf.allowed("https://www.bea.gov/iTable/")
    assert not bf.allowed("https://apps.bea.gov.example.org/iTable/")


def test_bodies_are_the_pages_json() -> None:
    data = (("categories", "survey"), ("NIPA_Table_List", "5"))
    assert json.loads(bf.steps_body(19, 3, data)) == {
        "appid": 19,
        "steps": [3],
        "data": [["categories", "survey"], ["NIPA_Table_List", "5"]],
    }
    assert json.loads(bf.step_body(10, 2, ())) == {"appid": 10, "stepnum": 2, "data": []}


def test_table_step_data_all_years_and_no_categories_for_fixed_assets() -> None:
    fa = next(t for t in bf.TABLES if t[0] == "fa-7.1-a")
    d = dict(bf.table_step_data(fa))
    assert "categories" not in d
    assert d["Table_List"] == "149" and d["Series"] == "A" and d["Select_all_years"] == "1"
    u = next(t for t in bf.TABLES if t[0] == "underlying-1BU-m")
    assert dict(bf.table_step_data(u))["categories"] == "underlying"


def test_table_list_names_are_unique() -> None:
    names = [t[0] for t in bf.TABLES]
    assert len(names) == len(set(names))


def _cell(cv: str, il: str = "0") -> dict[str, str]:
    return {"CV": cv, "IL": il, "CS": ""}


def _table(quarterly: bool) -> dict[str, object]:
    head = [[_cell("Line"), _cell(""), _cell("1947"), _cell("1947"), _cell("1948")]]
    if quarterly:
        head.append([_cell("Line"), _cell(""), _cell("Q1"), _cell("Q2"), _cell("Q1")])
    rows = [
        [_cell("1"), _cell("Gross investment"), _cell("1,234.5"), _cell("---"), _cell("2.0")],
        [_cell("2"), _cell("Structures", "1"), _cell(""), _cell("(D)"), _cell("")],
    ]
    return {
        "Title": "Table X",
        "Sub_Title": "[Billions of dollars]",
        "Description": "Last Revised on: November 25, 2026",
        "Number_Of_Header_Rows": "2" if quarterly else "1",
        "Number_Of_Columns": "5",
        "Number_Of_Rows": str(len(head) + 2),
        "Number_Of_Footnotes": "",
        "Data_Rows": head + rows,
    }


def test_periods_lines_and_coverage() -> None:
    t = _table(quarterly=True)
    assert bf.periods(t) == ["1947Q1", "1947Q2", "1948Q1"]
    ln = bf.lines(t)
    assert ln[0] == ("1", "Gross investment", 0, [1234.5, None, 2.0])
    assert ln[1][2] == 1 and ln[1][3] == [None, None, None]
    cov = bf.coverage(t)
    assert cov["first"] == "1947Q1" and cov["last"] == "1948Q1"
    assert cov["per_line"]["1 Gross investment"] == ("1947Q1", "1948Q1")
    assert cov["per_line"]["2 Structures"] is None
    assert cov["lines_with_data"] == 1
    assert bf.periods(_table(quarterly=False)) == ["1947", "1947", "1948"]


def test_monthly_periods_are_zero_padded() -> None:
    t = _table(quarterly=True)
    t["Data_Rows"][1][2:] = [_cell("JAN"), _cell("FEB"), _cell("DEC")]  # type: ignore[index]
    assert bf.periods(t) == ["1947M01", "1947M02", "1948M12"]


def test_table_of_and_download_data_round_trip() -> None:
    t = _table(quarterly=True)
    step = {
        "Steps": [
            {"Prompts": [{"UIControl": "Table", "PromtData": json.dumps({"Table": json.dumps(t)})}]}
        ]
    }
    got = bf.table_of(json.dumps(step).encode())
    assert got == t
    back = json.loads(unquote(base64.b64decode(bf.download_data(got)).decode("ascii")))
    assert back["Data_Rows"] == t["Data_Rows"]
    assert back["Number_Of_Columns"] == 5 and back["Number_Of_Footnotes"] is None
    assert list(back)[0] == "Can_Chart" and back["Foot_Notes"] == []


def test_table_of_without_table_raises() -> None:
    with pytest.raises(ValueError):
        bf.table_of(b'{"Steps": [{"Prompts": [{"UIControl": "Tree", "PromtData": "{}"}]}]}')


def test_line_span_counts_inner_gaps_and_unknown_line_raises() -> None:
    t = _table(quarterly=True)
    assert bf.line_span(t, "1") == {
        "label": "Gross investment",
        "first": "1947Q1",
        "last": "1948Q1",
        "n": 2,
        "gaps": 1,
    }
    assert bf.line_span(t, "2")["n"] == 0
    with pytest.raises(KeyError):
        bf.line_span(t, "9")


def test_agree_overlap_and_splice_ratio() -> None:
    a = {"1997M01": 100.0, "1997M02": 102.0, "1996M12": 99.0}
    b = {"1997M01": 100.0, "1997M02": 104.0, "1997M03": 105.0}
    got = bf.agree(a, b)
    assert got["overlap"] == 2 and got["first"] == "1997M01" and got["last"] == "1997M02"
    assert got["differ"] == 1
    assert abs(got["max_abs_log_ratio"] - 0.019418) < 1e-6
    assert bf.agree({}, b)["overlap"] == 0


def test_every_needed_table_is_fetched() -> None:
    stems = {t[0] for t in bf.TABLES}
    for needs in bf.NEEDS.values():
        assert {s for s, _ in needs} <= stems


def test_selected_tables_ignores_stage_names_and_refuses_unknown_words() -> None:
    every = bf.TABLES
    assert bf.selected_tables(["tables"]) == every
    assert bf.selected_tables(["robots", "tables"]) == every  # a stage name is not a stem
    got = bf.selected_tables(["robots", "tables", "nipa-2.6-m"])
    assert [t[0] for t in got] == ["nipa-2.6-m"]
    with pytest.raises(SystemExit):
        bf.selected_tables(["tables", "nipa-2.6"])  # typo: refused, not an empty fetch
