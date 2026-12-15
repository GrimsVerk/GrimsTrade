"""Offline tests of research/lib/killswitch1.py (stop-rule card; synthetic, no data, no git)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
ks: Any = importlib.import_module("killswitch1")


def test_look_t_is_nw_t_on_each_prefix() -> None:
    rng = np.random.default_rng(3)
    x = rng.standard_normal((4, 30)) + 0.1
    t = ks.look_t(x, looks=(6, 12, 30))
    assert t.shape == (4, 3)
    for j, k in enumerate((6, 12, 30)):
        assert np.allclose(t[:, j], ks.fp.nw_t(x[:, :k]))


def test_first_stop_takes_the_first_crossing() -> None:
    thr = np.array([-3.0, -2.0, -1.0])
    t = np.array([[0.0, -2.5, -5.0], [-4.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, -1.0, -1.0]])
    assert list(ks.first_stop(t, thr, looks=(6, 7, 8))) == [7, 6, 0, 8]


def test_calibration_keeps_the_false_stop_rate() -> None:
    # marginal sample and a calibration set from the same law: the rule's T must stop <= rate
    rng = np.random.default_rng(5)
    marg = np.sort(rng.standard_normal((20_000, 5)), axis=0)
    cal = rng.standard_normal((20_000, 5))
    q = ks.q_for_rate(ks.min_rank(cal, marg), 0.05)
    thr = ks.thresholds(marg, q)
    rate = (ks.first_stop(cal, thr, looks=(1, 2, 3, 4, 5)) > 0).mean()
    assert 0.040 <= rate <= 0.050
    # five independent looks: per-look q near 1 - 0.95^(1/5)
    assert abs(q - (1 - 0.95**0.2)) < 0.002


def test_summarise_counts_and_half_month() -> None:
    stop = np.array([0, 6, 12, 30, 0, 0, 100, 0])
    s = ks.summarise(stop)
    assert s["stopped_by"]["12"] == 2 / 8
    assert s["stopped_by"]["120"] == 4 / 8
    assert s["half_stopped_by_month"] == 100
    assert ks.summarise(np.array([0, 0, 5]))["half_stopped_by_month"] is None


def test_broken_book_is_two_monthly_sd_a_month() -> None:
    ir = dict(ks.IRS_OPER)["broken"]
    assert abs(ks.fp.plant_mu(ir, ks.PPY) + 2.0) < 1e-12
    assert len(ks.LOOKS) == 115 and ks.LOOKS[0] == 6 and ks.LOOKS[-1] == 120
