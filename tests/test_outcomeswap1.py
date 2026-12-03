"""Offline tests of outcome-swap-1's pure helpers (research/lib/outcomeswap1.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import outcomeswap1 as os1  # type: ignore[import-not-found]  # noqa: E402


def test_label_follows_the_card_order() -> None:
    assert os1.label(10.0, 20.0) == "dose driven"
    assert os1.label(9.9, 10.95) == "outcome-panel driven, not common timing"
    # W38 under this rule (S x O1 9.0, SI x O0 10.1: not clearly over)
    assert os1.label(9.0, 10.1) == "outcome-panel x common-timing driven, like W38"


def test_weak_needs_two_se_of_the_difference() -> None:
    assert os1.weak(11.0, 9.0, 1000)  # 2.0 points < about 2.7
    assert not os1.weak(18.8, 9.0, 1000)


def test_iid_dose_is_demeaned_by_period_and_masked() -> None:
    mask = np.array([[True, True, False], [True, True, True], [False, True, True]])
    x = os1.iid_dose(np.random.default_rng(0), mask, 4)
    assert x.shape == (3, 3, 4)
    assert np.isnan(x[~mask]).all() and np.isfinite(x[mask]).all()
    assert np.allclose(np.nansum(x, axis=1), 0.0)


def test_iid_like_keeps_periods_and_scale() -> None:
    e = {"B": {k: float(k % 7) for k in range(400)}, "A": {5: 1.0, 9: 2.0}}
    out = os1.iid_like(np.random.default_rng(1), e)
    assert {c: sorted(s) for c, s in out.items()} == {c: sorted(s) for c, s in e.items()}
    sd = float(np.std(list(e["B"].values())))
    assert abs(float(np.std(list(out["B"].values()))) / sd - 1) < 0.15


def test_swap_y_replaces_only_the_outcome() -> None:
    rows = [("A", 1, 0.5, 0.1, 0.2), ("B", 2, 0.7, 0.3, 0.4)]
    assert os1.swap_y(rows, [9.0, 8.0]) == [("A", 1, 9.0, 0.1, 0.2), ("B", 2, 8.0, 0.3, 0.4)]
