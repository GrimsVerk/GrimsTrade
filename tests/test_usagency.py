"""Offline tests for the DOL / Census / EIA loaders (p8-resource-1). Made-up values only."""

from __future__ import annotations

import io
import sys
import zipfile
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import usagency  # type: ignore[import-not-found]  # noqa: E402

DOL = b"""<r539cyNational rundate="1/1/2001">
<week><weekEnded>01/06/2001</weekEnded>
<InitialClaims><NSA>1,111</NSA><SF>100.0</SF><SA>2,222</SA><SA4WK>&#160;</SA4WK></InitialClaims>
</week>
<week><weekEnded>01/13/2001</weekEnded>
<InitialClaims><NSA>3,333</NSA><SF>100.0</SF><SA>&#160;</SA><SA4WK>&#160;</SA4WK></InitialClaims>
</week>
</r539cyNational>"""


def test_dol_seasonal_and_raw() -> None:
    sa = usagency.parse_dol(DOL, seasonal=True)
    nsa = usagency.parse_dol(DOL, seasonal=False)
    assert sa == {date(2001, 1, 6): 2222.0}  # the blank SA week is dropped
    assert nsa == {date(2001, 1, 6): 1111.0, date(2001, 1, 13): 3333.0}


def test_dol_rejects_other_xml() -> None:
    with pytest.raises(ValueError):
        usagency.parse_dol(b"<html/>", seasonal=True)


def test_census_rows_dated_first_of_month() -> None:
    rows = [
        ["New Privately-Owned Housing Units"],
        ["Month", "United States"],
        ["", "Total"],
        ["36892", "12.5", "1"],  # Excel serial for 2001-01-01
        ["36937", "13", "1"],  # 2001-02-15: dated the first of its month
        ["36951", "(NA)"],  # not a number: dropped
        ["Note", "x"],
    ]
    assert usagency.parse_census(rows) == {date(2001, 1, 1): 12.5, date(2001, 2, 1): 13.0}


def test_census_two_rows_one_month_raises() -> None:
    with pytest.raises(ValueError):
        usagency.parse_census([["36892", "1"], ["36922", "2"]])


def test_census_no_rows_raises() -> None:
    with pytest.raises(ValueError):
        usagency.parse_census([["Month", "Total"]])


def _xlsx(sheet: str, rows: list[list[str]]) -> bytes:
    ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    cells = []
    for i, r in enumerate(rows, 1):
        cs = "".join(f'<c r="{"AB"[j]}{i}"><v>{v}</v></c>' for j, v in enumerate(r))
        cells.append(f'<row r="{i}">{cs}</row>')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(
            "xl/workbook.xml",
            f'<workbook xmlns="{ns}" xmlns:r="{rel}"><sheets>'
            f'<sheet name="{sheet}" sheetId="1" r:id="rId1"/></sheets></workbook>',
        )
        z.writestr(
            "xl/_rels/workbook.xml.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>',
        )
        z.writestr(
            "xl/worksheets/sheet1.xml",
            f'<worksheet xmlns="{ns}"><sheetData>{"".join(cells)}</sheetData></worksheet>',
        )
    return buf.getvalue()


def test_load_by_p8_id(tmp_path: Path) -> None:
    snap = "2001-02-01"
    d = tmp_path / "dol-eta" / snap
    d.mkdir(parents=True)
    (d / "claims-us.xml").write_bytes(DOL)
    c = tmp_path / "census-nrc" / snap
    c.mkdir(parents=True)
    (c / "starts_cust.xlsx").write_bytes(_xlsx("Seasonally Adjusted", [["36892", "1500"]]))
    assert usagency.load(tmp_path, snap, "ETA 539 initial claims SA") == {date(2001, 1, 6): 2222.0}
    assert usagency.load(tmp_path, snap, "ETA 539 initial claims NSA")[date(2001, 1, 13)] == 3333.0
    assert usagency.load(tmp_path, snap, "Census NRC starts total SAAR") == {
        date(2001, 1, 1): 1500.0
    }
    with pytest.raises(KeyError):
        usagency.load(tmp_path, snap, "GDP")
