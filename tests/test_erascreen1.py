"""Offline tests for research/lib/erascreen1.py (lane era-screen-1)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import erabreak1 as eb  # type: ignore[import-not-found]  # noqa: E402
import erascreen1 as es  # type: ignore[import-not-found]  # noqa: E402
import sizepost1950 as sp  # type: ignore[import-not-found]  # noqa: E402
import wide41 as w41  # type: ignore[import-not-found]  # noqa: E402


def _design(seed: int = 0) -> sp.Design:
    rng = np.random.default_rng(seed)
    world = {y: float(rng.normal(0, 0.15)) for y in range(1940, 2022)}
    gbar = {y: float(rng.normal(0.02, 0.03)) for y in range(1900, 2022)}
    return sp.build_design("O71", 71, (1951, 2016), 0.03, 3, (1951, 2016),
                           ((1951, 1983), (1984, 2016)), w41.window_mean(world),
                           w41.controls(world, gbar))  # fmt: skip


def test_none_only_run_reproduces_erabreak1_none_on_a_step_cell() -> None:
    d = _design()
    old = eb.run_cell(d, eb.Cell("O71", 0.7, 1980, 0.0, 60), batch=30)
    new = es.run_cell(d, eb.Cell("O71", 0.7, 1980, 0.0, 60), batch=30)
    for rule in es.RULES:
        for sg in ("-1", "+1"):
            assert old[f"none:{rule}_{sg}"] == new[f"{rule}_{sg}"]
    assert old["none:T2"] == new["T2"]


def test_auc_and_thresholds() -> None:
    assert es.auc([3, 2, 1, 0], [True, True, False, False]) == 1.0
    assert es.auc([0, 1, 2, 3], [True, True, False, False]) == 0.0
    assert es.auc([1, 1], [True, False]) == 0.5
    rows = es.threshold_rows([0.6, 1.6, 2.6], [False, True, True])
    assert es.t_star(rows) == 1.5
    r15 = next(r for r in rows if r["th"] == 1.5)
    assert (r15["caught"], r15["missed"], r15["false"]) == (2, 0, 0)


def test_calendar_margin_mimics_the_earlier_dose_rank() -> None:
    # rank <= 2 of 41 iff t0 beats all but one calendar on its own sign
    assert es.calendar_margin(2.0, np.array([1.0, 2.5, 0.0])) > 0
    assert es.calendar_margin(2.0, np.array([2.1, 2.5, 0.0])) < 0
    assert es.calendar_margin(-2.0, np.array([-1.0, -2.5, 3.0])) > 0
    d = _design()
    p = es.predictors(d, 1980)
    assert p["P1"] == abs(p["era_t"]) and p["P3"] > 0
    assert len(es.calendar_t(d, 1980)) == len(d.cal)


def test_cluster_boot_is_deterministic() -> None:
    groups = [g for g in "abcde" for _ in range(4)]
    lab = [i % 3 == 0 for i in range(20)]
    sc = {"P1": [float(i % 5) for i in range(20)], "P2": [float(i) for i in range(20)]}
    a = es.cluster_boot(groups, sc, lab, n_boot=50)
    b = es.cluster_boot(groups, sc, lab, n_boot=50)
    assert a == b and a[1]["P1"] == 0.0
