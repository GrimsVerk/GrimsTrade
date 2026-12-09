"""Offline tests of gate-power-2's pure pieces (research/lib/gatepower2.py)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
gp: Any = importlib.import_module("gatepower2")


def test_split_columns_partition_dummies() -> None:
    mk = np.array([0, 1, 2, 0, 1, 2])
    x = np.column_stack(
        [np.arange(6.0), (mk[:, None] == np.arange(3)).astype(float), np.ones(6) * 3.5]
    )
    got = gp.split_columns(x, 0)
    assert got is not None
    assert list(got[0]) == list(mk)
    assert got[1] == [4]


def test_split_columns_constant_plus_dummies() -> None:
    # constant + two dummies (base market has none) + one control
    d1 = np.array([0, 1, 0, 0, 1, 0.0])
    d2 = np.array([0, 0, 1, 0, 0, 1.0])
    x = np.column_stack([np.arange(6.0), np.ones(6), d1, d2, np.linspace(0, 1, 6)])
    got = gp.split_columns(x, 0)
    assert got is not None
    assert list(got[0]) == [0, 1, 2, 0, 1, 2]
    assert got[1] == [4]


def test_split_columns_single_series() -> None:
    x = np.column_stack([np.arange(5.0), np.ones(5), np.arange(5.0) ** 2])
    got = gp.split_columns(x, 0)
    assert got is not None
    assert set(got[0].tolist()) == {0}
    assert got[1] == [2]


def test_split_columns_period_dummy_stays_control() -> None:
    per = np.array([1, 1, 2, 2])
    mk = np.array([0, 1, 0, 1])
    x = np.column_stack([np.arange(4.0), (mk == 0).astype(float), (mk == 1).astype(float),
                         (per == 2).astype(float)])  # fmt: skip
    got = gp.split_columns(x, 0, per)
    assert got is not None
    assert list(got[0]) == [0, 1, 0, 1]
    assert got[1] == [3]


def test_split_columns_none_without_constant() -> None:
    x = np.column_stack([np.arange(4.0), np.arange(4.0) ** 2])
    assert gp.split_columns(x, 0) is None


def test_infer_shift_recovers_k_with_ties() -> None:
    rng = np.random.default_rng(1)
    base = np.repeat(rng.standard_normal(40), 3)  # a step dose, many ties
    known = {(0, p): float(v) for p, v in enumerate(base) if p >= 30}
    rows = [(0, p) for p in range(60, 120)]
    vals = np.array([base[p - 25] for p in range(60, 120)])
    assert gp.infer_shift(known, rows, vals) == 25


def test_infer_shift_none_for_a_permutation() -> None:
    rng = np.random.default_rng(2)
    base = rng.standard_normal(100)
    known = {(0, p): float(v) for p, v in enumerate(base)}
    rows = [(0, p) for p in range(100)]
    assert gp.infer_shift(known, rows, rng.permutation(base)) is None


def test_n_eff_iid_and_persistent() -> None:
    rng = np.random.default_rng(3)
    iid = rng.standard_normal(2000)
    assert 1500 < gp.n_eff_series(iid) <= 2000
    ar = np.zeros(2000)
    for i in range(1, 2000):
        ar[i] = 0.9 * ar[i - 1] + rng.standard_normal()
    assert gp.n_eff_series(ar) < 250


def test_need_of() -> None:
    assert gp.need_of(40) == 2
    assert gp.need_of(20) == 1
    assert gp.need_of(5) == 1
    assert gp.need_of(40, 1) == 1


def test_rule_b_and_rates() -> None:
    b = np.array([[-1.0, -1.0, 1.0, -1.0]])
    t = np.array([[-2.5, -1.9, -3.0, -2.1]])
    rs = np.array([[1, 1, 1, 3]])
    assert gp.rule_b(b, t, rs, 2).tolist() == [[True, False, False, False]]
    z = {"b": b, "t": t, "rS": rs}
    r = gp.gate_rates(z, 40, 2)
    assert r["a"] == [0.5] and r["b"] == [0.25]
    assert gp.gate_rates(z, 0, 1)["b"] == [0.5]  # no shift family: rule (a)


def test_r_at_interpolates() -> None:
    grid = (0.0, 0.005, 0.01, 0.02, 0.04)
    assert math.isclose(gp.r_at([0.02, 0.3, 0.6, 0.8, 0.9], 0.5, grid), 0.005 + 0.005 * 2 / 3)
    assert gp.r_at([0.02, 0.1, 0.2, 0.3, 0.4], 0.5, grid) == math.inf


def test_classify() -> None:
    assert gp.classify(0.55, 0.99) == "realistic"
    assert gp.classify(0.3, 0.85) == "moderate"
    assert gp.classify(0.2, 0.6) == "large only"


def test_plain_reason_hides_paths() -> None:
    home = str(Path.home())
    msg = f"FileNotFoundError: No such file or directory: '{home}/data/x.csv'"
    assert home not in gp.plain_reason(msg)
