"""conformal-1 (research/lib/conformal1.py): adaptive conformal inference and the cap overlay.

- ACI hits its target miss rate on an iid series and on a regime-switching series, inside
  Gibbs and Candes' deterministic bound; static (gamma 0) conformal misses far more often than
  ACI in the volatile regimes.
- The weekly plan uses no return dated after its decision; shares stay in [0, 1]; an infinite
  bound sends the book to cash.
- The overlay pays the reset cost, drifts between resets and keeps the share on None.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from collections.abc import Iterator
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def cf() -> Iterator[ModuleType]:
    pytest.importorskip("numpy")
    saved = sys.modules.get("conformal1")
    spec = importlib.util.spec_from_file_location("conformal1", LIB / "conformal1.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules["conformal1"] = mod
    spec.loader.exec_module(mod)
    yield mod
    if saved is None:
        sys.modules.pop("conformal1", None)
    else:
        sys.modules["conformal1"] = saved


def _run_aci(cf: ModuleType, scores: Any, alpha: float, gamma: float) -> tuple[Any, list[bool]]:
    aci = cf.ACI(alpha, gamma)
    miss: list[bool] = []
    for s in scores:
        q = aci.quantile() if len(aci.scores) >= 52 else None
        if q is not None:
            miss.append(bool(s > q))
        aci.add(float(s), q)
    return aci, miss


def test_aci_iid_hits_target(cf: ModuleType) -> None:
    import numpy as np

    rng = np.random.default_rng(1)
    aci, miss = _run_aci(cf, rng.standard_normal(20_000), 0.10, 0.005)
    rate = sum(miss) / len(miss)
    assert abs(rate - 0.10) <= aci.bound()
    assert abs(rate - 0.10) < 0.01


def _regimes(seed: int) -> tuple[Any, Any]:
    import numpy as np

    rng = np.random.default_rng(seed)
    n = 20_000
    hi = (np.arange(n) // 1_000) % 2 == 1  # alternate 1,000-step calm and volatile regimes
    return rng.standard_normal(n) * np.where(hi, 4.0, 1.0), hi


def test_aci_regime_switching_hits_target(cf: ModuleType) -> None:
    import numpy as np

    x, hi = _regimes(2)
    aci, miss = _run_aci(cf, x, 0.10, 0.005)
    rate = sum(miss) / len(miss)
    assert abs(rate - 0.10) <= aci.bound()
    assert abs(rate - 0.10) < 0.015
    # static conformal: right on average, wrong in each regime; ACI much closer in the volatile
    _, miss0 = _run_aci(cf, x, 0.10, 0.0)
    h = hi[52:]
    m1, m0 = np.array(miss), np.array(miss0)
    assert m0[h].mean() > 0.18  # the static quantile is pulled down by the calm half
    assert m1[h].mean() < m0[h].mean() - 0.05  # 0.13 against 0.22 (seed 2)


def test_aci_quantile_edges(cf: ModuleType) -> None:
    aci = cf.ACI(0.10, 0.5)
    for s in range(5):
        aci.add(float(s), None)
    assert aci.quantile() == math.inf  # rank ceil(6 x 0.9) = 6 > 5 scores
    aci.add(10.0, aci.quantile())  # not a miss: a <- a + 0.5 x 0.1
    assert aci.a == pytest.approx(0.15)
    aci.a = 1.0
    assert aci.quantile() == -math.inf


def _sleeve(cf: ModuleType, n: int, seed: int) -> tuple[dict[date, float], Any]:
    import numpy as np

    rng = np.random.default_rng(seed)
    d0 = date(2001, 1, 1)
    ex = {d0 + timedelta(days=i): float(rng.standard_normal() * 0.01) for i in range(n)}

    def sigma(d: date) -> float:
        xs = [ex[x] for x in cf.cal_days(d - timedelta(days=89), d) if x in ex]
        return float(np.std(xs, ddof=1) * math.sqrt(365)) if len(xs) > 60 else math.nan

    return ex, sigma


def test_plan_has_no_lookahead_and_bounded_shares(cf: ModuleType) -> None:
    import numpy as np

    ex, sigma = _sleeve(cf, 1_500, 3)
    days = cf.fridays(min(ex), max(ex))
    t1, w1, _ = cf.conformal_plan(ex, sigma, days, 0.10, 0.02, 0.015)
    shares = [s for s in t1.values() if s is not None]
    assert shares and all(0.0 <= s <= 1.0 for s in shares)
    assert any(w.q is not None for w in w1)
    cut = days[len(days) // 2]
    rng = np.random.default_rng(9)
    ex2 = {d: (float(rng.standard_normal() * 0.05) if d > cut else x) for d, x in ex.items()}

    def sigma2(d: date) -> float:
        xs = [ex2[x] for x in cf.cal_days(d - timedelta(days=89), d) if x in ex2]
        return float(np.std(xs, ddof=1) * math.sqrt(365)) if len(xs) > 60 else math.nan

    t2, _, _ = cf.conformal_plan(ex2, sigma2, days, 0.10, 0.02, 0.015)
    for d in t1:
        if d <= cut + timedelta(days=1):  # decided from returns up to `cut`
            assert t1[d] == t2[d]
    assert any(t1[d] != t2[d] for d in t1 if d > cut + timedelta(days=1))


def test_infinite_bound_means_cash(cf: ModuleType) -> None:
    ex, sigma = _sleeve(cf, 1_200, 4)
    days = cf.fridays(min(ex), max(ex))
    # gamma 1: one miss drives a to <= 0 -> infinite quantile -> share 0
    _, weeks, _ = cf.conformal_plan(ex, sigma, days, 0.10, 1.0, 0.015)
    assert any(w.q == math.inf and w.share == 0.0 for w in weeks)


def test_overlay_cost_drift_and_keep(cf: ModuleType) -> None:
    d0 = date(2020, 1, 1)
    ex = {d0: 0.10, d0 + timedelta(days=1): 0.0, d0 + timedelta(days=2): 0.0}
    b = cf.overlay(ex, lambda d: 1.0, {d0: 0.5, d0 + timedelta(days=2): None}, d0,
                   d0 + timedelta(days=2), cost=0.001)  # fmt: skip
    assert b.ex[d0] == pytest.approx(0.5 * 0.10 - 0.001 * 0.5)
    drift = 0.5 * 1.1 / (0.5 * 1.1 + 0.5)
    assert b.share[d0 + timedelta(days=1)] == pytest.approx(drift)
    assert b.share[d0 + timedelta(days=2)] == pytest.approx(drift)  # None keeps the drift
    assert b.cost.get(d0 + timedelta(days=2)) == 0.0


def test_breaches_count_weeks_above_cap(cf: ModuleType) -> None:
    d0 = date(2021, 1, 1)  # a Friday
    ex = {d0 + timedelta(days=i): 0.0 for i in range(60)}
    ex[d0 + timedelta(days=3)] = -0.02  # in the week after Friday d0
    ex[d0 + timedelta(days=17)] = -0.01  # below the cap
    m = cf.breaches(ex, (d0 + timedelta(days=1), d0 + timedelta(days=59)), 0.015)
    assert m["breaches"] == 1
    assert m["worst_week"] == pytest.approx(0.02)
