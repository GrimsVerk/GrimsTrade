"""invest-rescore-1's yield inputs carry no later January (research/lib/investrescore1.py)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def mod() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location(
        "investrescore1_under_test", LIB / "investrescore1.py"
    )
    assert spec and spec.loader
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


def interpolated(m: Any, anchors: np.ndarray) -> np.ndarray:
    """A Shiller-like yield: straight lines between January anchors before 1953-04."""
    inv = m.inv
    y = np.full(inv.N, 0.03)
    jan = np.arange(0, m.K53 + 12, 12)
    for j, i in enumerate(jan[:-1]):
        y[i : i + 12] = np.linspace(anchors[j], anchors[j + 1], 13)[:12]
    return y


def raw_with(m: Any, y: np.ndarray) -> Any:
    inv = m.inv
    n = inv.N
    rng = np.random.default_rng(0)
    rf = np.full(n, 0.002)
    P = 10 * np.exp(np.cumsum(rng.normal(0.003, 0.03, n)))
    return inv.Raw(P=P, E=P / 15, CPI=10 * np.exp(np.arange(n) * 0.002), y=y, rf=rf,
                   S=rng.normal(0.007, 0.04, n), B=inv.bond_returns(y), realtr=P)  # fmt: skip


def anchors(m: Any, seed: int) -> np.ndarray:
    n = int(m.K53) // 12 + 2
    return np.random.default_rng(seed).uniform(0.02, 0.06, n)


@pytest.mark.parametrize("lag12", [False, True])
def test_next_january_does_not_move_this_year(mod: Any, lag12: bool) -> None:
    """Changing the January anchor of year Y+1 (which tilts every interpolated month of Y)
    leaves the rescored yield, bond return and signals of every month up to December Y alone."""
    a = anchors(mod, 1)
    clean = mod.jan_points(raw_with(mod, interpolated(mod, a)), lag12=lag12)
    for year in (10, 40, 70):  # 1881, 1911, 1941
        b = a.copy()
        b[year + 1] += 0.02
        dirty = mod.jan_points(raw_with(mod, interpolated(mod, b)), lag12=lag12)
        end = 12 * year + 11
        assert np.allclose(clean.y[: end + 1], dirty.y[: end + 1], equal_nan=True)
        assert np.allclose(clean.B[: end + 1], dirty.B[: end + 1], equal_nan=True)
        gc, gd = mod.inv.signals(clean), mod.inv.signals(dirty)
        for k in ("ecy", "term", "real", "mom_b"):
            assert np.allclose(gc[k][: end + 1], gd[k][: end + 1], equal_nan=True), k
        assert not np.allclose(clean.y[end + 1 :], dirty.y[end + 1 :], equal_nan=True)


def test_january_point_timing(mod: Any) -> None:
    a = anchors(mod, 2)
    y = interpolated(mod, a)
    plain = mod.jan_points(raw_with(mod, y)).y
    lag = mod.jan_points(raw_with(mod, y), lag12=True).y
    year = 50
    i0 = 12 * year
    assert np.all(plain[i0 : i0 + 12] == a[year])  # known from January of the year
    assert np.all(lag[i0 : i0 + 11] == a[year - 1])  # lag12: last year's point until November
    assert lag[i0 + 11] == a[year]  # and this year's from December
    k = mod.K53
    assert np.array_equal(plain[k:], y[k:])  # real monthly yields untouched from 1953-04


def test_bonds_are_bills_before_1953_and_absent_in_post53(mod: Any) -> None:
    raw = raw_with(mod, interpolated(mod, anchors(mod, 3)))
    k = mod.K53
    b = mod.jan_points(raw)
    assert np.array_equal(b.B[: k + 1], raw.rf[: k + 1])
    assert np.array_equal(b.B[k + 1 :], raw.B[k + 1 :])
    a = mod.post53(raw)
    assert np.all(np.isnan(a.y[:k])) and np.all(np.isnan(a.B[: k + 1]))
    assert np.isfinite(a.B[k + 1])


def test_orig_bills_keeps_yields_and_swaps_only_early_bonds(mod: Any) -> None:
    raw = raw_with(mod, interpolated(mod, anchors(mod, 4)))
    k = mod.K53
    c = mod.orig_bills(raw)
    assert np.array_equal(c.y, raw.y)  # interpolated yields untouched
    assert np.array_equal(c.B[: k + 1], raw.rf[: k + 1])
    assert np.array_equal(c.B[k + 1 :], raw.B[k + 1 :])
    assert np.array_equal(c.B[k + 1 :], mod.jan_points(raw).B[k + 1 :])
