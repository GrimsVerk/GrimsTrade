"""p1-stale-ownvol-1 (private dataset P1): trade evidence, pair index equal to `pairs_of`, the A4
fill without the next month's price, the sign test, part-2 units and the power line."""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
LIB = ROOT / "research" / "lib"


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"{name}_under_test_pso", LIB / f"{name}.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def m() -> ModuleType:
    return load("p1staleownvol1")


def test_traded_needs_high_above_low(m: ModuleType) -> None:
    nan = math.nan
    ex = m.Extra(
        m=np.zeros(5, dtype=np.int32),
        high=np.array([11.0, 10.0, nan, 11.0, 9.0]),
        low=np.array([10.0, 10.0, 10.0, nan, 10.0]),
        lb_num=np.zeros(5, dtype=bool),
    )
    assert m.traded(ex).tolist() == [True, False, False, False, False]


def test_pair_index_reproduces_pairs_of(m: ModuleType) -> None:
    nan = math.nan
    rows = [
        (1, 100, 10.0, 1.0),
        (1, 101, 11.0, 1.0),
        (1, 102, 12.0, 2.0),  # a call: dropped
        (2, 100, 10.0, nan),
        (2, 101, 40.0, nan),  # relative 4: dropped
        (3, 100, 10.0, nan),
        (3, 102, 12.1, nan),  # span 2
        (5, 100, 10.0, nan),
        (5, 100, 10.0, nan),  # quoted twice: left out that month
        (5, 101, 10.0, nan),
    ]
    n = len(rows)
    p = m.ps.Parsed(
        sec=np.array(["M"] * n),
        grp=np.array(["M-mines"] * n),
        sid=np.array([r[0] for r in rows]),
        m=np.array([r[1] for r in rows], dtype=np.int32),
        price=np.array([r[2] for r in rows]),
        paid=np.array([r[3] for r in rows]),
        yld=np.full(n, nan),
        shares=np.full(n, nan),
        equity=np.ones(n, dtype=bool),
        has_price=np.ones(n, dtype=bool),
        filter_eq=np.ones(n, dtype=bool),
        by_type=np.zeros(n, dtype=bool),
    )
    pr = m.ps.pairs_of(p)
    a, b = m.pair_index(p)
    assert np.array_equal(p.m[b], pr.m) and np.array_equal(p.sid[b], pr.sid)
    assert np.allclose(p.price[b] / p.price[a] - 1, pr.r_price)


def test_a4_fill_first_month_zero(m: ModuleType) -> None:
    ps = m.ps
    items = [(mm, 1, 0.01) for mm in (1, 2, 5, 6) for _ in range(5)]
    items += [(4, 2, 0.21)] * 5
    k = len(items)
    pr = ps.Pairs(
        grp=np.array(["g"] * k),
        sec=np.array(["M"] * k),
        sid=np.arange(k),
        m=np.array([i[0] for i in items]),
        span=np.array([i[1] for i in items]),
        r_price=np.array([i[2] for i in items]),
        income=np.zeros(k),
        has_yield=np.zeros(k, dtype=bool),
        weight=np.full(k, np.nan),
        drops={},
    )
    lv = ps.index_levels(pr, pr.grp, min_secs=5, first_zero=True)[0]["g"]
    assert lv[3] == lv[2] and lv[4] / lv[3] == pytest.approx(1.21)
    old = ps.index_levels(pr, pr.grp, min_secs=5)[0]["g"]
    assert old[3] / old[2] == pytest.approx(1.1) and old[4] == pytest.approx(lv[4])


def test_sign_p(m: ModuleType) -> None:
    k, n, p = m.sign_p([-0.1, -0.2, 0.0, 0.3])
    assert (k, n) == (2, 3) and p == pytest.approx(0.5)
    assert m.sign_p([-1.0] * 5)[2] == pytest.approx(1 / 32)


def test_units_and_power(m: ModuleType) -> None:
    rng = np.random.default_rng(0)
    a = {mm: float(v) for mm, v in enumerate(np.cumprod(1 + rng.normal(0, 0.03, 200)) * 100)}
    b = {mm: float(v) for mm, v in enumerate(np.cumprod(1 + rng.normal(0, 0.03, 40)) * 100)}
    first = m.FIRST
    lv = {"M.x": {first + k: v for k, v in a.items()}, "R.y": {first + k: v for k, v in b.items()}}
    units = m.units_of(lv)
    assert [u.name for u in units] == ["M.x"]  # 39 returns are too short
    assert units[0].scored(0) == 199 - 12
    pw = m.power_of(units + [m.Unit("M.z", "M", units[0].segs)])
    assert pw["c"] == pytest.approx(1.0)
    se = m.SE_ONE * math.sqrt(m.Y_ONE / (187 / 12)) * math.sqrt((1 + 1.0) / 2)
    assert pw["se"] == pytest.approx(se)
    assert pw["power_060"] == pytest.approx(m._ncdf(0.06 / se - 1.645))
