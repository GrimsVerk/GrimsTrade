"""german-audit-1: parser and audit helpers on synthetic workbooks and notes (offline)."""

from __future__ import annotations

import hashlib
import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "research" / "lib" / "germanstocks.py"


@pytest.fixture(scope="module")
def g() -> ModuleType:
    spec = importlib.util.spec_from_file_location("germanstocks_under_test", PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


NUM, TXT, EMPTY = 2, 1, 0


def sheet(codes: list[str], rows: list[tuple[int, int, list[Any]]]) -> list[list[Any]]:
    """Synthetic sheet: header row, then (MONAT, JAHR, cells) rows; cells are numbers, strings
    or None, typed as xlrd would."""
    out: list[list[Any]] = [[(TXT, "MONAT"), (TXT, "JAHR")] + [(TXT, c) for c in codes]]
    for monat, year, cells in rows:
        row: list[Any] = [(NUM, float(monat)), (NUM, float(year))]
        for c in cells:
            if c is None:
                row.append((EMPTY, ""))
            elif isinstance(c, str):
                row.append((TXT, c))
            else:
                row.append((NUM, float(c)))
        out.append(row)
    return out


def test_parse_sheet_routes_rows_and_converts_decimal_commas(g: ModuleType) -> None:
    log = g.ParseLog()
    rows = sheet(
        ["BBADCA", "BBOTHER"],
        [
            (1, 1880, [100, "101,5"]),
            (2, 1880, [None, "n.a."]),
            (77, 1880, [12, "3,5"]),
            (88, 1880, [0, 6]),
            (99, 1880, [4, None]),
        ],
    )
    a, b = g.parse_sheet("B", "Bank", rows, log)
    assert a.name == "ADCA" and a.industry == "B"
    assert a.prices == {g.ym(1880, 1): 100.0}
    assert b.prices == {g.ym(1880, 1): 101.5}
    assert a.capital == {1880: 12.0} and b.capital == {1880: 3.5}
    assert a.dividend == {1880: 0.0}  # a zero dividend is a value, not missing
    assert a.note == {1880: 4.0}
    assert log.text_converted == 2 and log.text_bad == [("BBOTHER", 1880)]


def test_clean_drops_placeholders_and_checks_repeats(g: ModuleType) -> None:
    log = g.ParseLog()
    rows = sheet(["BE", "KSXXXXXXXX", "MPMANZ", "MPMANZ"], [(1, 1900, [None, None, 5, 5])])
    ss = g.parse_sheet("M", "Papier", rows, log)
    kept, hy = g.clean(ss, {"Papier": "P"})
    assert [s.code for s in kept] == ["MPMANZ"]
    assert {d[0] for d in hy.dropped} == {"BE", "KSXXXXXXXX"}
    assert hy.duplicates == [("MPMANZ", 1, 0)]


def test_home_exchange_prefers_berlin_at_half(g: ModuleType) -> None:
    b = g.Series("B", "BBX", "Bank", prices={k: 1.0 for k in range(10)})
    f = g.Series("F", "FBX", "Bank", prices={k: 1.0 for k in range(20)})
    assert g.home_exchange({"B": b, "F": f}) == "B"
    b.prices = {k: 1.0 for k in range(9)}
    assert g.home_exchange({"B": b, "F": f}) == "F"


def test_build_firms_merges_by_name_code(g: ModuleType) -> None:
    ss = [
        g.Series("B", "BBADCA", "Bank", prices={1: 1.0}, capital={1900: 1.0}),
        g.Series("L", "LBADCA", "Bank", prices={1: 1.0}, capital={1900: 1.0}),
        g.Series("F", "FBNOPRICE", "Bank"),
    ]
    firms = g.build_firms(ss)
    assert set(firms) == {"ADCA"} and set(firms["ADCA"].series) == {"B", "L"}
    c = g.cross_listing_checks(firms["ADCA"])
    assert c["industry_ok"] and c["capital_ok"] and c["dividend_ok"]


def test_stale_runs_and_valid_months(g: ModuleType) -> None:
    base = g.ym(1890, 1)
    px = {base + i: v for i, v in enumerate([10, 11, 11, 12, 12, 12, 13, 14, 15, 16, 17, 18])}
    assert g.equal_runs(px) == [(base + 1, 2), (base + 3, 3)]
    assert g.stale_months(px) == {base + 2, base + 4, base + 5}
    v = g.valid_months(px)
    assert v == set(px) - {base + 3, base + 4, base + 5}
    # a year with more than half of its listed months blank or stale is dropped whole
    sparse = {base: 10.0, base + 11: 11.0, base + 12: 12.0}
    assert g.valid_months(sparse) == {base + 12}


def test_eligibility_never_needs_the_holding_month(g: ModuleType) -> None:
    valid = set(range(100, 113))  # 13 valid month-ends 100..112
    e = g.eligible_months(valid)
    assert e == {113}  # held in 113 although 113 has no price (no look-ahead on survival)
    assert g.eligible_months(valid, first_ok=101) == set()


def test_window_start_requires_every_later_month(g: ModuleType) -> None:
    counts = {1: 150, 2: 90, 3: 120, 4: 130}
    assert g.window_start(counts, 1, 4) == 3
    assert g.window_start({1: 150, 2: 150}, 1, 3) is None


NOTES = """\
                         Börsenplatz              Anmerkung
            Name                     Kürzel   Bra.   Frank   Ber-
Anglo Deutsche Bank                ANGLO      B                     H          1889   +6000     12300        1892 Übernahme durch Dresdner Bank, Aktientausch 3:2,
                                                                                                              (ADB:DB)
Rheinische Bahn                    RHEIBAHN   T      F       B                                                1880 verstaatlicht zu 166,5%.
Leipziger Bank                     LEIPBANK   B              B                                                Konkours ab 25.6.1901, Kapitalrückzahlung ca. 65%.
Asbestwerk                         ASBEST     X              B                                                Notiz 1913 eingestellt.
Badische Bank                      BADBANK    B      F       B
"""  # noqa: E501


def test_notes_blocks_and_exit_classes(g: ModuleType) -> None:
    notes = g.parse_notes(NOTES, {"ANGLO", "RHEIBAHN", "LEIPBANK", "ASBEST", "BADBANK"})
    assert set(notes) == {"ANGLO", "RHEIBAHN", "LEIPBANK", "ASBEST", "BADBANK"}
    assert notes["ANGLO"].exchanges == "H" and "(ADB:DB)" in notes["ANGLO"].text
    assert notes["BADBANK"].exchanges == "FB"
    assert g.classify_exit(notes["ANGLO"], 1892, False)[0] == 2
    assert g.classify_exit(notes["RHEIBAHN"], 1883, False)[0] == 6
    assert g.classify_exit(notes["LEIPBANK"], 1901, False)[0] == 5
    cls, info = g.classify_exit(notes["ASBEST"], 1912, False)
    assert cls == 9 and info["stopped"]
    assert g.classify_exit(notes["BADBANK"], 1900, False)[0] == 9
    assert g.classify_exit(None, 1900, False)[0] == 9
    assert g.classify_exit(notes["ANGLO"], 1892, True)[0] == 7


def test_manifest_check_finds_a_changed_file(g: ModuleType, tmp_path: Path) -> None:
    (tmp_path / "a.xls").write_bytes(b"abc")
    (tmp_path / "b.pdf").write_bytes(b"xyz")
    good = hashlib.sha256(b"abc").hexdigest()
    lines = [
        f"m/goethe-de/a.xls | url | t | 3 bytes | sha256 {good} | open",
        f"m/goethe-de/b.pdf | url | t | 3 bytes | sha256 {good} | open",
    ]
    (tmp_path / "MANIFEST.txt").write_text("\n".join(lines))
    assert g.verify_manifest(tmp_path) == ["b.pdf"]
