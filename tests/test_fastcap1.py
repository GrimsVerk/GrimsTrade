"""fastcap-1 (research/lib/fastcap1.py): fast risk forecasts as a daily loss cap.

- The EWMA and range estimators give known values on known inputs; the range estimator is never
  negative.
- No look-ahead: changing returns dated after D leaves every share through D + lag - 1 alone.
- The band keeps the drifted share when the target moves by less than it; shares stay in [0, 1].
- The crash-window rule finds a planted fast fall and ignores a slow one of the same size.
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


@pytest.fixture(scope="module")
def fc() -> ModuleType:
    spec = importlib.util.spec_from_file_location("fastcap1", LIB / "fastcap1.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["fastcap1"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_ewma_constant_returns(fc: ModuleType) -> None:
    x = np.full(100, 0.01)
    s = fc.ewma_sigma(x, 0, 10.0)
    assert np.isnan(s[:29]).all()
    assert s[50] == pytest.approx(0.01 * math.sqrt(365))


def test_ewma_reacts_within_days(fc: ModuleType) -> None:
    x = np.concatenate([np.full(200, 0.005), np.full(10, 0.05)])
    s = fc.ewma_sigma(x, 0, 10.0)
    assert s[209] > 3 * s[199]  # the fast forecast triples within ten days of a shock


def test_gkyz_known_bar_and_never_negative(fc: ModuleType) -> None:
    o = np.array([100.0, 100.0])
    h = np.array([100.0, 110.0])
    lo = np.array([100.0, 100.0])
    c = np.array([100.0, 100.0])
    g = fc.gkyz(o, h, lo, c)
    assert g[0] == pytest.approx(0.5 * math.log(1.1) ** 2)
    rng = np.random.default_rng(1)
    op = 100 * np.exp(rng.normal(0, 0.01, 500))
    cl = op * np.exp(rng.normal(0, 0.01, 500))
    hi = np.maximum(op, cl) * np.exp(np.abs(rng.normal(0, 0.005, 500)))
    low = np.minimum(op, cl) * np.exp(-np.abs(rng.normal(0, 0.005, 500)))
    assert (fc.gkyz(op, hi, low, cl) >= 0).all()


def test_range_sigma_two_assets(fc: ModuleType) -> None:
    s = np.array([[0.2, 0.4]])
    rho = np.array([[[1.0, 0.5], [0.5, 1.0]]])
    w = np.array([[0.5, 0.5]])
    want = math.sqrt(0.25 * 0.04 + 0.25 * 0.16 + 2 * 0.25 * 0.5 * 0.08)
    assert fc.range_sigma(s, rho, w)[0] == pytest.approx(want)
    s2 = np.array([[0.2, np.nan]])
    assert fc.range_sigma(s2, rho, np.array([[1.0, 0.0]]))[0] == pytest.approx(0.2)
    assert np.isnan(fc.range_sigma(s2, rho, w)[0])  # weight on an unpriced asset


def test_no_look_ahead(fc: ModuleType) -> None:
    rng = np.random.default_rng(0)
    n, cut, lag = 900, 700, 2
    x = rng.normal(0, 0.01, n)
    days = [date(2000, 1, 1) + timedelta(days=i) for i in range(n)]
    every = np.ones(n, dtype=bool)

    def run(xx: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        sig = fc.ewma_sigma(xx, 0, 10.0)
        k = fc.expanding_k(days, sig, every)
        t = fc.plan(sig, k, every, lag)
        return t, fc.overlay(xx, np.ones(n), t, 0.05).share

    y = x.copy()
    y[cut:] = rng.normal(0, 0.05, n - cut)  # a different future from day `cut` on
    (ta, a), (tb, b) = run(x), run(y)
    # targets applied through cut + lag - 1 were decided on cut - 1 at the latest
    assert np.array_equal(ta[: cut + lag], tb[: cut + lag], equal_nan=True)
    # the share held on day cut drifted only with returns before cut
    assert np.array_equal(a[: cut + 1], b[: cut + 1])
    assert not np.array_equal(a, b)


def test_band_and_bounds(fc: ModuleType) -> None:
    n = 6
    ex = np.zeros(n)
    tgt = np.array([0.5, 0.53, np.nan, 0.6, 1.0, 0.97])
    b = fc.overlay(ex, np.ones(n), tgt, band=0.05, cost=0.0)
    assert list(b.share) == [0.5, 0.5, 0.5, 0.6, 1.0, 1.0]
    assert (b.traded > 0).sum() == 3
    rng = np.random.default_rng(2)
    ex2 = rng.normal(0, 0.03, 300)
    b2 = fc.overlay(ex2, np.ones(300), rng.uniform(0, 1, 300), band=0.05)
    assert b2.share.min() >= 0 and b2.share.max() <= 1


def test_overlay_cost(fc: ModuleType) -> None:
    b = fc.overlay(np.zeros(3), np.array([1.0, 0.5, 0.5]), np.array([0.6, 0.2, np.nan]), 0.0)
    assert b.cost[0] == pytest.approx(0.6 * 0.0005)
    assert b.cost[1] == pytest.approx(0.4 * 0.5 * 0.0005)
    assert b.ex[1] == pytest.approx(-0.4 * 0.5 * 0.0005)


def test_fast_falls_rule(fc: ModuleType) -> None:
    n = 1200
    days = [date(1950, 1, 1) + timedelta(days=i) for i in range(n)]
    lvl = np.ones(n)
    lvl[200:230] = np.linspace(1.0, 0.78, 30)  # 22% in 30 days
    lvl[230:400] = 0.78
    lvl[400:] = np.linspace(0.78, 0.6, 800)  # 23% over two years: not fast
    w = fc.fast_falls(days, lvl)
    assert len(w) == 1
    _, peak, trough = w[0]
    assert peak <= days[200] and trough == days[229]


def test_verdict(fc: ModuleType) -> None:
    v = {"crash_loss": 0.10, "crash_rebound": 0.02}
    t = {"crash_loss": 0.20, "crash_rebound": 0.01}
    k = fc.verdict(v, t, {"d": -0.01, "se": 0.02})
    assert k == {"K1": False, "K2": False, "K3": False}
    k2 = fc.verdict({"crash_loss": 0.16, "crash_rebound": 0.0}, t, {"d": -0.05, "se": 0.02})
    assert k2 == {"K1": True, "K2": True, "K3": True}
    assert fc.verdict(v, {"crash_loss": -0.01, "crash_rebound": 0.0}, {"d": 0, "se": 1})["K1"]
