"""Offline tests for research/lib/dksmallt1.py (lane dk-smallt-1)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
ds: Any = importlib.import_module("dksmallt1")
g5: Any = importlib.import_module("gatenull5")


def _panel(seed: int = 3) -> Any:
    """A small unbalanced panel with a period gap: 5 markets, periods 0..24 minus 9-11."""
    rng = np.random.default_rng(seed)
    mk, d = [], []
    for m in range(5):
        for t in range(m, 25):
            if 9 <= t <= 11:
                continue
            mk.append(m)
            d.append(t)
    n = len(mk)
    return g5.Panel(
        markets=[f"M{m}" for m in range(5)],
        mk=np.array(mk),
        d=np.array(d),
        y=rng.standard_normal(n),
        ctrl=rng.standard_normal((n, 2)),
        lags=2,
        q0=0,
        mask=np.ones((25, 5), dtype=bool),
    )


def test_fixed_b_cv_matches_forward_and_shrinks_to_t_with_large_t() -> None:
    from grimstrade import forward

    c, nu = forward._ref(30, 2)
    assert abs(ds.fixed_b_cv(30, 2) - forward.t_ppf(0.975, nu) / math.sqrt(c)) < 1e-12
    assert 2.2 < ds.fixed_b_cv(30, 2) < 2.3  # b = 0.1
    assert ds.fixed_b_cv(30, 2) > ds.fixed_b_cv(88, 2) > ds.fixed_b_cv(1000, 2) > 1.96
    assert abs(ds.t_cv(1e9) - 1.959964) < 1e-4


def test_fixed_b_simulation_near_kiefer_vogelsang() -> None:
    # Bartlett fixed-b 97.5% |t| at b = 0.1 is about 2.23-2.26; forward._ref's approximation 2.243
    v = ds.fixed_b_sim(0.1, np.random.default_rng(1), n=400, paths=20_000)
    assert abs(v - ds.fixed_b_cv(30, 2)) < 0.06


def test_wild_t_equals_dk_t_on_the_bootstrap_outcome() -> None:
    p = _panel()
    s = g5.sub(p, 0)
    rng = np.random.default_rng(7)
    x = rng.standard_normal(len(s.keep))
    y = p.y[s.keep]
    q = s.q
    xt = x - q @ (q.T @ x)
    u = y - q @ (q.T @ y)
    fitted = y - u
    w = ds.rademacher(rng, s.np_, 6)
    got = ds.wild_t(xt, u, q, ds.onehot(s.p0, s.np_), p.lags, w)
    ystar = fitted[:, None] + u[:, None] * w[s.p0]
    _, want = g5.dk_t(p, 0, np.repeat(x[:, None], 6, axis=1), ystar)
    assert np.allclose(got, want, rtol=1e-9, atol=1e-9)


def test_planted_effect_moves_b_by_beta_and_keeps_the_se() -> None:
    p = _panel(4)
    s = g5.sub(p, 0)
    x = np.random.default_rng(2).standard_normal((len(s.keep), 3))
    y = np.repeat(p.y[s.keep][:, None], 3, axis=1)
    b0, t0 = g5.dk_t(p, 0, x, y)
    b1, t1 = g5.dk_t(p, 0, x, y + 0.7 * x)
    assert np.allclose(b1 - b0, 0.7)
    assert np.allclose(b0 / t0, b1 / t1)


def test_ar1_rows_shape_and_persistence() -> None:
    p0 = np.repeat(np.arange(400), 2)
    mk = np.tile([0, 1], 400)
    y = ds.ar1_rows(np.random.default_rng(3), p0, mk, 400, 2, 50, 0.5)
    assert y.shape == (800, 50)
    a = y[mk == 0]
    r = float(np.mean([np.corrcoef(a[1:, j], a[:-1, j])[0, 1] for j in range(50)]))
    assert 0.4 < r < 0.6
    assert abs(float(np.corrcoef(y[mk == 0].ravel(), y[mk == 1].ravel())[0, 1])) < 0.05


def test_size_labels_and_rules() -> None:
    assert ds.size_label(3.0) == "conservative" and ds.size_label(5.9) == "keeps"
    assert ds.size_label(6.5) == "edge" and ds.size_label(7.3) == "mis-sized"
    assert ds.size_label(6.9, nested=True) == "keeps"
    size = {c: {"FB": 5.0, "T1": 8.0, "Tk": 7.5, "WB": 5.5} for c in ds.CELLS}
    power = {c: {"FB": 70.0, "T1": 80.0, "Tk": 79.0, "WB": 72.0} for c in ds.CELLS}
    assert ds.best_correction(size, power) == "WB"  # ties on size, higher power
    size["S-O0"]["WB"] = 12.0
    assert ds.sk_needed(size, "WB") == "yes"
    size["S-O0"]["WB"] = 6.5
    assert ds.sk_needed(size, "WB") == "partly"
    size["S-O0"]["WB"] = 5.0
    assert ds.sk_needed(size, "WB") == "no"


def test_rejections_counts_fixed_and_bootstrap_tests() -> None:
    t = np.array([2.5, -2.1, 1.0, -3.0])
    r = ds.rejections(t, {"t2": 2.0, "FB": 2.26}, np.array([2.6, 2.0, 0.5, 3.5]))
    assert r == {"t2": 75.0, "FB": 50.0, "WB": 50.0}


def test_eff_periods_counts_equal_and_concentrated_leverage() -> None:
    pm = ds.onehot(np.repeat(np.arange(10), 3), 10)
    flat = np.ones((30, 1))
    e, top = ds.eff_periods(flat, pm)
    assert abs(e[0] - 10) < 1e-12 and abs(top[0] - 0.1) < 1e-12
    one = np.zeros((30, 1))
    one[:3] = 1.0
    e, top = ds.eff_periods(one, pm)
    assert abs(e[0] - 1) < 1e-12 and top[0] == 1.0
