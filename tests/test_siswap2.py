"""Offline tests of si-swap-2's pure helpers (research/lib/siswap2.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
import siswap2 as ss2  # type: ignore[import-not-found]  # noqa: E402


def test_iid_cells_masked_not_demeaned() -> None:
    mask = np.array([[True, False], [True, True], [False, True]])
    x = ss2.iid_cells(np.random.default_rng(0), mask, 3)
    assert x.shape == (3, 2, 3)
    assert np.isnan(x[~mask]).all() and np.isfinite(x[mask]).all()
    assert not np.allclose(x[1].sum(axis=0), 0.0)


def test_si_vs_s_needs_two_se() -> None:
    assert ss2.si_vs_s(18.8, 1000, 10.1, 1000) == "S > SI"  # W38
    assert ss2.si_vs_s(10.42, 4000, 12.22, 4000) == "SI > S"  # W63 fresh draws
    assert ss2.si_vs_s(6.0, 2000, 7.0, 2000) == "SI = S"


def test_lane_label_unresolved_without_excess() -> None:
    assert ss2.lane_label(6.1, 6.0, 6.5, 2000)[1] == "unresolved"
    assert ss2.lane_label(18.8, 9.0, 10.1, 1000)[1] == "common timing"
    assert ss2.lane_label(18.8, 9.0, 12.0, 1000)[1] == "not common timing"
    assert ss2.lane_label(18.8, 12.0, 12.0, 1000)[1] == "not common timing"  # dose driven


def test_tally_three_of_six() -> None:
    v = {"a": "SI > S", "b": "SI > S", "c": "S > SI", "d": "SI = S"}
    assert ss2.tally(v) == (2, False)
    assert ss2.tally({**v, "e": "SI > S"}) == (3, True)


def test_known_designs_give_the_recorded_comparisons() -> None:
    got = {k: ss2.si_vs_s(*v) for k, v in ss2.KNOWN.items()}
    assert got == {"W38": "S > SI", "W50": "S > SI", "W63": "SI > S"}
