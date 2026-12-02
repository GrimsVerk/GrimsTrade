"""Offline tests of panel-tdrop-1's pure statistics (research/lib/paneltdrop1.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import paneltdrop1 as pt  # type: ignore[import-not-found]  # noqa: E402


def test_halving_rule_covers_half_and_sign_cross() -> None:
    assert pt.halves(-2.0, -1.0)  # exactly half
    assert not pt.halves(-2.0, -1.01)
    assert pt.halves(-2.0, 0.3)  # crossed zero
    assert pt.halves(1.5, -0.1)
    assert not pt.halves(1.5, 2.5)  # stronger
    assert not pt.halves(-2.0, float("nan"))
    assert pt.crosses(-2.0, 0.3) and not pt.crosses(-2.0, -0.3)


def test_enumeration_counts_and_fixed_seed_sample() -> None:
    m = [f"M{i:02d}" for i in range(21)]
    assert [len(pt.drop_sets(m, k)) for k in (1, 2, 3)] == [21, 210, 1330]
    a = pt.sample_sets(m, 3, 300)
    assert len(a) == 300 == len(set(a)) and a == pt.sample_sets(m, 3, 300)
    assert pt.sample_sets(m[:7], 3, 300) == pt.drop_sets(m[:7], 3)


def test_fwl_split_sums_to_the_ols_slope_with_dummies() -> None:
    rng = np.random.default_rng(3)
    labels = [c for c in ("AA", "BB", "CC", "DD") for _ in range(30)]
    n = len(labels)
    dose = rng.normal(size=n)
    ctrl = rng.normal(size=n)
    dummies = np.array(
        [[1.0 if lab == c else 0.0 for c in ("AA", "BB", "CC", "DD")] for lab in labels]
    )
    x = np.column_stack([dose, ctrl, dummies])
    y = 0.5 * dose - 0.2 * ctrl + dummies @ np.array([1.0, -1.0, 0.0, 2.0]) + rng.normal(size=n)
    b_ols = np.linalg.lstsq(x, y, rcond=None)[0][0]
    b, parts = pt.fwl_split(x, y, 0, labels)
    assert b == pytest.approx(b_ols, abs=1e-10)
    assert sum(parts.values()) == pytest.approx(b_ols, abs=1e-10)
    assert set(parts) == {"AA", "BB", "CC", "DD"}


def test_summary_line_names_single_and_pair_drops() -> None:
    res1 = [(("AA",), -0.8), (("BB",), -2.5)]
    res2 = [(("AA", "BB"), -1.9)]
    s1 = pt.summarize(-2.0, 1, res1, False)
    s2 = pt.summarize(-2.0, 2, res2, False)
    assert s1.share_halve == 0.5 and s1.halving == [(("AA",), -0.8)]
    assert "rests on <= 2 markets" in pt.summary_line(-2.0, [s1, s2])
    s1b = pt.summarize(-2.0, 1, [(("BB",), -2.5)], False)
    s3 = pt.summarize(-2.0, 3, [(("AA", "BB", "CC"), 0.1), (("AA", "BB", "DD"), -1.5)], False)
    line = pt.summary_line(-2.0, [s1b, pt.summarize(-2.0, 2, res2, False), s3])
    assert "not halved" in line and "50.0%" in line
    assert "weak t" in pt.summary_line(0.4, [s1b])
