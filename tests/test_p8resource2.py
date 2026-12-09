"""p8-resource-2: BIS bulk parsing, the P8 reproduction guard, the comparison helpers, offline."""

from __future__ import annotations

import io
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import hhcredit1 as h  # type: ignore[import-not-found]  # noqa: E402
import p8resource2 as p  # type: ignore[import-not-found]  # noqa: E402
import p8resource2_check as chk  # type: ignore[import-not-found]  # noqa: E402

HEAD = (
    "STRUCTURE,STRUCTURE_ID,ACTION,FREQ:Frequency,BORROWERS_CTY:Borrowers' country,"
    "TC_BORROWERS:Borrowing sector,TC_LENDERS:Lending sector,VALUATION:Valuation method,"
    "UNIT_TYPE:Unit type,TC_ADJUST:Adjustment,TIME_PERIOD:Time period or range,"
    "OBS_VALUE:Observation Value,COLLECTION:Collection Indicator\n"
)


def row(cty: str, sector: str, period: str, value: str, unit: str = "770") -> str:
    return (
        f"dataflow,BIS:WS_TC(2.0),I,Q: Quarterly,{cty}: Country,{sector}: Sector,A: All sectors,"
        f"M: Market value,{unit}: Unit,A: Adjusted for breaks,{period},{value},E: End\n"
    )


def test_parse_flat_keys_quarters_and_missing() -> None:
    text = HEAD + "".join(
        [
            row("US", "H", "2025-Q1", "70.5"),
            row("US", "H", "2025-Q2", "71"),
            row("US", "H", "2025-Q3", "NaN"),
            row("US", "H", "2025-Q4", ""),
            row("US", "N", "2025-Q1", "75"),
            row("US", "H", "2025-Q1", "1.5", unit="799"),
            row("DE", "H", "2025", "50"),
        ]
    )
    got = p.parse_flat(io.StringIO(text), [p.tc_key("US", "H"), p.tc_key("DE", "H")])
    assert got[p.tc_key("US", "H")] == {h.qi(2025, 1): 70.5, h.qi(2025, 2): 71.0}
    assert got[p.tc_key("DE", "H")] == {}  # annual period skipped
    assert p.tc_key("US", "N") not in got


def test_keys() -> None:
    assert p.tc_key("AU", "H") == "Q.AU.H.A.M.770.A"
    assert p.tc_key("AU", "N") == "Q.AU.N.A.M.770.A"
    assert p.spp_key("AU") == "Q.AU.R.628"


def test_require_p8_needs_a_gate_that_read_the_copy() -> None:
    with pytest.raises(p.P8QuarantineError):
        p.require_p8("household credit vintages", {})
    with pytest.raises(p.P8QuarantineError):
        p.require_p8("corporate credit vintages", {p.ENV: "W53"})
    with pytest.raises(p.P8QuarantineError):
        p.require_p8("utility patent grants", {p.ENV: "W53,W54"})
    p.require_p8("household credit vintages", {p.ENV: "w53"})
    p.require_p8("corporate credit vintages", {p.ENV: "W50, W54"})
    p.require_p8("real house price vintages", {p.ENV: "W56"})
    p.require_p8("utility patent grants", {p.ENV: "W50"})


def test_reproduce_gates_parsing() -> None:
    assert p.reproduce_gates({p.ENV: " w53 ,W54  W55,"}) == {"W53", "W54", "W55"}
    assert p.reproduce_gates({}) == set()


def test_compare_counts_and_gaps() -> None:
    p8 = {"AA": {0: 1.0, 1: 2.0, 2: 3.0, 4: 5.0}, "BB": {0: 10.0}}
    op = {"AA": {0: 1.0, 1: 2.5, 3: 4.0, 4: 5.0, 9: 1.0}, "BB": {}}
    c = chk.compare(p8, op)
    assert (c["both"], c["p8only"], c["oponly"], c["differ"]) == (3, 2, 1, 1)
    assert c["max_abs"] == pytest.approx(0.5)
    assert c["max_rel"] == pytest.approx(0.25)
    assert c["markets"] == 1


def test_open_on_calendar_uses_p8_calendar_and_open_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(h, "MARKETS", ("AA", "BB"))
    monkeypatch.setattr(h, "LAST_D", h.FIRST_D)
    d = h.FIRST_D
    last = d - 2
    full = {q: float(q) for q in range(d - 40, d + 1)}
    p8v = {q: 0.0 for q in range(last - 12, last + 1)}  # P8 vintage ends at d - 2
    first = {q: 0.0 for q in range(d - 30, d - 2)}
    vint = {
        "AA": {h.qend_date(d): p8v, h.FIRST_VINTAGE: first},
        "BB": {h.qend_date(d): p8v, h.FIRST_VINTAGE: first},
    }
    op = {"AA": full, "BB": {q: 2.0 * q for q in full}}
    dose = chk.open_on_calendar(vint, op, h.FIRST_D, h.FIRST_VINTAGE, logs=False)
    # x = open(L) - open(L - 12) with L = d - 2: AA 12, BB 24; demeaned -6, +6.
    assert dose["AA"][d] == pytest.approx(-6.0)
    assert dose["BB"][d] == pytest.approx(6.0)
    # d - 1 is before FIRST_D: L = d - 4 lies in the first vintage, L - 12 too.
    assert dose["AA"][d - 1] == pytest.approx(-6.0)
    # A quarter whose L - 12 the first vintage lacks gets no dose.
    assert d - 15 in dose["AA"]
    assert d - 16 not in dose["AA"]


def test_rounds_to() -> None:
    assert chk.rounds_to(-2.712228933248, -2.71)
    assert not chk.rounds_to(-2.716, -2.71)
