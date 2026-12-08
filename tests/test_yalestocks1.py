"""yale-stocks-1 (private dataset P1): equity filter, group map, pair rules, group index with
two-month fills, cluster ids for the cluster-level timing test."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "research" / "lib" / "yalestocks1.py"


@pytest.fixture(scope="module")
def m() -> ModuleType:
    spec = importlib.util.spec_from_file_location("yalestocks1_under_test", PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_equity_filter(m: ModuleType) -> None:
    assert m.is_equity("Great Northern Ordinary Stock", "NULL")
    assert m.is_equity("Guardian Assurance Shares", "NULL")  # a name, not a guarantee
    assert not m.is_equity("Do. 5 per cent Preference", "NULL")
    assert not m.is_equity("Do. 4% Debenture Stock", "NULL")
    assert not m.is_equity("Do. Guaranteed Stock", "NULL")
    assert not m.is_equity("Some Co. Shares", "5")  # a percent from the description


def test_group_map(m: ModuleType) -> None:
    assert m.group_of("B", "INSURANCE COMPANIES.") == "B-insurance"
    assert m.group_of("B", "BANKS AND DISCOUNT COMPANIES") == "B-banks"
    assert m.group_of("R", "BRITISH, COLONIAL, AND FOREIGN RAILWAYS") == "R-mixed"
    assert m.group_of("R", "AMERICAN RAILROADS") == "R-american"
    assert m.group_of("R", "BRITISH RAILWAYS") == "R-british"
    assert m.group_of("M", "BRITISH CORPORATIONS AND COUNTIES") == m.EXCLUDE_GROUP
    assert m.group_of("M", "BRITISH, COLONIAL, AND FOREIGN MINES.") == "M-mines"
    assert m.group_of("M", "BREWERIES, &c.") == "M-breweries"
    assert m.group_of("M", "OTHER COS.") == "M-other"


def test_yield_parse(m: ModuleType) -> None:
    r = {
        "yieldinvtlatepricepound": "4",
        "yieldinvtlatepriceshilling": "10",
        "yieldinvtlatepricepence": "0",
    }
    assert m.yield_of(r) == pytest.approx(0.045)
    assert math.isnan(m.yield_of({"yieldinvtlatepricepound": "NULL"}))
    assert math.isnan(m.yield_of({"yieldinvtlatepricepound": "40"}))  # above 25%: missing


def parsed(m: ModuleType, rows: list[tuple[int, int, float, float, float]]) -> Any:
    """rows: (security code, ym, price, paid, yield)."""
    n = len(rows)
    return m.Parsed(
        sec=np.array(["M"] * n),
        grp=np.array(["M-mines"] * n),
        sid=np.array([r[0] for r in rows]),
        m=np.array([r[1] for r in rows], dtype=np.int32),
        price=np.array([r[2] for r in rows]),
        paid=np.array([r[3] for r in rows]),
        yld=np.array([r[4] for r in rows]),
        shares=np.full(n, np.nan),
        equity=np.ones(n, dtype=bool),
        has_price=np.array([r[2] > 0 for r in rows]),
        filter_eq=np.ones(n, dtype=bool),
        by_type=np.zeros(n, dtype=bool),
    )


def test_pair_rules(m: ModuleType) -> None:
    nan = math.nan
    p = parsed(
        m,
        [
            (1, 100, 10.0, 1.0, 0.06),
            (1, 101, 11.0, 1.0, nan),  # yield carried from month 100
            (1, 102, 12.0, 2.0, nan),  # 1.0 -> 2.0 is a call: dropped
            (4, 100, 10.0, 1.0, nan),
            (4, 101, 10.5, nan, nan),  # paid printed in one month only: not a call (A3)
            (2, 100, 10.0, nan, nan),
            (2, 101, 40.0, nan, nan),  # relative 4: dropped
            (3, 100, 10.0, nan, nan),
            (3, 102, 12.1, nan, nan),  # one month without a row: a span-2 pair
        ],
    )
    pr = m.pairs_of(p)
    got = sorted(
        zip(
            pr.sid.tolist(),
            pr.m.tolist(),
            pr.span.tolist(),
            np.round(pr.r_price, 4).tolist(),
            strict=True,
        )
    )
    assert got == [(1, 101, 1, 0.1), (3, 102, 2, 0.21), (4, 101, 1, 0.05)]
    one = pr.sid == 1
    assert pr.income[one][0] == pytest.approx(0.005)
    assert pr.drops["paid_up_changed"] == 1 and pr.drops["relative_out_of_range"] == 1


def pairs(m: ModuleType, items: list[tuple[int, int, float]]) -> Any:
    """items: (ym, span, return)."""
    n = len(items)
    return m.Pairs(
        grp=np.array(["g"] * n),
        sec=np.array(["M"] * n),
        sid=np.arange(n),
        m=np.array([i[0] for i in items]),
        span=np.array([i[1] for i in items]),
        r_price=np.array([i[2] for i in items]),
        income=np.zeros(n),
        has_yield=np.zeros(n, dtype=bool),
        weight=np.full(n, np.nan),
        drops={},
    )


def test_index_fills_two_month_gap_only(m: ModuleType) -> None:
    items = [(mm, 1, 0.01) for mm in (1, 2, 5, 6, 8) for _ in range(5)]
    items += [(4, 2, 0.21)] * 5  # two-month pairs ending at month 4 (gap 3-4)
    items += [(7, 1, 0.5)] * 4  # month 7: too few, a one-month gap -> break
    pr = pairs(m, items)
    lev, cnt = m.index_levels(pr, pr.grp, min_secs=5)
    lv = lev["g"]
    assert sorted(lv) == [1, 2, 3, 4, 5, 6, 8]
    assert lv[3] / lv[2] == pytest.approx(1.1) and lv[4] / lv[3] == pytest.approx(1.1)
    assert lv[5] / lv[4] == pytest.approx(1.01)
    assert lv[8] == lv[6]  # month 8 starts a new run: its return is not used
    assert cnt["g"][7] == 4
    lev2, _ = m.index_levels(pr, pr.grp, min_secs=5, fill=False)
    assert sorted(lev2["g"]) == [1, 2, 5, 6, 8]


def test_cluster_ids_match_single_linkage(m: ModuleType) -> None:
    spans = [(10, 20), (30, 35), (15, 25), (26, 28), (34, 40)]
    cid = m.cluster_ids(spans)
    assert cid.tolist() == [0, 2, 0, 1, 2]
