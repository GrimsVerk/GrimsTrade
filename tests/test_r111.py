"""Offline tests of research/lib/r111.py (R111, W111's replication outside the US)."""

from __future__ import annotations

import io
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import r111  # type: ignore[import-not-found]  # noqa: E402
from wide27 import mi  # type: ignore[import-not-found]  # noqa: E402

M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
STYLES = f"""<styleSheet xmlns="{M}"><fills><fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="gray125"/></fill>
<fill><patternFill patternType="solid"><fgColor rgb="00FFFF00"/></patternFill></fill></fills>
<cellXfs><xf fillId="0"/><xf fillId="2"/></cellXfs></styleSheet>""".encode()


def _sheet(cells: str) -> bytes:
    return f'<worksheet xmlns="{M}"><sheetData>{cells}</sheetData></worksheet>'.encode()


def _is(ref: str, s: str) -> str:
    return f'<c r="{ref}" t="inlineStr"><is><t>{s}</t></is></c>'


def test_parse_epu_sheet_marks_filled_cells_imputed_and_skips_notes() -> None:
    xml = _sheet(
        '<row r="1">' + _is("A1", "Year") + _is("B1", "Month") + _is("C1", "Canada")
        + _is("D1", "Chile") + "</row>"
        '<row r="2"><c r="A2"><v>1997</v></c><c r="B2"><v>1</v></c><c r="C2"><v>100.5</v></c>'
        '<c r="D2" s="1"><v>80</v></c></row>'
        '<row r="3"><c r="A3"><v>1997</v></c><c r="B3"><v>2</v></c><c r="C3"><v>90</v></c></row>'
        '<row r="4">' + _is("A4", "Yellow-highlighted entries are imputed") + "</row>"
    )  # fmt: skip
    out = r111.parse_epu_sheet(xml, STYLES)
    assert out["Canada"] == {mi(1997, 1): (100.5, False), mi(1997, 2): (90.0, False)}
    assert out["Chile"] == {mi(1997, 1): (80.0, True)}
    assert r111.series(out["Chile"], imputed=False) == {}
    assert r111.series(out["Chile"], imputed=True) == {mi(1997, 1): 80.0}
    assert r111.series(out["Canada"], False, last=mi(1997, 1)) == {mi(1997, 1): 100.5}


def test_parse_jkp_splits_monthly_and_daily_in_percent() -> None:
    text = (
        "location,name,freq,weighting,direction,n_stocks,n_stocks_min,date,ret\n"
        "can,mkt,monthly,vw_cap,na,10,10,2000-01-31,0.01\n"
        "usa,mkt,monthly,vw_cap,na,10,10,2000-01-31,0.02\n"
        "zaf,mkt,monthly,vw_cap,na,10,10,2000-01-31,0.03\n"
        "can,mkt,daily,vw_cap,na,10,10,2000-01-03,0.001\n"
        "can,mkt,daily,vw_cap,na,10,10,2000-01-04,-0.002\n"
        "can,mkt,daily,vw_cap,na,10,10,2000-01-05,\n"
    )
    mon, day = r111.parse_jkp(io.StringIO(text), ["can", "usa"])
    assert set(mon) == {"can", "usa"}
    assert math.isclose(mon["can"][mi(2000, 1)], 1.0)
    assert np.allclose(day["can"][mi(2000, 1)], [0.1, -0.2])


def _panel(beta: float, seed: int = 1) -> tuple[r111.Panel, r111.Doses]:
    rng = np.random.default_rng(seed)
    panel: r111.Panel = {}
    doses: r111.Doses = {}
    for j, c in enumerate(("aaa", "bbb", "ccc")):
        d = {m: float(rng.normal()) for m in range(200, 500)}
        doses[c] = d
        panel[c] = {
            m: (
                beta * d[m] + 0.5 * j + float(rng.normal()),
                {"c12": float(rng.normal()), "c1": float(rng.normal()), "rv": 0.0},
            )
            for m in range(320, 500)
        }
    return panel, doses


def test_pooled_fit_recovers_a_planted_slope_and_not_a_shifted_one() -> None:
    panel, doses = _panel(0.5)
    b, t, n = r111.pooled_fit(panel, doses, ctrl=("c12", "c1"))
    assert n == 3 * 180
    assert abs(b - 0.5) < 0.15 and t > 5
    b0, t0, _ = r111.pooled_fit(panel, doses, ctrl=("c12", "c1"), shift=25)
    assert abs(t0) < 3
    # extra control and row restriction
    ex = {m: 0.0 if m % 2 else 1.0 for m in range(320, 500)}
    _, _, n2 = r111.pooled_fit(panel, doses, ctrl=(), extra=ex, keep={"aaa": [330, 331]})
    assert n2 == 2 + 2 * 180


def test_pooled_acf1_and_common_rows() -> None:
    d = {"a": {m: float(m % 2) for m in range(10)}, "b": {m: float(m % 2) for m in range(5)}}
    assert math.isclose(r111.pooled_acf1(d), -1.0)
    panel: r111.Panel = {"a": {m: (0.0, {}) for m in range(100, 120)}}
    dz = {"a": {m: 0.0 for m in range(0, 110)}}
    cr = r111.common_rows(panel, dz)
    assert cr["a"] == list(range(103, 110))


def test_verdict_needs_every_condition() -> None:
    assert r111.verdict(0.1, 2.1, 2, 40, gating=False)
    assert not r111.verdict(0.1, 2.1, 2, 40, gating=True)
    assert not r111.verdict(0.1, 1.9, 1, 1, gating=False)
    assert not r111.verdict(-0.1, 2.5, 1, 1, gating=False)
    assert not r111.verdict(0.1, 2.5, 3, 1, gating=False)


def test_surrogate_panels_keep_keys_and_are_deterministic() -> None:
    _, doses = _panel(0.0)
    fam = {c: "phase" for c in doses}
    a = r111.surrogate_panels(doses, list(doses), fam)
    b = r111.surrogate_panels(doses, list(doses), fam)
    assert len(a) == r111.N_SURR
    assert set(a[0]["aaa"]) == set(doses["aaa"])
    assert a[3]["bbb"] == b[3]["bbb"]
    assert a[0]["aaa"] != a[0]["bbb"]
