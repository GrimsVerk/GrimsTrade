"""Offline tests for lane policy-rate-xc-1 (synthetic data, no cache)."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import partisanxc1 as px  # type: ignore[import-not-found]  # noqa: E402
import policyratexc1 as pr  # type: ignore[import-not-found]  # noqa: E402
from policyratexc1_step1 import (  # type: ignore[import-not-found]  # noqa: E402
    hike,
    last_cut,
    mi,
    three_state,
)

Row = tuple[str, int, float, float, dict[str, float]]


def _rows(seed: int = 0, n_c: int = 6, n_m: int = 60) -> list[Row]:
    rng = np.random.default_rng(seed)
    rows = []
    for c in range(n_c):
        start = int(rng.integers(0, 20))  # unbalanced
        for m in range(start, n_m):
            ctl = {k: float(rng.normal()) for k in pr.CTRL}
            rows.append((f"c{c}", 1000 + m, float(rng.normal()), float(rng.integers(0, 2)), ctl))
    return rows


def test_exact_projection_matches_alternating_projections() -> None:
    rows = _rows()
    y, d, c, m = px.design(rows, pr.CTRL)
    x = np.column_stack([y, d, c])
    ci = np.unique([r[0] for r in rows], return_inverse=True)[1]
    alt = px.demean_fe(x, [ci, m], tol=1e-13, it=200000)
    exact = pr.resid(pr.twoway_basis(rows), x)
    assert np.allclose(alt, exact, atol=1e-8)


def test_fit_many_matches_fit_on_the_true_dose() -> None:
    rows = _rows(1)
    t1 = pr.fit(rows).t
    tm = pr.fit_many(rows, np.array([[r[3]] for r in rows]))[0]
    assert abs(t1 - tm) < 1e-9


def test_doses_follow_the_card_rules() -> None:
    r = {
        mi("2000-01") + k: v
        for k, v in enumerate([1.0] * 6 + [1.25, 1.30, 1.0, 0.5, 0.5, 0.5, 0.5])
    }
    h = hike(r)
    assert h[mi("2000-07")] == 0.0  # +0.25 is not "more than 0.25"
    assert h[mi("2000-08")] == 1.0  # +0.30
    t = three_state(r)
    assert t[mi("2000-10")] == -1.0  # 0.5 vs 1.0 six months earlier
    lc = last_cut(r)
    assert mi("2000-06") not in lc  # no change yet
    assert lc[mi("2000-07")] == 0.0 and lc[mi("2000-09")] == 1.0


def test_rank_and_verdict() -> None:
    assert pr.rank_low(-3.0, [-1.0, -3.5, 0.0]) == 2
    ok, c = pr.verdict(-0.5, -2.5, 2, -2.2, 2.4)
    assert ok and all(c)
    ok, c = pr.verdict(-0.5, -2.5, 3, -2.2, 2.4)
    assert not ok and c == [True, True, False, True]
