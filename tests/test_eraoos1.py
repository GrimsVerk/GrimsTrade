"""Offline tests for research/lib/eraoos1.py (lane era-oos-1)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import annualsize1 as a  # type: ignore[import-not-found]  # noqa: E402
import erabreak1 as eb  # type: ignore[import-not-found]  # noqa: E402
import eraoos1 as eo  # type: ignore[import-not-found]  # noqa: E402
import erascreen1 as es  # type: ignore[import-not-found]  # noqa: E402
import sizepost1950 as sp  # type: ignore[import-not-found]  # noqa: E402
import wide41 as w41  # type: ignore[import-not-found]  # noqa: E402


def _post(seed: int = 0) -> sp.Design:
    rng = np.random.default_rng(seed)
    world = {y: float(rng.normal(0, 0.15)) for y in range(1940, 2022)}
    gbar = {y: float(rng.normal(0.02, 0.03)) for y in range(1900, 2022)}
    return sp.build_design("O71", 71, (1951, 2016), 0.03, 3, (1951, 2016),
                           ((1951, 1983), (1984, 2016)), w41.window_mean(world),
                           w41.controls(world, gbar))  # fmt: skip


def _pre(seed: int = 0) -> a.Design:
    rng = np.random.default_rng(seed)
    years = [y for y in range(1878, 1985) if not (1914 <= y <= 1918 or 1940 <= y <= 1946)]
    world = {y: float(rng.normal(0, 0.1) + 0.1 * (y >= 1914)) for y in years}
    gbar = {y: float(rng.normal(0.02, 0.03)) for y in range(1870, 1990)}
    return a.build_design("O69", 1, (1880, 1934), 0.02, w41.window_mean(world),
                          w41.controls(world, gbar))  # fmt: skip


def test_step_15_reproduces_erascreen1_cell() -> None:
    d = _post()
    old = es.run_cell(d, eb.Cell("O71", 0.7, 1980, 0.0, 60), batch=30)
    new = eo.run_cell_a(d, eo.Cell("A", "O71", 0.7, 1980, 1.5, 60), batch=30)
    for rule in es.RULES:
        for sg in ("-1", "+1"):
            assert old[f"{rule}_{sg}"] == new[f"{rule}_{sg}"]


def test_pre1939_cell_and_predictors_run() -> None:
    d = _pre()
    o = eo.run_cell_b(d, eo.Cell("B", "O69", 0.9, 1905, 1.5, 40), batch=20)
    assert 0 <= o["B_+1"] <= o["T_+1"] <= 100
    p = eo.predictors_b(d, 1905)
    assert p["P1"] == abs(p["era_t"]) and 1 <= p["rank_cal"] <= 41
    assert p["rows_before"] + p["rows_after"] == len(d.true.t)


def _dy(
    p1: float, rank: float, dang: bool, sev: float = 9.0, bl: bool = False
) -> dict[str, object]:
    return {"design": "X", "year": 0, "P1": p1, "rank_cal": rank, "dangerous": dang,
            "borderline": bl, "severity": sev}  # fmt: skip


def test_frozen_rules_and_reading_rule() -> None:
    dy = [_dy(1.2, 3, True), _dy(1.1, 20, True), _dy(0.9, 1, True, bl=True), _dy(2.0, 30, False)]
    f = eo.flags(dy)
    assert f["R1"] == [True, True, False, True]
    assert f["R2"] == [True, False, False, False]
    s1 = eo.score_rule(f["R1"], dy)
    assert (s1["caught"], s1["missed"], s1["counted"], s1["false"]) == (2, 1, 0.5, 1)
    s2 = eo.score_rule(f["R2"], dy)
    assert s2["counted"] == 1.5
    assert eo.read_rule({"A": s1}) == "holds"
    assert eo.read_rule({"A": s2}) == "unclear"
    assert eo.read_rule({"A": s1, "B": s2}) == "unclear"
    assert eo.read_rule({"A": eo.score_rule([False] * 4, dy)}) == "fails"
