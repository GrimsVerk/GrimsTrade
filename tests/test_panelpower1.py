"""Offline tests of research/lib/panelpower1.py (pure functions on a toy panel)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
g5: Any = importlib.import_module("gatenull5")
pp: Any = importlib.import_module("panelpower1")


def toy_panel(seed: int = 0, nq: int = 60, nm: int = 5, lags: int = 3) -> tuple[Any, np.ndarray]:
    rng = np.random.default_rng(seed)
    mask = np.ones((nq, nm), dtype=bool)
    mask[:10, 0] = False
    mask[50:, 3] = False
    mk, d = [], []
    for m in range(nm):
        for q in range(nq):
            if mask[q, m]:
                mk.append(m)
                d.append(100 + q)
    n = len(d)
    p = g5.Panel(
        markets=[str(m) for m in range(nm)],
        mk=np.array(mk),
        d=np.array(d),
        y=rng.standard_normal(n) * 10,
        ctrl=rng.standard_normal((n, 2)),
        lags=lags,
        q0=100,
        mask=mask,
    )
    dz = np.cumsum(rng.standard_normal((nq, nm, 4)), axis=0)
    dz = np.where(mask[:, :, None], dz, np.nan)
    return p, dz


def test_linear_t_equals_dk_t_on_planted_outcome() -> None:
    p, dz = toy_panel()
    for k in (0, 3, 8):
        x = g5.row_values(p, dz, k)
        w = pp.planted_rows(p, dz, k)
        lin = pp.dk_lin(p, k, x, w)
        assert np.allclose(lin.t(0.0), g5.dk_t(p, k, x)[1], atol=1e-10)
        for beta in (-1.3, 0.4, 2.0):
            y = p.y[g5.sub(p, k).keep][:, None] + beta * w
            b, t = g5.dk_t(p, k, x, y)
            assert np.allclose(lin.t(beta), t, atol=1e-9)
            assert np.allclose(lin.coef(beta), b, atol=1e-9)


def test_planting_own_dose_adds_beta_and_keeps_se() -> None:
    p, dz = toy_panel(1)
    x = g5.row_values(p, dz, 0)
    lin = pp.dk_lin(p, 0, x, x)
    assert np.allclose(lin.bw, 1.0)
    assert np.allclose(lin.b, 0.0, atol=1e-8) and np.allclose(lin.c, 0.0, atol=1e-8)
    se = lin.by / lin.t(0.0)
    assert np.allclose(lin.t(-0.5), (lin.by - 0.5) / se)


def test_broadcast_planted_column() -> None:
    p, dz = toy_panel(2)
    x = g5.row_values(p, dz, 0)
    w1 = x[:, :1]
    a = pp.dk_lin(p, 0, x, w1).t(0.8)
    b = pp.dk_lin(p, 0, x, np.repeat(w1, x.shape[1], axis=1)).t(0.8)
    assert np.allclose(a, b)


def test_beta_gives_partial_r2() -> None:
    p, dz = toy_panel(3)
    x = g5.row_values(p, dz, 0)
    y = p.y[g5.sub(p, 0).keep][:, None]
    sy = float(pp.resid_sd(p, y)[0])
    sw = pp.resid_sd(p, x)
    beta = pp.beta_for(0.04, sy, sw)
    assert np.all(beta < 0)
    planted = (beta * sw) ** 2
    assert np.allclose(planted / (planted + sy**2), 0.04)
    assert np.all(pp.beta_for(0.0, sy, sw) == 0)


def test_rules_nest_and_ranks() -> None:
    t = np.array([[-3.0, -2.5, -1.0, -4.0]])
    z = {
        "b": t.copy(),
        "t": t,
        "rS": np.array([[1, 2, 1, 3]]),
        "rI": np.array([[1, 3, 0, 1]]),
        "s95": np.array([[2.9, 2.0, np.nan, 3.0]]),
        "rP": np.array([[2, 1, 0, 1]]),
    }
    r = pp.rules(z)
    assert r["a"].tolist() == [[True, True, False, True]]
    assert r["b"].tolist() == [[True, True, False, False]]
    assert r["c"].tolist() == [[True, False, False, False]]
    assert r["d"].tolist() == [[True, False, False, False]]
    assert r["e"].tolist() == [[True, True, False, True]]
    assert r["f"].tolist() == [[True, True, False, False]]
    for k in "bcdf":
        assert not (r[k] & ~r["a"]).any()
    pl = np.array([[[-5.0, -1.0, 0.0]]])
    assert pp.rank_pred(np.array([[-2.0]]), pl).tolist() == [[2]]


def test_interp_and_first_stable() -> None:
    grid = (0.0, 0.01, 0.04)
    assert abs(pp.interp_r([5, 50, 90], grid, 50) - 0.01) < 1e-12
    assert abs(pp.interp_r([5, 30, 70], grid, 50) - 0.0225) < 1e-12
    assert pp.interp_r([5, 10, 20], grid, 50) == math.inf
    assert pp.first_stable([False, True, False, True, True], [0, 1, 2, 3, 4]) == 3
    assert pp.first_stable([True, False], [0, 1]) == math.inf


def test_info_ratio() -> None:
    assert abs(pp.info_ratio(0.01) - 0.1 / math.sqrt(1.01)) < 1e-12
