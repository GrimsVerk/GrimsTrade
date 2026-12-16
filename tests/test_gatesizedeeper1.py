"""Offline tests of gate-size-deeper-1's pure pieces (research/lib/gatesizedeeper1.py)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
gd: Any = importlib.import_module("gatesizedeeper1")


def test_need_of_five_percent() -> None:
    assert gd.need_of(40) == 2 and gd.need_of(200) == 10 and gd.need_of(10) == 1


def test_conditions_read_the_gating_family() -> None:
    c = gd.conditions(
        "k = 25..103 months, earlier only; 40 IAAFT surrogates (both gating; phase shown)"
    )
    assert c == {"surr": "iaaft", "joint": None}
    c = gd.conditions("earlier-dose calendars; 40 phase surrogates (gating, acf1 0.9; IAAFT shown)")
    assert c == {"surr": "phase", "joint": None}
    c = gd.conditions(
        "calendars (gating); 1,000 shared-phase joint surrogates (#284, seed 2612, gating)"
    )
    assert c == {"surr": None, "joint": "shared"}
    c = gd.conditions("calendars (gating); 1,000 phase surrogates (seed 8112, gating)")
    assert c == {"surr": None, "joint": "phase"}
    c = gd.conditions(
        "k = 25..103; 40 multivariate phase surrogates with shared phases (both gating)"
    )
    assert c == {"surr": "shared", "joint": None}
    assert gd.conditions("k = 25..103 months, earlier only") == {"surr": None, "joint": None}


def test_full_pass_needs_every_condition() -> None:
    t0 = np.array([-2.5, -2.5, -1.0, -3.0])
    cal = np.array([[0.0, -3.0, 0.0, 0.0], [0.0, -3.0, 0.0, 0.0]])  # draw 1 ranks 3 of 3
    sur = np.array([[-4.0, 0.0, 0.0, 0.0]] * 1)  # draw 0 ranks 2 of 2
    assert gd.full_pass(t0, []).tolist() == [True, True, False, True]
    assert gd.full_pass(t0, [(cal, 1)]).tolist() == [True, False, False, True]
    assert gd.full_pass(t0, [(cal, 1), (sur, 1)]).tolist() == [False, False, False, True]


def test_flag_rule() -> None:
    nom = gd.NOMINAL
    assert (
        gd.flag_of({"Gaussian": nom, "t(4)": nom, "slow20": nom, "stale": 2.1 * nom}) == "flagged"
    )
    assert (
        gd.flag_of({"Gaussian": nom, "t(4)": nom, "slow20": 2.1 * nom, "stale": nom})
        == "stress note"
    )
    assert (
        gd.flag_of({"Gaussian": 0.4 * nom, "t(4)": nom, "slow20": nom, "stale": nom})
        == "stress note"
    )
    assert gd.flag_of({"Gaussian": nom, "t(4)": nom, "slow20": 1.5 * nom, "stale": nom}) == "no"


def test_surrogates_keep_values_and_mask() -> None:
    rng = np.random.default_rng(3)
    x = np.cumsum(rng.standard_normal((60, 2)), axis=0)
    mask = np.ones_like(x, dtype=bool)
    mask[:10, 1] = False
    x[:10, 1] = np.nan
    for fam in ("iaaft", "shared"):
        s = gd.surrogate_grid(np.random.default_rng(1), x, mask, fam, 5, demeaned=False)
        assert s.shape == (60, 2, 5)
        assert np.isnan(s[:10, 1]).all()
        assert np.allclose(np.sort(s[10:, 1, 0]), np.sort(x[10:, 1]))
    s = gd.surrogate_grid(np.random.default_rng(1), x, mask, "phase", 5, demeaned=False)
    assert np.isfinite(s[:, 0]).all() and np.isnan(s[:10, 1]).all()
