"""Offline tests for research/lib/regimenull5.py (lane regime-null-5)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
r5: Any = importlib.import_module("regimenull5")
r4: Any = importlib.import_module("regimenull4")


def _sims(s: int, seed: int) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    return {
        "t": rng.normal(-1.5, 1.5, s),
        "F0": rng.normal(0, 1, (s, 40)),
        "PH": rng.normal(0, 1, (s, 40)),
        "IA": rng.normal(0, 1, (s, 40)),
        "acf1": rng.uniform(0.7, 1.0, s),
        "egap": rng.uniform(0, 2, s),
        "dx": rng.normal(-0.4, 0.4, s),
        "dy": rng.normal(0.3, 0.2, s),
        "brk": rng.integers(30, 170, s),
    }


def test_masks_without_the_t_null_equal_regime_null_4s() -> None:
    c = np.arange(2000, 2200)
    r = _sims(300, 1)
    with_bp = dict(r, BP=np.zeros((300, 399)))
    for sign in (-1, 1):
        a = r5.masks(r, sign, c, 2100, 24)
        b = r4.masks(with_bp, sign, c, 2100, 24)
        for k in ("SQ-both", "B", "B-flag", "STEP", "FLAG", "STEP&FLAG"):
            assert (a[k] == b[k]).all()
        assert (a["B"] <= a["SQ-both"]).all()  # (b) only kills


def test_pooled_rate_is_the_mean_of_equal_seeds() -> None:
    c = np.arange(2000, 2200)
    a, b = _sims(400, 2), _sims(400, 3)
    pa, pb = r5.rates(a, c, 2100, 24), r5.rates(b, c, 2100, 24)
    pp = r5.rates(r5.pool([a, b]), c, 2100, 24)
    for k in ("SQ-both", "B"):
        for i in (0, 1):
            assert abs(pp[k][i] - (pa[k][i] + pb[k][i]) / 2) < 1e-9
    # BP arrays of an old checkpoint are dropped, other keys kept
    assert "BP" not in r5.pool([dict(a, BP=np.zeros((400, 3))), b])


def test_verdict_needs_both_lines() -> None:
    ok_size = {("X", "S"): {"B": (6.9, 1.0)}, ("Y", "G"): {"B": (3.0, 2.0)}}
    ok_pow = {"X": {"SQ-both": 30.0, "B": 26.0}, "Y": {"SQ-both": 25.0, "B": 24.0}}
    assert "qualifies" in r5.verdict(ok_size, ok_pow)[-1]
    bad_size = {("X", "S"): {"B": (7.6, 1.0)}}
    assert "not adopted" in r5.verdict(bad_size, ok_pow)[-1]
    bad_pow = {"X": {"SQ-both": 30.0, "B": 24.9}}
    assert "not adopted" in r5.verdict(ok_size, bad_pow)[-1]
