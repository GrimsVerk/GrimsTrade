"""Offline tests for research/lib/gatenull6.py (lane gate-null-6)."""

from __future__ import annotations

import importlib
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
g6: Any = importlib.import_module("gatenull6")
w11: Any = importlib.import_module("wide11_events")


def test_regime_flag_step_and_sign() -> None:
    dates = [date(2005, 1, 5) + timedelta(days=7 * i) for i in range(400)]
    post = np.array([d >= g6.CUT for d in dates], dtype=float)
    rng = np.random.default_rng(0)
    dose = -1.0 * post + 0.5 * rng.standard_normal(400)  # dose low after 2008
    y = 1.0 * post + rng.standard_normal(400)  # outcome high after 2008
    rf = g6.regime_flag(dates, dose, y, sign=-1)
    assert rf.delta_x < -0.25 and rf.delta_y > 0.1
    assert rf.favoured == -1 and rf.flag is True
    assert g6.regime_flag(dates, dose, y, sign=1).flag is False
    p = rf.n_post / (rf.n_pre + rf.n_post)
    assert math.isclose(rf.r_break, p * (1 - p) * rf.delta_x * rf.delta_y)
    assert "FLAG" in g6.dry_run_line("Wx", rf, -1)


def test_regime_flag_small_shift_and_na() -> None:
    dates = [date(2005, 1, 5) + timedelta(days=7 * i) for i in range(400)]
    post = np.array([d >= g6.CUT for d in dates], dtype=float)
    dose = 0.1 * post + np.sin(np.arange(400))
    y = post + np.cos(np.arange(400))
    assert g6.regime_flag(dates, dose, y, sign=1).flag is False  # |Delta_x| < 0.25
    late = [date(2008, 12, 3) + timedelta(days=7 * i) for i in range(100)]
    rf = g6.regime_flag(late, np.arange(100.0), np.arange(100.0), sign=1)
    assert rf.flag is None and "n/a" in g6.dry_run_line("Wy", rf, 1)


def test_trailing_demean() -> None:
    lv = np.arange(60.0)[:, None]
    x = g6.trailing_demean(lv, window=4)
    assert np.isnan(x[3, 0])
    assert x[4, 0] == 4 - (0 + 1 + 2 + 3) / 4
    assert np.allclose(x[4:, 0], 2.5)


def test_iaaft_batch_keeps_values() -> None:
    rng = np.random.default_rng(3)
    x = np.cumsum(rng.standard_normal((128, 2)), axis=0)
    s, used = g6.iaaft_batch(rng, x, 5, iters=50)
    assert s.shape == (128, 2, 5) and 1 <= used <= 50
    for j in range(2):
        for m in range(5):
            assert np.allclose(np.sort(s[:, j, m]), np.sort(x[:, j]))


def test_episodes_and_shift_index() -> None:
    e = g6.episodes(np.array([[2], [5]]), 8, 2.0, tau=1.0)
    assert e[1, 0] == 0 and e[2, 0] == 2.0 and math.isclose(e[3, 0], 2 * math.exp(-1))
    assert math.isclose(e[5, 0], 2 * math.exp(-3) + 2.0)
    ds = [date(2000, 1, 5) + timedelta(days=7 * i) for i in range(10)]
    idx = g6.shift_index(ds, ds[5:], 3)
    assert list(idx) == [2, 3, 4, 5, 6]
    assert list(g6.shift_index(ds, ds[:2], 3)) == [-1, -1]


def test_design_stats_match_gate_fit() -> None:
    rng = np.random.default_rng(5)
    nd = 160
    dates = [date(2000, 1, 5) + timedelta(days=7 * i) for i in range(nd)]
    rows = dates[60:150]
    y = rng.standard_normal(len(rows))
    z = np.column_stack([np.ones(len(rows)), rng.standard_normal((len(rows), 2))])
    wk = np.arange(len(rows)) + 7
    des = g6.Design(
        dates,
        y,
        z,
        wk,
        np.arange(60, 150),
        [g6.shift_index(dates, rows, k) for k in (27, 61)],
        dates[0],
    )
    x = rng.standard_normal((nd, 2))
    t0, ts, b = g6.design_stats(des, x)
    for j in range(2):
        cols = [x[60:150, j], *z.T]
        beta, tt, _ = w11.ols_dk(cols, y, wk, 4)
        assert abs(beta[0] - b[j]) < 1e-10 and abs(tt[0] - t0[j]) < 1e-8
        for q, k in enumerate((27, 61)):
            xs = np.array([x[i - k, j] if i - k >= 0 else np.nan for i in range(60, 150)])
            _, tk, _ = w11.ols_dk([xs, *z.T], y, wk, 4)
            assert abs(tk[0] - ts[j, q]) < 1e-8


def test_summarise_lean_and_pass() -> None:
    ts = np.zeros((2, 40))
    ts[0, :5] = -2.5  # five of 40 at or below -2: a W58-like lean toward b < 0
    t0 = np.array([-3.0, 0.5])
    r = {"t": t0, "ts": ts, "tu": np.zeros((2, 40)), "acf": np.zeros(2)}
    o = g6.summarise(r)
    assert o["lean_n_neg"] == 50.0 and o["lean_n_pos"] == 0.0
    assert o["shift_neg"] == 50.0 and o["both_neg"] == 50.0  # -3.0 ranks 1 of 41
    assert o["pass_lean_neg"] == 100.0 and o["pass_nolean_neg"] == 0.0
