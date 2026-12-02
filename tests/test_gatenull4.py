"""Offline tests for research/lib/gatenull4.py (lane gate-null-4)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
g4: Any = importlib.import_module("gatenull4")
dk_fit: Any = importlib.import_module("gatepower").dk_fit


def test_nw_t_cols_matches_dk_fit() -> None:
    rng = np.random.default_rng(1)
    n = 150
    z = np.column_stack([np.ones(n), rng.standard_normal((n, 2))])
    y = rng.standard_normal(n)
    x = rng.standard_normal((n, 3))
    period = np.arange(500, 500 + n)
    b, t = g4.nw_t_cols(y, z, x, period, 5)
    for j in range(3):
        bj, tj = dk_fit(np.column_stack([x[:, j], z]), y, period, 5, 0)
        assert abs(b[j] - bj) < 1e-10
        assert abs(t[j] - tj) < 1e-8


def test_nw_t_cols_gaps_match_dk_fit() -> None:
    rng = np.random.default_rng(2)
    n = 120
    period = np.concatenate([np.arange(0, 60), np.arange(80, 140)])
    z = np.ones((n, 1))
    y = rng.standard_normal(n)
    x = rng.standard_normal((n, 1))
    _, t = g4.nw_t_cols(y, z, x, period, 12)
    _, tj = dk_fit(np.column_stack([x[:, 0], z]), y, period, 12, 0)
    assert abs(t[0] - tj) < 1e-8


def test_rank_and_gate_rule() -> None:
    shift = np.array([[0.0, -1.0, -2.5, 1.0]])
    t = np.array([-2.2])
    assert g4.rank_pred(t, shift, -1)[0] == 2  # only -2.5 is lower
    assert g4.rank_pred(t, shift, 1)[0] == 4
    assert g4.gate_pass(t, shift, None, -1)[0]
    assert not g4.gate_pass(t, shift, None, 1)[0]
    # centring on the shifted median (-0.5) moves t to -1.7: fails the t condition
    assert not g4.gate_pass(t, shift, None, -1, centre=True)[0]
    surr = np.array([[-3.0, -2.9, 0.0, 0.0]])
    assert not g4.gate_pass(t, shift, surr, -1)[0]


def test_regime_delta_and_break_shape() -> None:
    months = np.arange(g4.CUT - 24, g4.CUT + 24)
    x = np.where(months >= g4.CUT, 1.0, 0.0)
    assert g4.regime_delta(x, months) > 0
    step = g4.break_shape(months, "step", -1.0)
    assert step[months >= g4.CUT].min() == -1.0 and step[months < g4.CUT].max() == 0.0
    dip = g4.break_shape(np.arange(g4.CUT, g4.CUT + 70), "dip", -1.0)
    assert dip[:60].max() == -1.0 and dip[60:].min() == 0.0


def test_ar1_and_surrogates_keep_shape() -> None:
    rng = np.random.default_rng(3)
    x = g4.ar1_paths(rng, 4000, 2, 0.9)
    assert abs(x.std() - 1.0) < 0.15
    s = g4.phase_surr_batch(rng, x[:512], 3)
    assert s.shape == (512, 2, 3)
    amp = np.abs(np.fft.rfft(x[:512, 0] - x[:512, 0].mean()))
    amp_s = np.abs(np.fft.rfft(s[:, 0, 1] - s[:, 0, 1].mean()))
    assert np.allclose(amp[1:-1], amp_s[1:-1], atol=1e-8)


def test_run_cell_is_deterministic_and_reports_rates() -> None:
    rng = np.random.default_rng(4)
    months = np.arange(g4.mi(2000, 1), g4.mi(2016, 1))
    n = len(months)
    oc = g4.Outcome(months, rng.standard_normal(n), np.ones((n, 1)), 3)
    cell = g4.SimCell(0.9, "step", -1.0, sims=20, seed=1)
    d0, d1 = g4.mi(1990, 1), g4.mi(2017, 1)
    a = g4.run_cell(oc, cell, d0, d1, batch=10)
    b = g4.run_cell(oc, cell, d0, d1, batch=10)
    assert a == b
    assert 0.0 <= a["sq_both_neg"] <= 100.0
    assert a["sq_both_neg"] <= a["sq_shift_neg"]


def test_verdict_text() -> None:
    s1 = np.array([0.0, -1.0, -0.5, 1.0])
    s2 = np.array([0.0, 0.0, 0.0, 0.0])
    assert g4.verdict_text(-1, -2.5, s1, s2) == "t -2.50, ranks 1/1: pass / pass"
    assert g4.verdict_text(-1, -2.5, s1, s2, True).startswith("t -2.25, ranks 1/1: pass")
