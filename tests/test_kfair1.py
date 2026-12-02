"""kfair-1 (research/lib/kfair1.py): the tradable expanding-k rule X and the bootstrap of Sharpe
combinations.

- On a calendar grid at T = 0.70, rule X is fastcap-1's `expanding_k` exactly.
- No look-ahead: k at step j depends only on sigmas at steps before j.
- On session arrays (weekends and holidays missing) k is re-solved only at the first session of
  each month, after one calendar year of the book's own sigma, and held in between.
- The share is the target during warm-up and missing where sigma is missing.
- A single pair through `boot_combos` is fastcap-1's `sharpe_diff` (same d, same SE).
"""

from __future__ import annotations

import importlib.util
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _load(name: str) -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location(name, LIB / f"{name}.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def kf() -> ModuleType:
    return _load("kfair1")


@pytest.fixture(scope="module")
def fc() -> ModuleType:
    return _load("fastcap1")


def _cal(a: date, n: int) -> list[date]:
    return [a + timedelta(days=i) for i in range(n)]


def _sigma(n: int, start: int, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    s = np.full(n, np.nan)
    s[start:] = 0.1 * np.exp(rng.normal(0, 0.4, n - start))
    return s


def test_matches_fastcap1_on_calendar_grid(kf: ModuleType, fc: ModuleType) -> None:
    days = _cal(date(2001, 3, 17), 1400)
    sig = _sigma(len(days), 40)
    want = fc.expanding_k(days, sig, np.ones(len(days), dtype=bool))
    got = kf.expanding_k_x(kf.ords_of(days), sig, 0.70)
    assert np.isfinite(want).sum() > 500
    np.testing.assert_array_equal(np.isnan(got), np.isnan(want))
    ok = np.isfinite(want)
    np.testing.assert_allclose(got[ok], want[ok], rtol=0, atol=1e-12)


def test_no_look_ahead(kf: ModuleType) -> None:
    days = _cal(date(2001, 1, 1), 1200)
    o = kf.ords_of(days)
    sig = _sigma(len(days), 10)
    base = kf.expanding_k_x(o, sig, 0.66)
    for j in (400, 731, 1000):
        s2 = sig.copy()
        s2[j:] *= 5.0
        k2 = kf.expanding_k_x(o, s2, 0.66)
        np.testing.assert_array_equal(k2[: j + 1], base[: j + 1])
        assert not np.allclose(k2[j + 40 :], base[j + 40 :])


def test_sessions_monthly_and_warm_up(kf: ModuleType) -> None:
    cal = _cal(date(2003, 1, 1), 1100)
    sess = [d for d in cal if d.weekday() < 5 and not (d.month == 1 and d.day == 1)]
    o = kf.ords_of(sess)
    sig = _sigma(len(sess), 5)
    k = kf.expanding_k_x(o, sig, 0.66)
    first = sess[5]
    changes = [
        i
        for i in range(1, len(k))
        if not (k[i] == k[i - 1] or (math.isnan(k[i]) and math.isnan(k[i - 1])))
    ]
    assert changes
    for i in changes:  # only at the first session of a month
        assert sess[i].month != sess[i - 1].month
    i0 = int(np.flatnonzero(np.isfinite(k))[0])
    assert (sess[i0] - first).days >= 365
    assert (sess[i0] - first).days < 365 + 35
    # the solved k gives the target mean share over the sigmas before it
    s_before = sig[:i0][np.isfinite(sig[:i0])]
    assert abs(np.minimum(1.0, k[i0] / s_before).mean() - 0.66) < 1e-9


def test_x_share(kf: ModuleType) -> None:
    k = np.array([np.nan, np.nan, 0.1, 0.1, 0.1])
    s = np.array([0.2, np.nan, 0.2, 0.05, 0.0])
    out = kf.x_share(k, s, 0.66)
    assert out[0] == 0.66
    assert math.isnan(out[1])
    assert out[2] == pytest.approx(0.5)
    assert out[3] == 1.0
    assert math.isnan(out[4])


def test_boot_combos_is_sharpe_diff(kf: ModuleType, fc: ModuleType) -> None:
    rng = np.random.default_rng(3)
    a = rng.normal(0.0005, 0.01, 800)
    b = 0.6 * a + rng.normal(0.0002, 0.008, 800)
    want = fc.sharpe_diff(a, b, draws=200)
    got = kf.boot_combos({"a": a, "b": b}, {"d": {"a": 1, "b": -1}}, draws=200)["d"]
    assert got["d"] == pytest.approx(want["d"], abs=1e-12)
    assert got["se"] == pytest.approx(want["se"], abs=1e-12)
    flat = kf.boot_combos(
        {"a": a, "b": b, "c": a, "e": b}, kf.pair_combos("a", "b", "c", "e"), draws=50
    )
    assert flat["flat"]["d"] == pytest.approx(0.0, abs=1e-12)
    assert flat["flat"]["se"] == pytest.approx(0.0, abs=1e-12)


def test_conformal_x_plan(kf: ModuleType) -> None:
    fr = [date(2020, 1, 3), date(2020, 1, 10), date(2020, 1, 17)]
    sig = {fr[0]: 0.2, fr[1]: math.nan, fr[2]: 0.05}
    kx = {fr[0]: math.nan, fr[1]: 0.1, fr[2]: 0.1}
    p = kf.conformal_x_plan(sig.__getitem__, fr, kx, 0.77)
    assert p[fr[0] + timedelta(days=1)] == 0.77
    assert p[fr[1] + timedelta(days=1)] is None
    assert p[fr[2] + timedelta(days=1)] == 1.0


def test_pair_combos_shared_book(kf: ModuleType) -> None:
    rng = np.random.default_rng(5)
    a, b, c = (rng.normal(0.0004, 0.01, 600) for _ in range(3))
    got = kf.boot_combos({"a": a, "b": b, "c": c}, kf.pair_combos("a", "b", "a", "c"), draws=50)
    assert got["flat"]["d"] == pytest.approx(got["dC"]["d"] - got["dX"]["d"], abs=1e-12)
