"""p1-railway-issuer-1: classifier, issuer key, cleaning and issuer index (synthetic data only)."""

from __future__ import annotations

import importlib.util
import math
import sys
from collections import Counter
from pathlib import Path
from types import ModuleType

import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _load() -> ModuleType:
    if str(LIB) not in sys.path:
        sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("p1railissuer1", LIB / "p1railissuer1.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["p1railissuer1"] = mod
    spec.loader.exec_module(mod)
    return mod


m = _load()


def row(
    sid: str, mo: int, price: float, key: str = "ALPHA BETA GAMMA", yld: float = 0.04
) -> object:
    return m.Row(sid, mo, price, 4.0, yld, True, key, "R-foreign")


def test_classifier() -> None:
    assert m.is_bond("4% Debenture Stock", "4")
    assert m.is_bond("First Mortgage Gold Bonds", "5")
    assert m.is_bond("Guaranteed Debenture Stock", "3.5")
    assert not m.is_bond("4% Preference Debenture Stock", "4")  # pref word
    assert not m.is_bond("Ordinary Stock", "4")  # no bond word
    assert not m.is_bond("Debenture Stock", "")  # no coupon
    assert not m.is_bond("Debenture Stock", "12")  # above 10%


def test_issuer_key() -> None:
    assert m.issuer_key("The Alpha & Beta Railway Co., Limited") == "ALPHA BETA"
    assert m.issuer_key("Alpha Beta Gamma Delta Railroad") == "ALPHA BETA GAMMA"


def test_per_100_screen_and_labels() -> None:
    st: Counter[str] = Counter()
    rows = [row("R1", k, 100.0) for k in range(10)]  # c/P*100 / y = 1.0: kept
    rows += [row("R2", k, 10.0, key="OTHER ONE") for k in range(10)]  # ratio 10: dropped
    qs = m.clean(rows, st)
    assert {q.sid for q in qs} == {"R1"}
    assert st["screen_dropped_ids"] == 1
    assert {q.iss for q in qs} == {"I001-foreign"}


def test_spike_rule() -> None:
    prices = [100, 100, 60, 101, 100]
    rows = [row("R1", k, float(p)) for k, p in enumerate(prices)]
    st: Counter[str] = Counter()
    qs = m.clean(rows, st)
    assert st["spike_rows"] == 1 and 2 not in {q.m for q in qs}
    assert len(m.clean(rows, Counter(), spike=False)) == 5
    # a fall that does not revert is kept
    rows = [row("R1", k, float(p), yld=math.nan) for k, p in enumerate([100, 100, 60, 61, 60])]
    assert len(m.clean(rows, Counter())) == 5


def quote(sid: str, mo: int, price: float, iss: str = "I001-foreign") -> object:
    return m.Quote(sid, iss, mo, price, 0.0, False, True)


def test_issuer_levels_break_and_fill() -> None:
    qs = [quote("A", k, p) for k, p in ((0, 100), (1, 110), (2, 20), (3, 22), (4, 24.2))]
    lev, nsec, filled = m.issuer_levels(qs, "none")
    # 110 -> 20 is outside [1/3, 3]: a data break, month 2 has no return and a new run starts
    lv = lev["I001-foreign"]
    assert 2 not in lv
    assert lv[4] / lv[3] == pytest.approx(1.1)
    assert nsec == {"I001-foreign": 1} and filled == 0
    # two-month gap: B is priced in months 0,1,3,4 (not 2): month 2 flat, month 3 the whole move
    qs = [quote("B", k, p) for k, p in ((0, 100), (1, 100), (3, 121), (4, 121))]
    lev, _, filled = m.issuer_levels(qs, "none")
    lv = lev["I001-foreign"]
    assert filled == 1
    assert lv[2] == pytest.approx(lv[1])
    assert math.log(lv[3] / lv[2]) == pytest.approx(math.log(1.21))


def test_issuer_index_is_median_over_its_securities() -> None:
    qs = [quote(s, k, 100) for s in "ABC" for k in (0, 1)]
    qs += [quote("A", 2, 110), quote("B", 2, 90), quote("C", 2, 101)]
    lev, nsec, _ = m.issuer_levels(qs, "none")
    lv = lev["I001-foreign"]
    assert lv[2] / lv[1] == pytest.approx(1.01)
    assert nsec["I001-foreign"] == 3
