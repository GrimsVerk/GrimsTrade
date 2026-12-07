"""Offline tests for lane shift-wave-3 (research/cards/shift-wave-3.md): the acf, the planted
slope, the draw loop's nested-rank coverage and the reading rules. Synthetic rows only."""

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


def _design(n: int = 120, seed: int = 3) -> Any:
    s1 = _mod("shiftwave1")
    rng = np.random.default_rng(seed)
    c = np.column_stack([np.ones(n), rng.standard_normal((n, 3))])
    y = np.convolve(rng.standard_normal(n + 11), np.ones(12), mode="valid")
    return s1.Design("T", y, c, 12)


def test_acf1_cols_matches_the_gates_acf() -> None:
    s3, w27 = _mod("shiftwave3"), _mod("wide27")
    rng = np.random.default_rng(1)
    x = rng.standard_normal((300, 2)).cumsum(axis=0)
    got = s3.acf1_cols(x)
    for j in range(2):
        want = w27.acf1(dict(enumerate(x[:, j].tolist())), list(range(300)))
        assert abs(got[j] - want) < 1e-12


def test_planted_slope_hits_the_partial_r2() -> None:
    s3, s1 = _mod("shiftwave3"), _mod("shiftwave1")
    des = _design(400)
    x = np.random.default_rng(2).standard_normal(400)
    y2 = s3.planted(des, x, 0.04)
    yr, xr = s1.residualise(des.y, des.c), s1.residualise(x, des.c)
    beta = float(np.median((y2 - des.y) / x))  # the planted slope (y2 - y = beta x)
    assert beta > 0 and np.allclose(y2 - des.y, beta * x)
    expl = beta**2 * xr.var()
    assert abs(expl / (expl + yr.var()) - 0.04) < 1e-9


def test_simulate_nests_every_ts_draw_and_the_first_block() -> None:
    s3 = _mod("shiftwave3")
    des = _design()
    res = s3.simulate(des, 0.5, (1, 2, 3), draws=30, batch=10, n_uncond=12)
    assert set(res) == {"N", "L"}
    for cell in res.values():
        assert cell["ts"].shape == (30, 40)
        ts = s3.needs_nest(cell["t0"], cell["top"], cell["bot"])
        assert np.all(cell["itop"][:12] >= 1)
        assert np.all(cell["itop"][ts] >= 1)
        assert np.all(cell["itop"][12:][~ts[12:]] == -1)
        s = s3.summarise(cell)
        assert s["draws"] == 30 and 0 <= s["TSB"][0] <= s["TS"][0] <= s["T"][0]
    again = s3.simulate(des, 0.5, (1, 2, 3), draws=30, batch=10, n_uncond=12)
    assert np.array_equal(again["N"]["t0"], res["N"]["t0"])


def test_status_and_rules() -> None:
    s3 = _mod("shiftwave3")
    assert s3.status([6.0, 0.4]) == "over"
    assert s3.status([5.2, 0.4]) == "at"
    assert s3.status([4.0, 0.4]) == "under"

    def cell(ts: float, acf: float, tsb: float = 2.0) -> dict[str, Any]:
        return {"TS": [ts, 0.35], "TS_bot": [ts, 0.35], "TSB": [tsb, 0.3], "acf_mean": acf}

    acfs = {"WN": 0.0, "AR50": 0.5, "AR70": 0.7, "AR80": 0.78}
    base = {f"{d}/{g}/{a}": cell(4.0, acfs[g]) for d in s3.DESIGNS for g in s3.BELOW for a in "NL"}
    assert s3.rule1(base)["verdict"] == "holds"
    wn = dict(base)
    for d in ("D300", "D200"):
        for a in "NL":
            wn[f"{d}/WN/{a}"] = cell(7.0, 0.0)
    r = s3.rule1(wn)
    assert r["verdict"] == "move it to every persistence"
    assert s3.rule2(wn, r["over"]) == "fixes it"
    ar = dict(base)
    for d in ("D300", "D200"):
        for a in "NL":
            ar[f"{d}/AR70/{a}"] = cell(7.0, 0.7)
    assert s3.rule1(ar)["verdict"] == "move it down to acf 0.7"
    hi = dict(base)
    hi["D51/AR80/L"] = cell(9.0, 0.81)  # above the line: reference group, not read
    assert s3.rule1(hi)["verdict"] == "holds" and s3.rule1(hi)["n_below"] == 31
    assert s3.rule3({"a": {"cost": [2.0, 0.5]}}) == "cheap"
    assert s3.rule3({"a": {"cost": [6.0, 0.5]}}) == "costly"
