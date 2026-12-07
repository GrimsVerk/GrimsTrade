"""Offline tests of the size matching in research/lib/p2size1.py."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
ps: Any = importlib.import_module("p2size1")
pp: Any = importlib.import_module("panelpower1")


def test_matched_prob_hits_size_exactly() -> None:
    bs = np.ones((2, 10), dtype=bool)
    rp = np.array([[1, 1, 2, 2, 3, 5, 0, 7, 9, 9], [1, 1, 1, 2, 2, 2, 3, 4, 4, 0]])
    prob, m, q = ps.matched_prob(bs, rp, 0.3)
    assert m == 2 and abs(q - 0.5) < 1e-12
    assert abs(prob[0].mean() - 0.3) < 1e-12
    assert abs(prob[1].sum() - (3 + 0.5 * 3)) < 1e-12


def test_matched_prob_deterministic_and_zero() -> None:
    bs = np.ones((1, 4), dtype=bool)
    rp = np.array([[1, 2, 3, 4]])
    prob, m, q = ps.matched_prob(bs, rp, 0.5)
    assert m == 2 and q == 1.0 and prob.sum() == 2
    prob, m, _ = ps.matched_prob(bs, rp, 0.0)
    assert m == 0 and prob.sum() == 0


def test_matched_c_and_reading() -> None:
    z = {
        "b": -np.ones((1, 4)),
        "t": np.array([[-2.1, -2.5, -3.0, -1.0]]),
        "rS": np.ones((1, 4), dtype=int),
        "rP": np.ones((1, 4), dtype=int),
    }
    assert ps.matched_c(z, 0.25) == 2.51
    res = {g: {"r": {"0.01": {"D_fm": v}}} for g, v in zip(pp.GATES, (6, 5, -1, 0), strict=True)}
    assert ps.reading(res) == "recommend proposal 2"
    res["W53"]["r"]["0.01"]["D_fm"] = -5
    assert ps.reading(res) == "no material difference"
