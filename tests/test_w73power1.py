"""Offline tests for research/lib/w73power1.py (planted-link power of W73's rule)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import commondosesize1 as c  # type: ignore[import-not-found]  # noqa: E402
import w73power1 as p  # type: ignore[import-not-found]  # noqa: E402
import wide45 as w  # type: ignore[import-not-found]  # noqa: E402


def _panel(seed: int) -> tuple[list[w.Row], list[int], dict[int, float]]:
    rng = np.random.default_rng(seed)
    months = list(range(100, 220))
    walk = rng.standard_normal(len(months)).cumsum()
    b = {m: float(v) for m, v in zip(months, walk, strict=True)}
    rows: list[w.Row] = []
    for i, start in (("A", 100), ("B", 110), ("C", 130)):
        for m in range(start, 220):
            rows.append((i, m, float(rng.normal()), float(rng.normal()), float(rng.normal())))
    return rows, months, b


def test_planting_shifts_b_by_beta_and_keeps_the_k0_se() -> None:
    rows, months, b = _panel(3)
    spec = w.Spec(m0=0, m1=10**6, lags=5)
    kf = c.kfit(rows, months, set(b), spec, 0)
    d = np.array([b[m] for m in months])
    b0, t0 = c.bt(kf, d[:, None])
    b1, t1 = c.bt(p.planted(kf, 0, d, 2.5), d[:, None])
    assert math.isclose(b1[0], b0[0] + 2.5, abs_tol=1e-9)
    assert math.isclose(b1[0] / t1[0], b0[0] / t0[0], rel_tol=1e-9)


def test_planting_uses_each_rows_own_month_at_a_shift() -> None:
    rows, months, b = _panel(4)
    spec = w.Spec(m0=0, m1=10**6, lags=5)
    k = 7
    kf = c.kfit(rows, months, set(b), spec, k)
    d = np.arange(len(months), dtype=float)
    g = p.row_grid(kf, k, len(months))
    keep = sorted((r for r in rows if r[1] - k in b), key=lambda r: (r[1], r[0]))
    assert [months[j] for j in g] == [r[1] for r in keep]
    pk = p.planted(kf, k, d, 1.0)
    assert np.allclose(pk.yr - kf.yr, p.resid(kf, d[g]))


def test_rules_conjunctions() -> None:
    d = {
        "b": np.array([1.0, 1.0, 1.0, -1.0]),
        "t": np.array([3.5, 3.5, 2.5, -3.0]),
        "shift": np.array([[0.0] * 40, [4.0] * 40, [0.0] * 40, [0.0] * 40]),
        "iaaft": np.zeros((4, 40)),
        "s95": np.array([3.0, 3.0, 3.0, 2.0]),
    }
    r = p.rules(d, np.full(4, 0.9))
    assert r["(e) full rule"].tolist() == [True, False, False, False]
    assert r["(c) t + IAAFT + S"].tolist() == [True, True, False, False]
    assert r["(b) t + IAAFT"].tolist() == [True, True, True, False]


def test_first_stable_and_paired() -> None:
    taus = [0.0, 1.0, 2.0, 3.0]
    assert p.first_stable([False, True, False, True], taus) == 3.0
    assert p.first_stable([False, True, True, True], taus) == 1.0
    assert math.isnan(p.first_stable([True, True, True, False], taus))
    m, se = p.paired(np.array([True, True, False, False]), np.array([True, False, False, False]))
    assert math.isclose(m, 25.0) and se > 0
