"""p1-joint-null-1: the joint null draws (eras, shared block path, wrap, correlated AR(1)) and the
card's verdict rules. Synthetic data only; no P1 file is read."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "research" / "lib" / "p1jointnull1.py"


@pytest.fixture(scope="module")
def m() -> ModuleType:
    spec = importlib.util.spec_from_file_location("p1jointnull1_under_test", PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_eras_split_at_gaps(m: ModuleType) -> None:
    assert m.eras([5, 3, 4, 10, 11, 4]) == [(3, 5), (10, 11)]


def test_shared_path_is_a_circular_block_bootstrap(m: ModuleType) -> None:
    p = m.shared_path(np.random.default_rng(0), 500)
    assert p.min() >= 0 and p.max() < 500
    steps = np.diff(p)
    cont = (steps == 1) | (steps == -499)
    # mean block 3: about two thirds of the steps continue the block
    assert 0.55 < cont.mean() < 0.78


def test_full_span_segments_take_the_same_calendar_month(m: ModuleType) -> None:
    # two segments over the same 120 months; returns encode the calendar month
    months = np.arange(120, dtype=float)
    p = m.Panel([100, 100], [months, months + 1000])
    paths, share = m.jbb_paths(np.random.default_rng(1), p)
    assert share == 1.0
    assert np.array_equal(paths[1] - 1000, paths[0])  # same source month in both
    assert not np.array_equal(paths[0], months)  # resampled


def test_short_segment_is_joint_inside_its_span_and_wrapped_outside(m: ModuleType) -> None:
    long = np.arange(200, dtype=float) + 100  # value = calendar month
    short = np.arange(30, dtype=float) + 150  # months 150..179, value = month
    p = m.Panel([100, 150], [long, short])
    paths, share = m.jbb_paths(np.random.default_rng(2), p)
    assert 0 < share < 1
    src_long = paths[0][50:80]  # the long segment's source months at targets 150..179
    inside = (src_long >= 150) & (src_long < 180)
    assert np.array_equal(paths[1][inside], src_long[inside])  # joint where the span allows
    assert np.all((paths[1] >= 150) & (paths[1] < 180))  # always the short segment's own values
    assert np.array_equal(paths[1][~inside], 150 + np.mod(src_long[~inside] - 150, 30))


def test_two_eras_are_drawn_separately(m: ModuleType) -> None:
    a = np.arange(60, dtype=float)  # months 0..59
    b = np.arange(100, 160, dtype=float)  # months 100..159
    p = m.Panel([0, 100], [a, b])
    assert p.eras == [(0, 59), (100, 159)]
    paths, share = m.jbb_paths(np.random.default_rng(3), p)
    assert share == 1.0
    assert paths[0].max() < 60 and paths[1].min() >= 100


def test_joint_ar1_keeps_cross_correlation_and_marginals(m: ModuleType) -> None:
    rng = np.random.default_rng(4)
    n = 600
    common = rng.standard_normal(n)
    x1 = 0.01 + 0.05 * (0.8 * common + 0.6 * rng.standard_normal(n))
    x2 = -0.01 + 0.02 * (0.8 * common + 0.6 * rng.standard_normal(n))
    x3 = rng.standard_normal(100)  # no overlap with the others: correlation 0
    p = m.Panel([0, 0, 1000], [x1, x2, x3])
    mm = np.array([x.mean() for x in (x1, x2, x3)])
    sd = np.array([x.std(ddof=1) for x in (x1, x2, x3)])
    phi = np.array([0.0, 0.0, 0.0])
    jar = m.JointAR.fit(p, mm, sd, phi)
    paths = [jar.paths(np.random.default_rng(k)) for k in range(30)]
    c12 = np.mean([np.corrcoef(w[0], w[1])[0, 1] for w in paths])
    assert abs(c12 - 0.64) < 0.06
    assert abs(np.mean([w[0].std() for w in paths]) - sd[0]) < 0.1 * sd[0]
    r = m.residual_corr(p, mm, sd, phi)
    assert r[0, 2] == 0.0 and r[1, 2] == 0.0


def test_psd_fix_gives_unit_diagonal_and_valid_matrix(m: ModuleType) -> None:
    bad = np.array([[1.0, 0.9, -0.9], [0.9, 1.0, 0.9], [-0.9, 0.9, 1.0]])  # not PSD
    r = m.psd(bad)
    assert np.allclose(np.diag(r), 1.0)
    assert np.linalg.eigvalsh(r).min() > -1e-9


def test_verdict_rules_are_kill_only(m: ModuleType) -> None:
    assert m.bond_joint_verdict(0.01) == "Holds, timing beyond autocorrelation"
    assert m.bond_joint_verdict(0.07) == "In between"
    assert m.bond_joint_verdict(0.2) == "Holds only as lower exposure"
    # a joint pass can never lift the stock record's "lower exposure"
    rec = "Holds only as lower exposure"
    assert m.weaker(rec, m.stock_verdict(0.0, 0.0, 0.0)) == rec
    assert m.weaker("Holds, timing beyond autocorrelation", "In between") == "In between"
    assert m.bond_wording(0.01, 0.01, 0.0) == "A"
    assert m.bond_wording(0.01, 0.07, 0.0) == "B"
    assert m.bond_wording(0.01, 0.2, 0.0) == "C"
    assert m.bond_wording(0.2, 0.01, 0.0) == "C"
