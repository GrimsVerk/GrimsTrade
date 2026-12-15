"""p1-credit-bonds-1 (private dataset P1): corporate row filter, the two-month-gap fill, overlap."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "research" / "lib" / "p1creditbonds1.py"


@pytest.fixture(scope="module")
def m() -> ModuleType:
    spec = importlib.util.spec_from_file_location("p1creditbonds1_under_test", PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def row(**kw: str) -> dict[str, str]:
    base = {
        "NewID": "1",
        "Name": "Ruritania Railway 4.50% Debenture",
        "Year": "1880",
        "Month": "1",
        "ISO": "RUR",
        "Type": "Corporate Bond",
        "Currency": "GBP",
        "CapitalPar": "",
        "PriceMonthLate": "90",
        "YieldInvt": "",
    }
    base.update(kw)
    return base


def test_row_filter(m: ModuleType) -> None:
    rows = [
        row(),
        row(NewID="2", ISO="GBR"),  # British companies are kept
        row(NewID="3", Type="Government Bond"),
        row(NewID="4", Currency="USD"),
        row(NewID="5", CapitalPar="20"),
        row(NewID="6", ISO=""),
        row(NewID="7", Name="Ruritania Railway Debenture"),  # no coupon
        row(NewID="8", PriceMonthLate=""),
        row(NewID="9", Year="1927"),
    ]
    q = m.parse_rows(rows, screen=False)
    assert [x.sid for x in q] == ["1", "2"]
    assert q[0].coupon == 4.5 and q[0].price == 90 and not q[0].has_yield


def quotes(m: ModuleType, prices: dict[str, dict[int, float]], coupon: float = 6.0) -> list[object]:
    yb = m.yb

    return [
        yb.Quote(sid, "RUR", mo, p, coupon, True)
        for sid, ps in prices.items()
        for mo, p in ps.items()
    ]


def test_no_fill_equals_sovereign_index(m: ModuleType) -> None:
    yb = m.yb

    rng = __import__("random").Random(4)
    prices = {
        str(s): {mo: 80 + 20 * rng.random() for mo in range(100, 130) if rng.random() > 0.15}
        for s in range(6)
    }
    q = quotes(m, prices)
    for inc in ("coupon", "none", "yield"):
        a, na, _ = m.credit_levels(q, inc, 3, fill=False)
        b, nb = yb.country_levels(q, inc, 3)
        assert na == nb and a.keys() == b.keys()
        for k in a:
            assert a[k].keys() == b[k].keys()
            assert all(math.isclose(a[k][x], b[k][x]) for x in a[k])


def test_two_month_gap_first_month_flat(m: ModuleType) -> None:
    # three securities priced every month except month 105 (a missing month in the source)
    ps = {
        str(s): {mo: 100.0 + mo - 100 + s for mo in range(100, 111) if mo != 105} for s in range(3)
    }
    q = quotes(m, ps, coupon=0.0)
    lev, _, filled = m.credit_levels(q, "coupon", 3, fill=True)
    assert filled == 1
    lv = lev["RUR"]
    assert set(lv) == set(range(101, 111))  # one run, no break
    assert math.isclose(lv[105], lv[104])  # first filled month flat: no next-month price used
    med = sorted(math.log(ps[s][106] / ps[s][104]) for s in ps)[1]
    assert math.isclose(math.log(lv[106] / lv[105]), med)  # the whole two-month move in m+1
    unfilled, _, n0 = m.credit_levels(q, "coupon", 3, fill=False)
    assert n0 == 0 and 105 not in unfilled["RUR"] and 106 not in unfilled["RUR"]


def test_two_month_income(m: ModuleType) -> None:
    ps = {str(s): {mo: 100.0 for mo in range(100, 111) if mo != 105} for s in range(3)}
    lev, _, _ = m.credit_levels(quotes(m, ps, coupon=6.0), "coupon", 3)
    lv = lev["RUR"]
    assert math.isclose(math.log(lv[106] / lv[105]), math.log(101.0 / 100.0))  # 2 x 6/12
    assert math.isclose(math.log(lv[104] / lv[103]), math.log(100.5 / 100.0))


def test_longer_gap_breaks(m: ModuleType) -> None:
    ps = {str(s): {mo: 100.0 for mo in range(100, 112) if mo not in (105, 106)} for s in range(3)}
    lev, _, filled = m.credit_levels(quotes(m, ps), "coupon", 3)
    assert filled == 0 and 106 not in lev["RUR"] and 107 not in lev["RUR"]


def test_sovereign_overlap(m: ModuleType) -> None:
    falls = [("ARG", 10, 20), ("USA", 30, 35), ("ARG", 50, 55)]
    clusters = [[(10, 20)], [(30, 35)], [(50, 55)]]
    sov = [("ARG", 15, 25), ("BRA", 33, 40)]
    assert m.sovereign_overlap(falls, clusters, sov) == (1, 3, 2, 3)


def test_per_100_screen(m: ModuleType) -> None:
    assert m.per_100([1.0, 0.98, 1.02], [90.0])
    assert not m.per_100([4.8, 5.1], [18.0])  # quoted per bond: income far above the yield
    assert m.per_100([], [88.0]) and not m.per_100([], [20.0])
    rows = [row(NewID="1", YieldInvt="5.0")] + [
        row(NewID="2", PriceMonthLate="18", YieldInvt="5.0", Month=str(k)) for k in (1, 2)
    ]
    assert [x.sid for x in m.parse_rows(rows)] == ["1"]
    assert m.SCREEN["kept"] == 1 and m.SCREEN["dropped_by_ratio"] == 1


TOP = "Holds, timing beyond autocorrelation (not exposure only)"  # p1-bonds-1's full text


def test_final_verdict_matches_joint_order(m: ModuleType) -> None:
    # p1-credit-verdict-fix-1: the full card text never matched ORDER, so the weaker-of rule
    # never ran. Made-up inputs, no data.
    assert m.base_verdict(TOP) == m.jn.ORDER[2]
    assert m.final_verdict(TOP, m.jn.ORDER[0]) == m.jn.ORDER[0]
    assert m.final_verdict(TOP, m.jn.ORDER[1]) == m.jn.ORDER[1]
    assert m.final_verdict(TOP, m.jn.ORDER[2]) == m.jn.ORDER[2]
    assert m.final_verdict("In between", m.jn.ORDER[2]) == "In between"
    for v in ("Too few falls", "Does not hold", "Holds (timing not run)"):
        assert m.final_verdict(v, m.jn.ORDER[0]) == v


def test_qualifier_line_fires(m: ModuleType) -> None:
    class Prim:
        qualifiers = "at the claimed strength; kept; cheaper than holding less"

    assert m.card_qualifiers(TOP, Prim()) == Prim.qualifiers
    assert m.card_qualifiers("In between", Prim()) == Prim.qualifiers
    assert m.card_qualifiers("Holds only as lower exposure", Prim()) == Prim.qualifiers
    assert m.card_qualifiers("Too few falls", Prim()) == "-"
    assert m.card_qualifiers("Does not hold", Prim()) == "-"


def test_fragility_flags_fire(m: ModuleType) -> None:
    keys = [k for k, _ in m.FLAG_CHECKS]
    all_top = dict.fromkeys(keys, TOP)
    assert m.fragility_flags(TOP, all_top) == []
    lost = {**all_top, keys[0]: "In between", keys[2]: "Too few falls"}
    assert m.fragility_flags(TOP, lost) == ["check 2", "check 7"]
    # a card verdict below the top rung raises no flag
    assert m.fragility_flags("In between", lost) == []
    assert m.fragility_flags("Too few falls", lost) == []
