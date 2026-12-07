"""Offline tests of research/lib/tally1.py (pure functions)."""

from __future__ import annotations

import importlib
import itertools
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
ty: Any = importlib.import_module("tally1")


def test_at_most_matches_enumeration() -> None:
    p = np.array([[0.1, 0.5], [0.3, 0.2], [0.6, 0.9]])
    for k in range(3):
        got = ty.at_most(p, k)
        for c in range(2):
            want = 0.0
            for outcome in itertools.product((0, 1), repeat=3):
                if sum(outcome) <= k:
                    want += math.prod(p[i, c] if o else 1 - p[i, c] for i, o in enumerate(outcome))
            assert abs(got[c] - want) < 1e-12
    assert np.allclose(ty.at_most(p, 0), ty.all_fail(p))


def test_bounds_order() -> None:
    rng = np.random.default_rng(0)
    p = rng.uniform(0, 0.9, (8, 5))
    groups = [[0, 1, 2, 3, 4, 5], [6, 7]]
    ind = ty.all_fail(p)
    cl = ty.cluster_bound(p, groups)
    na = ty.no_assumption(p)
    assert np.all(ind <= cl + 1e-15) and np.all(cl <= na + 1e-15)


def test_on_fine_sqrt_interpolation() -> None:
    rates = [0.0, 0.1, 0.2, 0.4, 0.6, 0.9]
    f = ty.on_fine(rates)
    for r, v in zip(ty.R_GRID, rates, strict=True):
        assert abs(f[ty.R_FINE.index(r)] - v) < 1e-12
    # midpoint in sqrt(r) between 1% and 4% is 2.25%: halfway between 0.4 and ... (2% is a node)
    k = ty.R_FINE.index(0.0225)
    want = 0.6 + (math.sqrt(0.0225) - math.sqrt(0.02)) / (math.sqrt(0.04) - math.sqrt(0.02)) * 0.3
    assert abs(f[k] - want) < 1e-12


def test_first_below() -> None:
    f = np.linspace(1, 0, len(ty.R_FINE))
    r = ty.first_below(f, 0.5)
    assert f[ty.R_FINE.index(r)] < 0.5 and f[ty.R_FINE.index(r) - 1] >= 0.5
    assert math.isinf(ty.first_below(np.ones(len(ty.R_FINE)), 0.05))


def test_rule_pass_nesting_and_need() -> None:
    z = {
        "b": np.array([[-1.0, -1.0, -1.0, 1.0]]),
        "t": np.array([[-2.5, -2.5, -3.0, 2.5]]),
        "rS": np.array([[2, 2, 1, 1]]),
        "rI": np.array([[1, 3, 1, 1]]),
        "s95": np.array([[2.4, 2.0, 3.5, 1.0]]),
    }
    b2 = ty.rule_pass(z, "b", 2)
    c2 = ty.rule_pass(z, "c", 2)
    d2 = ty.rule_pass(z, "d", 2)
    assert b2.tolist() == [[True, True, True, False]]
    assert c2.tolist() == [[True, False, True, False]]
    assert d2.tolist() == [[True, False, False, False]]
    assert ty.rule_pass(z, "b", 1).tolist() == [[False, False, True, False]]
    assert np.all(d2 <= c2) and np.all(c2 <= b2)


def test_max_real() -> None:
    p_r = np.array([0.5, 0.1, 0.3])
    p_0 = np.zeros(3)
    # m = 1 (0.1): 0.9; m = 2 (+0.3): 0.63; m = 3 (+0.5): 0.315
    assert ty.max_real(p_r, p_0, 0.6) == 2
    assert ty.max_real(p_r, p_0, 0.3) == 3
    assert ty.max_real(p_r, p_0, 0.95) == 0


def test_pair_corr_and_n_eff() -> None:
    rng = np.random.default_rng(1)
    a = rng.standard_normal((50, 3))
    b = a + 5.0  # per-market shift only
    b[:5, 0] = np.nan
    r, n = ty.pair_corr(a, b)
    assert abs(r - 1.0) < 1e-12 and n == 145
    assert abs(ty.n_eff(np.eye(4)) - 4.0) < 1e-12
    assert abs(ty.n_eff(np.ones((4, 4))) - 1.0) < 1e-9
