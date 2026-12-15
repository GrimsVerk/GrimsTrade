"""Offline tests for pass-size-check-1's simulation pieces (synthetic only, no data file)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
m: Any = importlib.import_module("passsizecheck1")


def test_noise_cells_have_unit_variance_and_the_stated_memory() -> None:
    rng = np.random.default_rng(0)
    for cell in m.CELLS:
        x = m.unit_process(rng, (4000, 200), cell, 12)
        assert abs(x.var() - 1) < 0.05, cell.name
    slow = m.unit_process(rng, (6000, 100), m.CELLS[2], 12)
    a12 = np.mean(slow[12:] * slow[:-12])
    assert abs(a12 - 0.2 * 0.5) < 0.03  # a fifth of the variance at annual ac 0.5
    stale = m.unit_process(rng, (6000, 100), m.CELLS[3], 12)
    a1 = np.mean(stale[1:] * stale[:-1])
    assert abs(a1 - 0.6 * 0.5) < 0.03  # 60% at monthly ac 0.5


def test_panel_noise_common_share() -> None:
    x = m.panel_noise(np.random.default_rng(1), 20000, 2, m.CELLS[0], 12)
    assert abs(np.corrcoef(x.T)[0, 1] - m.COMMON) < 0.03


def test_ic_and_pass_rule() -> None:
    sig = np.tile(np.arange(10.0), (6, 1))
    assert np.allclose(m.ic_series(sig, sig), 1.0)
    ic = np.array([[0.1, 0.12, 0.09, 0.11], [0.1, 0.12, -0.3, -0.2]])
    got = m.ic_pass(ic, 3.0)
    assert got.tolist() == [True, False]


def test_sleeve_signal_lag_and_reentry_phase() -> None:
    r = np.array([0.01] * 12 + [-0.2] + [0.01] * 3 + [0.3] + [0.01] * 10)
    pos, net = m.sleeve(r)
    assert np.isnan(pos[:12]).all() and pos[12] == 1.0  # 12 returns known at end of month 11
    assert pos[13] == 0.0  # the -20% month turns the 12-month return negative
    k = int(np.argmax((pos[1:] == 1.0) & (pos[:-1] == 0.0))) + 1
    ph, n = m.phase_flags(pos, 12)
    assert n == 1 and ph[k : k + 6].all() and not ph[:k].any() and not ph[k + 6 :].any()
    assert math.isclose(net[12], -0.2 - m.RE_COST)  # held into the fall, entry cost paid


def test_sharpe_from_sums() -> None:
    x = np.array([0.01, 0.03, -0.01, 0.02])
    s = np.array([len(x), x.sum(), (x * x).sum()])
    assert math.isclose(m.sharpe_from(s), x.mean() / x.std(ddof=1) * math.sqrt(12))
    assert math.isnan(m.sharpe_from(np.array([1.0, 0.01, 0.0001])))


def test_p1_design_matches_the_record() -> None:
    d = m.p1_design()
    assert len(d) == 54
    assert abs(sum(n for _, n in d) - 10_795) < 60
    assert all(a >= m.P1_FIRST and a + n + 12 <= m.P1_LAST for a, n in d)


def test_calendar_covers_every_series() -> None:
    months, idx = m.calendar()
    assert len(idx) == 25
    for (_, a, b), (i, j) in zip(m.J25, idx, strict=True):
        assert months[i] == m.ym(*a) and months[j] == m.ym(*b)
