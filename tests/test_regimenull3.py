"""Offline tests for research/lib/regimenull3.py (lane regime-null-3)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
r3: Any = importlib.import_module("regimenull3")
r2: Any = importlib.import_module("regimenull2")


def test_cut_rule_uses_only_cuts_strictly_inside_the_window() -> None:
    c = np.arange(100, 200)
    assert [len(r) for r in r3.cut_regimes(c, [150])] == [50, 50]
    # a cut at the first row or before it, or after the last row: one regime
    for k in (50, 100, 200, 300):
        assert [len(r) for r in r3.cut_regimes(c, [k])] == [100]
    # a cut at the last row: a one-row later regime, kept
    assert [len(r) for r in r3.cut_regimes(c, [199])] == [99, 1]
    # several cuts, unsorted
    assert [len(r) for r in r3.cut_regimes(c, [170, 120])] == [20, 50, 30]


def test_single_cut_matches_regime_null_2() -> None:
    c = np.array([3, 5, 9, 10, 14, 20, 21])
    a = r3.cut_regimes(c, [10])
    b = r2.regime_rows(c, 10)
    assert [x.tolist() for x in a] == [x.tolist() for x in b]


def test_gating_measures_match_the_gate() -> None:
    rng = np.random.default_rng(1)
    x = np.cumsum(rng.standard_normal((300, 3)), axis=0)
    a = r3.acf1_cols(x)
    for j in range(3):
        assert np.isclose(a[j], np.corrcoef(x[1:, j], x[:-1, j])[0, 1])
        assert np.isclose(r3.end_gap_cols(x)[j], abs(x[-1, j] - x[0, j]) / x[:, j].std(ddof=1))


def _cell(t: float, f0: float, ph: float, ia: float, acf1: float, egap: float, bp: float) -> Any:
    one = np.ones((1, 40))
    return {
        "t": np.array([t]),
        "F0": f0 * one,
        "PH": ph * one,
        "IA": ia * one,
        "acf1": np.array([acf1]),
        "egap": np.array([egap]),
        "BP": bp * np.ones((1, 399)),
    }


def test_full_rule_masks() -> None:
    # t 2.5 beats the shifted and IAAFT placebos (0) but not the phase ones (3)
    r = _cell(2.5, 0.0, 3.0, 0.0, 0.9, 0.5, 0.0)
    m = r3.masks(r, 1)
    assert m["SQ"][0] and m["TN"][0]
    assert not m["SQ-both"][0] and not m["TN-both"][0] and not m["K"][0]  # phase gates
    r["egap"] = np.array([1.5])  # IAAFT gates instead
    m = r3.masks(r, 1)
    assert m["SQ-both"][0] and m["TN-both"][0] and m["K"][0]
    r["acf1"] = np.array([0.5])  # surrogate leg does not gate
    r["egap"] = np.array([0.5])
    assert r3.masks(r, 1)["SQ-both"][0]
    # TN passes at a t below 2 when the null sits lower; SQ does not
    r = _cell(1.5, 0.0, 0.0, 0.0, 0.9, 0.5, -1.0)
    m = r3.masks(r, 1)
    assert m["TN-both"][0] and not m["SQ"][0] and not m["K"][0]
    # wrong side
    assert not r3.masks(r, -1)["TN"][0]


def test_verdict_follows_the_card_order() -> None:
    ok = {"SQ": (3.0, 3.0), "SQ-both": (2.0, 2.0), "TN": (4.0, 4.0), "TN-both": (3.0, 3.0),
          "K": (2.0, 2.0)}  # fmt: skip
    size = {("D86f", "G"): ok, ("D46f", "G"): ok}
    pw = {"D86": {"SQ-both": 40.0, "TN-both": 45.0, "K": 38.0}}
    assert "1. TN-both proposed" in r3.verdict(size, pw)[-1]
    pw = {"D46": {"SQ-both": 40.0, "TN-both": 30.0, "K": 37.0}}
    assert "2. size-safe, costly; K proposed" in r3.verdict(size, pw)[-1]
    bad = dict(ok, TN=(7.6, 4.0))
    size = {("D86f", "R"): bad, ("D86f", "G"): ok, ("D46f", "G"): ok}
    out = r3.verdict(size, {"D86": {"SQ-both": 40.0, "TN-both": 40.0, "K": 40.0}})
    assert "3. not size-safe" in out[-1] and "D86f R b<0 7.6" in out[0]
