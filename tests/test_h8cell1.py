"""Offline tests for h8-cell-1: the H.8 release parser (both table layouts), the month sampling,
the archive vintages and the input-match split (made-up values; no network, no real data)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import h8cell1 as h  # type: ignore[import-not-found]  # noqa: E402
import wide60 as w  # type: ignore[import-not-found]  # noqa: E402


def mi(y: int, m: int) -> int:
    return y * 12 + m - 1


def _table(title: str, sub: str, rows: list[list[str]], newer: bool) -> str:
    head = "<tr><th>Account</th><th>2018 Jul</th><th>2019 Jan</th><th>2019 Feb</th>"
    head += "<th>Week ending</th></tr>"
    body = ""
    for r in rows:
        if newer:  # line number in its own cell
            num, lab = r[0].split(" ", 1)
            cells = [num, lab, *r[1:]]
        else:
            cells = r
        body += "<tr>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>"
    return f"<p>{title}</p><p>{sub}</p><table>{head}{body}</table>"


ROWS = [
    ["30 Total assets", "9.0", "9.1", "9.2", "9.3"],
    ["34 Deposits", "12,000.0", "12,100.5", "12,200.0", "12,300.0"],
    ["35 Large time deposits 2", "1,600.0", "1,700.0", "1,750.0", "1,760.0"],
    ["37 Borrowings", "2,000.0", "1,950.0", "1,940.0", "1,930.0"],
]


def _doc(newer: bool, upper: bool = False) -> str:
    t = "Assets and Liabilities of Commercial Banks in the United States 1"
    dom = "Assets and Liabilities of Domestically Chartered Commercial Banks in the United States"
    if upper:
        t, dom = t.upper(), dom.upper()
    other = [[r[0], *["1.0"] * 4] for r in ROWS]
    return (
        _table(
            t, "Percent change at break adjusted, seasonally adjusted, annual rate", other, newer
        )
        + _table(t, "Not seasonally adjusted, billions of dollars", other, newer)
        + _table(dom, "Seasonally adjusted, billions of dollars", other, newer)
        + _table(t, "Seasonally adjusted, billions of dollars", ROWS, newer)
    )


def test_parse_release_takes_the_all_banks_seasonally_adjusted_monthly_columns() -> None:
    for newer in (True, False):
        r = h.parse_release(_doc(newer))
        assert set(r) == {"DEP", "LTD", "BOR"}
        assert r["DEP"] == {mi(2018, 7): 12000.0, mi(2019, 1): 12100.5, mi(2019, 2): 12200.0}
        assert r["LTD"][mi(2019, 2)] == 1750.0  # footnote number stripped, weekly column ignored
        assert r["BOR"][mi(2018, 7)] == 2000.0


def test_parse_release_old_upper_case_layout_and_short_label() -> None:
    doc = _doc(False, upper=True).replace("35 Large time deposits 2", "20 Large time")
    r = h.parse_release(doc)
    assert r["LTD"][mi(2019, 1)] == 1700.0
    assert h.parse_release("<html>no tables</html>") == {}


def test_month_last_picks_the_last_release_in_each_month() -> None:
    text = "﻿" + json.dumps(
        [
            {
                "yearValue": "2019",
                "Months": [
                    {"MonthName": "Aug", "Dates": ["20190802", "20190809", "20190830"]},
                    {"MonthName": "Sep", "Dates": ["20190906", "20190927"]},
                    {"MonthName": "Jul", "Dates": ["20190726"]},
                ],
            }
        ]  # fmt: skip
    )
    ds = h.release_dates(text)
    assert ds[0] == "20190726"
    assert h.month_last(ds, (2019, 8), (2019, 9)) == {mi(2019, 8): "20190830",
                                                      mi(2019, 9): "20190927"}  # fmt: skip


def test_archive_vintage_takes_the_newest_release_printing_each_month() -> None:
    rel = {
        mi(2019, 8): {"DEP": {mi(2019, 6): 1.0, mi(2019, 7): 2.0}},
        mi(2019, 9): {"DEP": {mi(2019, 7): 2.5, mi(2019, 8): 3.0}},
    }
    av = h.archive_vintages(rel, "DEP")
    assert av[mi(2019, 8)] == {mi(2019, 6): 1.0, mi(2019, 7): 2.0}  # no future value
    assert av[mi(2019, 9)] == {mi(2019, 6): 1.0, mi(2019, 7): 2.5, mi(2019, 8): 3.0}
    assert h.printed_by(rel, mi(2019, 9), "DEP") == {mi(2019, 7), mi(2019, 8)}


def test_borrowings_go_to_p8_units_so_the_frozen_share_applies() -> None:
    av = {"LTD": {1: {0: 100.0}}, "DEP": {1: {0: 1000.0}}, "BOR": {1: {0: 50.0}}}
    a = h.as_p8_units(av)
    v = {sid: a[sid][1][0] for sid in a}
    assert len(set(h.P8_IDS.values())) == 3
    assert v[h.P8_IDS["BOR"]] == 50000.0
    assert abs(w.noncore_share(v) - 150.0 / 1050.0) < 1e-12


def test_input_match_splits_printed_and_older_months() -> None:
    p8 = {5: {1: 10.0, 4: 20.0}}
    arch = {5: {1: 10.04, 4: 21.0}}
    st = h.input_match(p8, arch, {5: {4}})
    assert st["printed"] == {"pairs": 1, "equal": 0, "max_rel": 1.0 / 21.0, "at": (5, 4)}
    older = st["older"]
    assert older["pairs"] == 1 and older["equal"] == 1


@pytest.mark.parametrize("flag", [None, "W99", "W53"])
def test_p8_vintages_refused_unless_the_flag_names_w100(
    flag: str | None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """p8-gap-3 (hook-replay-1's finding): the P8 vintage folder is refused before it is listed
    unless GRIMSTRADE_P8_REPRODUCE names W100, the gate h8-cell-1 re-runs; W99 (another gate of
    wide-60's reader) does not pass."""
    import snaps  # type: ignore[import-not-found]  # the module h8cell1 calls (tests may reload it)

    monkeypatch.delenv(snaps.P8_REPRODUCE_ENV, raising=False)
    if flag is not None:
        monkeypatch.setenv(snaps.P8_REPRODUCE_ENV, flag)
    with pytest.raises(snaps.P8QuarantineError):
        h.p8_vintages(tmp_path)


def test_p8_vintages_read_with_w100(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GRIMSTRADE_P8_REPRODUCE", "W100")
    (tmp_path / w.P8V).mkdir(parents=True)
    assert h.p8_vintages(tmp_path) == {}
