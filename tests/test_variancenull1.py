"""Offline tests for lane variance-null-1 (research/cards/variance-null-1.md): the batched fitter
with a dose read by month index, the null generators, the ranks and the gate-rule masks.
Synthetic rows only."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _mod(name: str) -> Any:
    sys.path.insert(0, str(LIB))
    try:
        return importlib.import_module(name)
    finally:
        sys.path.remove(str(LIB))


def _design(v: Any, n: int = 160, first: int = 110, lags: int = 3, seed: int = 4) -> Any:
    rng = np.random.default_rng(seed)
    c = np.column_stack([np.ones(n), rng.standard_normal((n, 2)).cumsum(axis=0)])
    y = np.convolve(rng.standard_normal(n + 2), np.ones(3), mode="valid")
    return v.Design("T", y, c, np.arange(first, first + n), lags)


def test_fit_t_equals_wide28_fit_at_every_shift() -> None:
    v, w28 = _mod("variancenull1"), _mod("wide28")
    des = _design(v)
    rng = np.random.default_rng(9)
    dose = rng.standard_normal(300).cumsum()
    m0 = 1000  # month index of dose[0]; row i is month m0 + pos[i]
    rows = {
        m0 + int(p): (float(des.y[i]), {"a": float(des.c[i, 1]), "b": float(des.c[i, 2])})
        for i, p in enumerate(des.pos)
    }
    dd = {m0 + i: float(x) for i, x in enumerate(dose)}
    spec = w28.Spec(h=3, lags=3, ctrl=("a", "b"), first=min(rows), last=max(rows))
    ks = (0, 25, 61, 103)
    got = v.fit_t(des, dose, ks)[0]
    want = [w28.fit(rows, dd, spec, k)[1] for k in ks]
    assert np.allclose(got, want, atol=1e-9)
    two = v.fit_t(des, np.column_stack([dose, -2 * dose]), ks)
    assert np.allclose(two[1], -two[0], atol=1e-9)  # the sign flips, the scale does not matter


def test_generators_shape_memory_and_trend() -> None:
    v = _mod("variancenull1")
    real = np.random.default_rng(1).standard_normal(400).cumsum()
    out = {}
    for gen in v.GENERATORS:
        a = v.null_doses(np.random.default_rng(2), gen, 400, 30, 0.95, real)
        b = v.null_doses(np.random.default_rng(2), gen, 400, 30, 0.95, real)
        assert a.shape == (400, 30) and np.array_equal(a, b)
        out[gen] = a
    assert abs(float(np.median(v.acf1(out["WN"])))) < 0.1
    assert 0.85 < float(np.median(v.acf1(out["AR"]))) < 0.99
    assert np.allclose(np.sort(out["IV"][:, 0]), np.sort(real))  # same values, new order
    assert float(np.median(v.end_gap(out["TR"]))) > 1.5
    assert float(np.median(v.end_gap(out["AR"]))) < 1.5


def test_ranks_and_gate_masks() -> None:
    v = _mod("variancenull1")
    t0 = np.array([-3.0, -3.0, -1.0, 2.5])
    plac = np.tile(np.linspace(-2.9, 2.0, 40), (4, 1))
    assert v.lower_rank(t0, plac).tolist() == [1, 1, 17, 41]
    assert v.upper_rank(t0, plac).tolist() == [41, 41, 25, 1]
    acf = np.array([0.9, 0.5, 0.9, 0.9])
    gap = np.array([0.5, 0.5, 2.0, 0.5])
    wide = np.tile(np.linspace(-4, 4, 40), (4, 1))  # true t -3 is not in the bottom two here
    m = v.side_masks(t0, plac, wide, plac, acf, gap, -1)
    assert m["S"].tolist() == [True, True, False, False]
    assert m["P"].tolist() == [False, False, False, False]
    # draw 0: phase family gates (gap <= 1) and fails; draw 1: acf < 0.8, no surrogate gate
    assert m["B"].tolist() == [False, True, False, False]
    assert m["G"].tolist() == [False, True, False, False]
    m2 = v.side_masks(t0, plac, plac, wide, acf, np.array([2.0, 0.5, 2.0, 0.5]), -1)
    assert m2["F"].tolist() == [False, True, False, False]  # IAAFT for draw 0, phase for 1
    assert v.side_masks(t0, plac, plac, None, acf, gap, 1)["T"].tolist() == [0, 0, 0, 1]


def test_simulate_batch_is_reproducible() -> None:
    v = _mod("variancenull1")
    des = _design(v)
    real = np.random.default_rng(5).standard_normal(270).cumsum()
    a = v.simulate_batch([des], "AR", 0, 6, 0.9, real, np.random.default_rng(3))
    b = v.simulate_batch([des], "AR", 0, 6, 0.9, real, np.random.default_rng(3))
    assert a.keys() == b.keys() and all(np.array_equal(a[k], b[k]) for k in a)
    assert a["T__ts"].shape == (6, 40) and a["T__tp"].shape == (6, 40)
    assert a["T__ti"].shape == (6, 40)
    s = v.summarise(a, "T")
    assert s["draws"] == 6 and set(s["pred"]) >= {"T", "S", "P", "I", "F", "B", "G"}
