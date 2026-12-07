"""Offline tests for lane shift-wave-4 (research/cards/shift-wave-4.md): the dose generators, the
favoured-sign summary, the draw loop and the reading rules. Synthetic rows only."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _mod(name: str) -> Any:
    sys.path.insert(0, str(LIB))
    try:
        return importlib.import_module(name)
    finally:
        sys.path.remove(str(LIB))


def _design(s1: Any, n: int = 120, lags: int = 3, seed: int = 3) -> Any:
    rng = np.random.default_rng(seed)
    c = np.column_stack([np.ones(n), rng.standard_normal((n, 3))])
    y = np.convolve(rng.standard_normal(n + 2), np.ones(3), mode="valid")  # 3-month overlap
    return s1.Design("T", y, c, lags)


def test_generators_have_the_carded_memory_and_shape() -> None:
    s = _mod("shiftwave4")
    rng = np.random.default_rng(0)
    for gen, lo, hi in (
        ("WN", -0.03, 0.03),
        ("AR70", 0.66, 0.73),
        ("LN0", -0.03, 0.03),
        ("LN80", 0.66, 0.76),
        ("J0", -0.03, 0.03),
        ("J70", 0.66, 0.73),
    ):
        x = s.raw_paths(rng, gen, 4000, 20)
        a = float(s.acf1_cols(x).mean())
        assert lo < a < hi, (gen, a)
    ln = s.raw_paths(rng, "LN0", 20000, 1)[:, 0]
    assert ln.min() > 0 and np.mean((ln - ln.mean()) ** 3) / ln.std() ** 3 > 3  # skewed
    j = s.raw_paths(rng, "J0", 20000, 1)[:, 0]
    assert np.mean((j - j.mean()) ** 4) / j.var() ** 2 > 20  # spiky


def test_ar_filter_matches_the_gaussian_recursion() -> None:
    s, s1 = _mod("shiftwave4"), _mod("shiftwave1")
    a = s.raw_paths(np.random.default_rng([1, 2]), "AR70", 50, 3)
    e = np.random.default_rng([1, 2]).standard_normal((50, 3))
    assert np.allclose(a, s.ar_filter(e, 0.7))
    assert np.allclose(a, s1.ar_paths(np.random.default_rng([1, 2]), 50, 0.7, 3))


def test_summary_reads_the_favoured_sign() -> None:
    s = _mod("shiftwave4")
    n = 100
    cell = {
        "t0": np.r_[np.full(10, 2.5), np.full(4, -2.5), np.zeros(86)],
        "top": np.r_[np.ones(10, dtype=int), np.full(4, 41), np.full(86, 20)],
        "bot": np.r_[np.full(10, 41), np.ones(4, dtype=int), np.full(86, 20)],
        "itop": np.r_[np.ones(5, dtype=int), np.full(5, 30), np.full(90, -1)],
        "ibot": np.r_[np.full(10, 30), np.ones(2, dtype=int), np.full(2, 9), np.full(86, -1)],
        "acf": np.zeros(n),
    }
    up = s.summarise(cell, 1)
    down = s.summarise(cell, -1)
    assert up["TS"][0] == 10 and up["TSB"][0] == 5 and up["TS_oth"][0] == 4
    assert down["TS"][0] == 4 and down["TSB"][0] == 2 and down["TS_oth"][0] == 10
    assert up["TS_status"] == "at" and down["TS_status"] == "under"
    assert s.status([5.75, 0.4]) == "at" and s.status([5.75, 0.4], 4.88) == "over"


def test_simulate_is_seeded_and_nests_every_ts_draw() -> None:
    s, s1 = _mod("shiftwave4"), _mod("shiftwave1")
    des = _design(s1)
    a = s.simulate(des, "AR50", (5, 0, 1), draws=30, batch=10, n_uncond=4)
    b = s.simulate(des, "AR50", (5, 0, 1), draws=30, batch=10, n_uncond=4)
    for arm in ("N", "L"):
        assert np.array_equal(a[arm]["t0"], b[arm]["t0"])  # seeded: the same draws again
        c = a[arm]
        need = s.needs_nest(c["t0"], c["top"], c["bot"])
        assert np.all(c["itop"][need] >= 1) and np.all(c["itop"][:4] >= 1)
        s.summarise(c, -1)


def test_planted_slope_sign_and_power_loop() -> None:
    s, s1 = _mod("shiftwave4"), _mod("shiftwave1")
    des = _design(s1, n=150)
    x = np.random.default_rng(4).standard_normal(150)
    up, down = s.planted(des, x, 0.2, 1), s.planted(des, x, 0.2, -1)
    assert np.allclose(up + down, 2 * des.y)
    p = s.simulate_power(des, 0.5, (6, 1, 0), -1, draws=12, n_uncond=2, r2=0.3)
    sm = s.summarise_power(p, -1)
    assert sm["T"][0] > 50  # a strong negative planted slope is seen on the favoured sign


def test_reading_rules() -> None:
    s = _mod("shiftwave4")

    def cell(ts: float, acf: float = 0.5, tsb: float = 2.0) -> dict[str, Any]:
        return {"TS": [ts, 0.3], "TSB": [tsb, 0.3], "acf_mean": acf}

    tab = {f"{d}/{g}/{a}": cell(3.0) for d in s.MAIN for g in s.BELOW for a in ("N", "L")}
    assert s.rule1(tab)["verdict"] == "holds"
    tab["W75/AR70/N"] = cell(6.0, 0.69)
    assert s.rule1(tab)["verdict"] == "holds"  # one over is chance
    tab["W75/AR70/L"] = cell(6.0, 0.71, tsb=6.5)
    r = s.rule1(tab)
    assert r["verdict"] == "mis-sized on W75 from acf 0.6"
    assert s.rule2(tab, r["over"]).startswith("does not fix it")
    assert s.w75_reading(tab).startswith("TS over")
    tab["W72/WN/N"] = cell(6.0, 0.0)
    tab["W72/WN/L"] = cell(6.0, 0.0)
    assert "W72 at every persistence" in s.rule1(tab)["verdict"]
    assert s.rule3({"a": {"cost": [2.0, 0.5]}, "b": {"cost": [3.5, 0.5]}}) == "in between"
