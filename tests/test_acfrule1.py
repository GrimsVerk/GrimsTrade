"""Offline tests for lane acf-rule-1 (research/lib/acfrule1.py)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

ar: Any = importlib.import_module("acfrule1")
gp: Any = importlib.import_module("gatepower")


def test_fwl_t_equals_dk_fit() -> None:
    rng = np.random.default_rng(0)
    n = 300
    z = np.column_stack([np.ones(n), rng.standard_normal((n, 3))])
    x = rng.standard_normal((n, 4))
    y = z @ np.array([0.1, 0.5, -0.2, 0.3]) + 0.2 * x[:, 0] + rng.standard_normal(n)
    b, t = ar.fwl_t(y, z, x, 12)
    for j in range(4):
        bj, tj = gp.dk_fit(np.column_stack([x[:, j], z]), y, np.arange(n, dtype=float), 12, 0)
        assert abs(b[j] - bj) < 1e-8
        assert abs(t[j] - tj) < 1e-8


def test_jitter_var_hits_target_acf() -> None:
    rng = np.random.default_rng(1)
    cell = ar.SynthCell("J", 0.95, 0.7)
    x, slow = ar.synth_dose(rng, 200_000, cell)
    r1, phi12, ratio = ar.robust_root(x, 12)
    assert abs(float(r1) - 0.7) < 0.01
    assert abs(float(ratio) - 0.95) < 0.02  # the ARMA ratio recovers the slow root
    # phi_L = c^(1/L) phi with c = rho1 / phi: slightly below the slow root
    assert abs(float(phi12) - (0.7 / 0.95) ** (1 / 12) * 0.95) < 0.02
    assert ar.jitter_var(0.7, 0.7) == 0.0


def test_pooled_acf_and_implied_root() -> None:
    s = {t: float(t % 2) for t in range(100)}  # alternating: acf1 -1, acf2 +1
    assert abs(ar.pooled_acf({"a": s}, 1) + 1) < 0.03
    assert abs(ar.pooled_acf({"a": s}, 2) - 1) < 0.03
    assert math.isnan(ar.implied_root(-0.1, 12))
    assert abs(ar.implied_root(0.8**12, 12) - 0.8) < 1e-12


def test_lowfreq_share_and_class() -> None:
    t = np.arange(480)
    assert ar.lowfreq_share(np.sin(2 * np.pi * t / 120), 24) > 0.99
    assert ar.lowfreq_share(np.sin(2 * np.pi * t / 4), 24) < 0.01
    p = ar.Persist(0.69, 0.63, 0.25, 12, 0.89, 0.91, 0.5, 0.5, 100)
    assert ar.jitter_class(p) == "persistent beneath jitter"
    q = ar.Persist(0.40, 0.12, 0.12, 2, 0.34, 0.30, math.nan, math.nan, 100)
    assert ar.jitter_class(q) == "genuinely low persistence"


def test_surrogate_family_switch() -> None:
    assert ar.surrogate_family(np.array([0.0, 1.0, -1.0, 0.1])) == "phase"
    assert ar.surrogate_family(np.array([0.0, 0.1, 0.2, 3.0])) == "iaaft"
