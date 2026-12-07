"""Offline tests for research/lib/stepdose1.py (lane step-dose-1)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
sd: Any = importlib.import_module("stepdose1")
w57: Any = importlib.import_module("wide57")


def test_window_stats_match_wide57_hill_and_use_only_past_bars() -> None:
    rng = np.random.default_rng(1)
    r = rng.standard_t(4, 900)
    at = np.array([300, 500, 899])
    got = sd.window_stats(r, at)
    for j, i in enumerate(at):
        w = r[i - sd.WIN + 1 : i + 1]
        assert math.isclose(got["H"][j], w57.hill(w), rel_tol=1e-12)
        pos = np.sort(w[w > 0])[::-1]
        assert got["Q"][j] == pos[sd.K] and got["M"][j] == w.max()
    r2 = r.copy()
    r2[301:] = 99.0  # bars after index 300 must not move the statistic at 300
    assert sd.window_stats(r2, at[:1])["H"][0] == got["H"][0]


def test_unchanged_top_gives_exact_zero_change() -> None:
    r = np.full(600, -1.0)
    r[:300] = np.linspace(0.01, 3.0, 300)  # positives, all in every window ending 300..551
    at = np.array([400, 405])
    h = sd.window_stats(r, at)["H"]
    assert h[0] == h[1]
    assert sd.zero_share(np.array([[1.0], [1.0], [2.0]]))[0] == 0.5


def test_phase_batch_keeps_spectrum_and_mean() -> None:
    rng = np.random.default_rng(2)
    x = np.cumsum(rng.standard_normal((257, 3)), axis=0)
    s = sd.phase_batch(rng, x, 5)
    assert s.shape == (257, 3, 5)
    a0 = np.abs(np.fft.rfft(x - x.mean(axis=0), axis=0))
    for j in range(5):
        a = np.abs(np.fft.rfft(s[:, :, j] - s[:, :, j].mean(axis=0), axis=0))
        assert np.allclose(a, a0, atol=1e-8)
        assert np.allclose(s[:, :, j].mean(axis=0), x.mean(axis=0))


def test_rotate_and_end_gap_acf() -> None:
    x = np.arange(10.0)
    rot = sd.rotate(x, [0, 3])
    assert rot[0, 1] == 3.0 and rot[9, 1] == 2.0 and (rot[:, 0] == x).all()
    assert math.isclose(sd.end_gap(x[:, None])[0], 9 / x.std(ddof=1))
    rng = np.random.default_rng(3)
    y = rng.standard_normal((500, 1))
    ref = np.corrcoef(y[1:, 0], y[:-1, 0])[0, 1]
    assert math.isclose(sd.acf1_pairs(y)[0], ref, rel_tol=1e-12)


def test_rule_rates_full_rule_logic() -> None:
    lo, hi = np.full(40, -1.0), np.full(40, 3.0)
    r = {
        "t": np.array([2.5, 2.5, 2.5, 1.5]),
        "ts": np.stack([lo, lo, lo, lo]),
        "tp": np.stack([lo, hi, lo, lo]),  # draw 1 fails phase
        "tu": np.stack([hi, lo, lo, lo]),  # draw 0 fails IAAFT
        "acf": np.array([0.9, 0.9, 0.5, 0.9]),
        "eg": np.array([0.5, 0.5, 2.0, 0.5]),  # draws 0, 1, 3: phase gates; draw 2: below 0.8
    }
    out = sd.rule_rates(r, 1)
    assert out["full"].tolist() == [True, False, True, False]
    assert out["F1"].tolist() == [False, True, True, False]
    assert out["F2"].tolist() == [False, False, True, False]
    assert out["rk_shift"].all() and not out["t"][3]
    assert not sd.rule_rates(r, -1)["full"].any()
