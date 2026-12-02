"""reshare-1 (research/lib/reshare1.py): the timed re-share state machine.

- No episode while the fast share stays at or above 0.75 x the slow share.
- An episode starts on the first day below; the floor is s x j / N, j counting weekdays only;
  it reaches s after N weekdays; the episode ends when f >= s.
- The target is never below f and never above max(f, s).
- No look-ahead: changing f or s after D leaves every target through D alone.
- The common-k scaling gives the matched mean share.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def rs() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("reshare1", LIB / "reshare1.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["reshare1"] = mod
    spec.loader.exec_module(mod)
    return mod


def weekdays(n: int, start: date = date(2024, 1, 1)) -> np.ndarray:  # a Monday
    return np.array([(start + timedelta(days=i)).weekday() < 5 for i in range(n)])


def test_no_episode_above_margin(rs: ModuleType) -> None:
    s = np.full(50, 0.8)
    f = np.full(50, 0.61)  # 0.61 > 0.75 x 0.8 = 0.60
    p = rs.reshare_targets(f, s, weekdays(50), 10)
    assert p.starts == 0 and not p.in_ep.any()
    assert np.allclose(p.target, f)


def test_floor_ramps_on_weekdays_and_ends(rs: ModuleType) -> None:
    n_days = 40
    s = np.full(n_days, 0.8)
    f = np.full(n_days, 0.2)
    f[0:3] = 0.8  # normal until day 3 (a Thursday)
    f[30:] = 0.9  # fast share back above slow: episode ends on day 30
    p = rs.reshare_targets(f, s, weekdays(n_days), 10)
    assert p.starts == 1
    assert p.target[3] == pytest.approx(0.2)  # start day: j = 0, target f
    assert p.target[4] == pytest.approx(0.2)  # Fri, j = 1: floor 0.08 < f
    # Sat and Sun (days 5, 6) do not advance j
    assert p.target[5] == pytest.approx(p.target[4])
    assert p.target[6] == pytest.approx(p.target[4])
    # Mon day 7: j = 2 -> floor 0.16; Tue day 8: j = 3 -> floor 0.24 > f
    assert p.target[8] == pytest.approx(0.8 * 3 / 10)
    # j = 10 on day 17 (Thu of week 3) -> floor reaches s and stays
    assert p.target[17] == pytest.approx(0.8)
    assert np.allclose(p.target[17:30], 0.8)
    assert p.in_ep[29] and not p.in_ep[30]
    assert np.allclose(p.target[30:], 0.9)


def test_target_bounds(rs: ModuleType) -> None:
    rng = np.random.default_rng(3)
    f = rng.uniform(0.05, 1.0, 500)
    s = rng.uniform(0.2, 1.0, 500)
    p = rs.reshare_targets(f, s, weekdays(500), 21)
    assert (p.target >= f - 1e-12).all()
    assert (p.target <= np.maximum(f, s) + 1e-12).all()


def test_no_look_ahead(rs: ModuleType) -> None:
    rng = np.random.default_rng(4)
    f = rng.uniform(0.05, 1.0, 300)
    s = rng.uniform(0.2, 1.0, 300)
    a = rs.reshare_targets(f, s, weekdays(300), 42).target
    f2, s2 = f.copy(), s.copy()
    f2[150:] = rng.uniform(0.05, 1.0, 150)
    s2[150:] = rng.uniform(0.2, 1.0, 150)
    b = rs.reshare_targets(f2, s2, weekdays(300), 42).target
    assert np.array_equal(a[:150], b[:150])
    lagged = rs.lagged(a, 2)
    assert np.isnan(lagged[:2]).all() and np.array_equal(lagged[2:], a[:-2])


def test_matched_share(rs: ModuleType) -> None:
    rng = np.random.default_rng(5)
    n = 2000
    ex = rng.normal(0.0003, 0.01, n)
    gross = np.ones(n)
    sig = np.abs(rng.normal(0.15, 0.05, n)) + 0.02
    win = slice(100, n)

    def build(k: float) -> object:
        return rs.fc.overlay(ex, gross, rs.lagged(rs.share(k, sig), 2), 0.05, 0.0005)

    _k, book = rs.match(build, win)
    assert book.share[win].mean() == pytest.approx(rs.T, abs=1e-3)
