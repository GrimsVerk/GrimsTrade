"""Offline tests of research/lib/tally9.py and tally9_report.py (horizon map, fail-curve carry,
generic Frechet tree against tally-8's combination, outcome-start aggregation, W125's family
entry)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t9: Any = importlib.import_module("tally9")
r9: Any = importlib.import_module("tally9_report")
r8: Any = importlib.import_module("tally8_report")
t2: Any = importlib.import_module("tally2")


def test_identity_and_full_persistence() -> None:
    r = np.array([0.0, 0.001, 0.01, 0.04])
    np.testing.assert_allclose(t9.IDENTITY.r_a(r), r, rtol=1e-12)
    np.testing.assert_allclose(t9.hmap_from_acf([], [], 1).r_a(r), r, rtol=1e-12)
    for m in (2, 4, 12):
        hm = t9.hmap_from_acf([1.0] * (m - 1), [0.0] * (m - 1), m)
        s = r / (1 - r)
        np.testing.assert_allclose(hm.r_a(r), m * s / (m * s + 1), rtol=1e-12)
        sparse = t9.hmap_from_acf([0.0] * (m - 1), [0.0] * (m - 1), m)
        np.testing.assert_allclose(sparse.r_a(r), r / m, rtol=1e-12)


def test_map_matches_simulated_one_year_regression() -> None:
    """AR(1) dose, monthly plant y(t + 1) = beta w(t) + e: the one-year return's R^2 on w(t)
    equals the map with the dose's own acf (phi^b) within simulation error."""
    rng = np.random.default_rng(7)
    n, phi, beta = 400_000, 0.8, 0.12
    w = np.empty(n)
    w[0] = 0.0
    eps = rng.standard_normal(n) * np.sqrt(1 - phi**2)
    for i in range(1, n):
        w[i] = phi * w[i - 1] + eps[i]
    y = np.empty(n)
    y[1:] = beta * w[:-1] + rng.standard_normal(n - 1)
    y[0] = 0.0
    m = 12
    cs = np.concatenate([[0.0], np.cumsum(y)])
    t = np.arange(1000, n - m - 1)
    big_y = cs[t + m + 1] - cs[t + 1]
    r2_sim = np.corrcoef(big_y, w[t])[0, 1] ** 2
    r_m = beta**2 / (beta**2 + 1.0)
    hm = t9.hmap_from_acf([phi**b for b in range(1, m)], [0.0] * (m - 1), m)
    assert abs(float(hm.r_a(r_m)) / r2_sim - 1) < 0.05


def test_carry() -> None:
    g = np.asarray(t2.R_FINE)
    q = np.clip(1 - 30 * np.sqrt(g), 0, 1)
    np.testing.assert_allclose(t9.carry(q, t9.IDENTITY), q, atol=1e-12)
    wide = t9.HMap(12, 6.0, 80.0, 1.0)  # factor > 1: weaker on the yearly scale
    qa = t9.carry(q, wide)
    assert np.all(qa >= q - 1e-12) and np.all(np.diff(qa) <= 1e-12)
    narrow = t9.HMap(12, 1.0, 12.0, 1.0)  # factor ~ 1/12: held at the top beyond f(4%)
    qn = t9.carry(q, narrow)
    top = float(narrow.r_a(g[-1]))
    assert np.all(qn[g > top] == q[-1])


def _toy_q() -> dict[str, np.ndarray]:
    rng = np.random.default_rng(3)
    names = [
        "F5",
        "W115",
        "W38",
        "W39",
        "W57",
        "W41",
        "W41n",
        "W50",
        "R106b",
        "R106",
        "R111",
        "R117",
        "W121",
        "W64",
        "CAL",
        "J3",
    ]
    return {n: np.sort(rng.uniform(0.2, 1.0, 6))[::-1].copy() for n in names}


def test_tree_reproduces_tally8() -> None:
    q = _toy_q()
    new = ["R106", "R111", "R117", "W121"]
    bound = [("R106", "W39"), ("R106", "W64"), ("R106", "R106b"), ("R111", "R117")]
    old = (np.minimum(q["F5"], q["W115"]) * q["W38"] * q["W39"] * q["W57"] * q["W41n"]
           * q["W50"] * q["R106b"])  # fmt: skip
    want = old * r8.new_factor(q, ["W39", "R106b"], new)
    got = r9.curves({"x": r9.common_bases(new)["without W41"]}, q, new, bound)["x"]
    np.testing.assert_allclose(got, want, rtol=1e-12)
    # J3: whole bound for R106 (W39 inside the joint cluster)
    one = ["R106", "R117", "W121"]
    want_j = r8.whole_bound(q["J3"] * q["R106b"], q, one, ["R106"])
    got_j = r9.curves({"x": r9.j3_bases()["J3 main"]}, q, one, bound)["x"]
    np.testing.assert_allclose(got_j, want_j, rtol=1e-12)


def test_tree_cross_bound_merges() -> None:
    q = _toy_q()
    groups = {"F5": ("W53", "W56")}
    base = [("min", [t9.leaf("F5"), t9.leaf("W115")]), t9.leaf("W38")]
    node = t9.build(base, ["R111", "W121"], [("R111", "W115"), ("W121", "W56")], groups)
    f = np.minimum(np.minimum(np.minimum(q["F5"], q["W115"]), q["R111"]), q["W121"]) * q["W38"]
    np.testing.assert_allclose(t9.evaluate(node, q), f, rtol=1e-12)
    # unbound: independent factors
    node2 = t9.build(base, ["R111"], [], groups)
    np.testing.assert_allclose(
        t9.evaluate(node2, q), np.minimum(q["F5"], q["W115"]) * q["W38"] * q["R111"]
    )


def test_to_period_outcome_start() -> None:
    # month 12y + mo - 1; December of year 2000 -> annual cell 2000 (outcome starts in 2001)
    dec = 12 * 2000 + 11
    d = {"AAA": {m: float(m) for m in range(dec - 11, dec + 1)}}
    y = t9.to_period(d, 12, 9)
    # Jan-Nov 2000 start their outcome in 2000 -> cell 1999; December alone in 2000 (< 9)
    assert set(y["AAA"]) == {1999}
    assert y["AAA"][1999] == float(np.mean(range(dec - 11, dec)))
    q = t9.to_period(d, 3, 3)
    # quarter index 4y + q - 1; months Dec, Jan, Feb -> the cell whose next quarter is Q1
    assert all(len([m for m in d["AAA"] if (m + 1) // 3 - 1 == c]) >= 3 for c in q["AAA"])
    last = t9.to_period(d, 12, 9, last_only=True)
    assert last["AAA"] == {2000: float(dec)}
    moved = t9.to_period(d, 3, 3, move=1)
    assert {c - 1 for c in moved["AAA"]} == set(q["AAA"])


def test_w125_family() -> None:
    assert t9.FAMILY_W125[0] == "equity" and not t9.FAMILY_W125[2]
    assert "W125" in t9.ONE_YEAR and "R111" not in t9.ONE_YEAR
    assert t9.ORDER[-1] == "W125"
    assert set(t9.HORIZON) == {"R111", "W115", "W41"}
