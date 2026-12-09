"""Offline tests of lane per-market-ir-bonds' pure pieces (research/lib/permarketirbonds.py)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
pb: Any = importlib.import_module("permarketirbonds")

SIX = ("a", "b", "c", "d", "e", "f")


def _mix(seed: int, n_ir: int = 5, n_draw: int = 40) -> np.ndarray:
    rng = np.random.default_rng(seed)
    # pass weight rising with the IR grid
    base = np.linspace(0.0, 0.9, n_ir)[:, None]
    return np.clip(base + 0.05 * rng.standard_normal((n_ir, n_draw)), 0, 1)


def test_joint_six_is_mean_of_per_draw_product() -> None:
    mix = {n: _mix(i) for i, n in enumerate(SIX)}
    cv = pb.bond_curves(mix, SIX, ())
    want = np.prod([1 - mix[n] for n in SIX], axis=0).mean(axis=1)
    assert np.allclose(cv["bond J2 six"], want)
    indep = np.prod([1 - mix[n].mean(axis=1) for n in SIX], axis=0)
    assert np.allclose(cv["bond six, independent"], indep)
    # no addition: "with W74" equals the joint six
    assert np.allclose(cv["bond with W74"], cv["bond J2 six"])


def test_addition_multiplies_independently() -> None:
    mix = {n: _mix(i) for i, n in enumerate(SIX)}
    mix["W74"] = _mix(9)
    cv = pb.bond_curves(mix, SIX, ("W74",))
    assert np.allclose(cv["bond with W74"], cv["bond J2 six"] * (1 - mix["W74"].mean(axis=1)))


def test_first_below_reads_the_grid() -> None:
    f = np.array([1.0, 0.5, 0.08, 0.04, 0.0])
    grid = (0.0, 0.1, 0.2, 0.3, 0.4)
    assert pb.first_below(f, 0.05, grid) == 0.3
    assert pb.first_below(f, 0.10, grid) == 0.2
    assert math.isinf(pb.first_below(np.ones(5), 0.05, grid))


def test_k_is_one_for_a_one_market_yearly_forecast() -> None:
    # c = 1 (one market) and IR at r equal to sqrt(s) gives k = 1
    r = 0.01
    assert math.isclose(pb.k_ratio(1.0, math.sqrt(r / (1 - r)), r), 1.0)
    assert math.isclose(pb.k_ratio(0.5, 2 * math.sqrt(r / (1 - r)), r), 1.0)


def test_surrogate_breadth_is_inverse_square_of_mean_c() -> None:
    c, b = pb.sur_breadth([0.4, 0.6, math.nan])
    assert math.isclose(c, 0.5) and math.isclose(b, 4.0)
