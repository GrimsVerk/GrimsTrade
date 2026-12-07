"""fastcap-twin-1 (research/lib/fastcaptwin1.py): the many-target k solver equals fastcap1's
solve_k and kfair1's expanding_k_x, the share-matched twin hits the share, and the card's readings,
on synthetic data (offline, seeded).
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def ft() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("fastcaptwin1", LIB / "fastcaptwin1.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["fastcaptwin1"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_solve_k_many_equals_solve_k(ft: ModuleType) -> None:
    rng = np.random.default_rng(3)
    sig = rng.lognormal(-1.8, 0.5, 900)
    targets = np.array([0.3, 0.5, 0.66, 0.85, 0.99])
    got = ft.solve_k_many(np.sort(sig), targets)
    want = [ft.fc.solve_k(sig, t) for t in targets]
    assert np.allclose(got, want, rtol=0, atol=1e-9)


def test_expanding_k_x_many_equals_kfair1(ft: ModuleType) -> None:
    rng = np.random.default_rng(5)
    n = 1500
    days = [date(2000, 1, 3) + timedelta(days=i) for i in range(n)]
    ords = np.array([d.toordinal() for d in days], dtype=np.int64)
    sig = rng.lognormal(-1.8, 0.4, n)
    sig[:40] = np.nan
    sig[300:320] = 0.0
    grid = (0.4, 0.66, 0.9)
    many = ft.expanding_k_x_many(ords, sig, grid)
    for i, t in enumerate(grid):
        one = ft.kf.expanding_k_x(ords, sig, t)
        assert np.array_equal(np.isnan(one), np.isnan(many[i]))
        ok = np.isfinite(one)
        assert ok.sum() > 0
        assert np.allclose(one[ok], many[i][ok], rtol=0, atol=1e-9)


def _book(ft: ModuleType, share: float, n: int = 50) -> Any:
    rng = np.random.default_rng(int(share * 100))
    return ft.fc.Book(rng.normal(0, 0.01, n), np.full(n, share), np.zeros(n), np.zeros(n))


def test_twin_matches_share_and_flags_outside(ft: ModuleType) -> None:
    grid = [_book(ft, s) for s in (0.5, 0.6, 0.7)]
    shares = np.array([0.5, 0.6, 0.7])
    b, pos, flag = ft.twin_of(grid, shares, 0.64)
    assert not flag
    assert pos == pytest.approx(1.4)
    assert b.share.mean() == pytest.approx(0.64)
    assert np.allclose(b.ex, 0.6 * grid[1].ex + 0.4 * grid[2].ex)
    b, pos, flag = ft.twin_of(grid, shares, 0.95)
    assert flag and pos == 2.0 and b is grid[2]


def test_readings(ft: ModuleType) -> None:
    assert ft.reading({"D": -0.05, "se": 0.03}, {"D": 0.0, "se": 0.01}) == "real cost"
    assert ft.reading({"D": -0.02, "se": 0.03}, {"D": 0.04, "se": 0.02}) == "holds less"
    assert ft.reading({"D": -0.02, "se": 0.03}, {"D": 0.01, "se": 0.02}) == "fragile, not share"


def test_late_window_two_years(ft: ModuleType) -> None:
    assert ft.late_window((date(1990, 3, 1), date(2025, 10, 31))) == (
        date(1992, 3, 1),
        date(2025, 10, 31),
    )
