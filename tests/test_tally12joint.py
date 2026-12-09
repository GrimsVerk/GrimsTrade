"""Offline tests of lane tally-12-joint's pure pieces: ISO3 keying, the constrained re-pairing,
per-draw curves, the joint / bounded component curve, and the audit rule."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t2: Any = importlib.import_module("tally2")
t9: Any = importlib.import_module("tally9")
tj: Any = importlib.import_module("tally12joint")
rep: Any = importlib.import_module("tally12joint_report")

PAIR_MARKETS = [
    "AU",
    "BE",
    "CA",
    "CH",
    "DE",
    "DK",
    "ES",
    "FI",
    "FR",
    "GB",
    "IE",
    "IT",
    "JP",
    "NL",
    "NO",
    "NZ",
    "SE",
    "US",
]


def test_every_pair_market_maps_to_iso3() -> None:
    got = [tj.iso3(c) for c in PAIR_MARKETS]
    assert all(len(c) == 3 and c.isupper() for c in got)
    assert len(set(got)) == len(got)
    assert tj.iso3("GB") == "GBR" and tj.iso3("UK") == "GBR" and tj.iso3("US") == "USA"
    assert tj.iso3("aus") == "AUS" and tj.iso3("JPN") == "JPN"
    with pytest.raises(KeyError):
        tj.iso3("XX")


def test_key_offsets_by_own_market_name_and_exact_offset() -> None:
    grid = np.array([[1.0, np.nan], [2.0, 5.0], [3.0, 6.0]])
    mask = np.isfinite(grid)
    real = {"AUS": {10: 1.0, 11: 2.0, 12: 3.0}, "BEL": {7: 5.0, 8: 6.0},
            "CAN": {10: 1.0, 11: 2.0, 12: 3.0}}  # fmt: skip
    isos, offs = tj.key_offsets(["AU", "BE"], mask, grid, real)
    assert isos == ["AUS", "BEL"] and offs == [10, 6]
    with pytest.raises(RuntimeError):
        tj.key_offsets(["AU"], mask[:, :1], grid[:, :1] + 1, real)


def test_to_cells_quarter_mean_needs_all_months() -> None:
    g = np.arange(6, dtype=float)[:, None]
    keys, v = tj.to_cells(g, np.ones((6, 1), bool), ["USA"], [3], 3, 3)
    # months 3..8 -> cell (m + 1) // 3 - 1: 3, 4 -> 0; 5, 6, 7 -> 1; 8 -> 2 (only 1 is full)
    assert keys == [("USA", 1)] and v[0, 0] == pytest.approx(3.0)


def test_assignment_reaches_target_and_keeps_marginals() -> None:
    rng = np.random.default_rng(0)
    n, cells = 60, 40
    a = rng.standard_normal((cells, n))
    b = rng.standard_normal((cells, n))
    gid = np.zeros(cells, int)
    c = tj.corr_matrix(a, b, gid)
    target = 0.15
    col = tj.place({"a": np.arange(n)}, [("a", c, target)], n)
    assert sorted(col.tolist()) == list(range(n))
    got = c[np.arange(n), col]
    rnd = c[np.arange(n), rng.permutation(n)]
    assert abs(got.mean() - target) < abs(rnd.mean() - target)
    assert np.mean(np.abs(got - target)) < np.mean(np.abs(rnd - target))


def test_fine_curves_average_to_the_gate_curve() -> None:
    rng = np.random.default_rng(1)
    p = rng.random((len(t2.R2), 50)) < np.linspace(0.05, 0.9, len(t2.R2))[:, None]
    per = tj.fine_curves(p, t2.R2)
    want = 1 - t2.on_fine(p.mean(axis=1), t2.R2)
    assert np.max(np.abs(per.mean(axis=1) - want)) < 1e-12


def test_random_pairing_matches_product_in_expectation() -> None:
    rng = np.random.default_rng(2)
    n = 4000
    per = {"x": (rng.random((5, n)) < 0.3).astype(float),
           "y": (rng.random((5, n)) < 0.6).astype(float)}  # fmt: skip
    tup = {"x": np.arange(n), "y": rng.permutation(n)}
    j = tj.joint_curve(["x", "y"], per, tup)
    prod = per["x"].mean(axis=1) * per["y"].mean(axis=1)
    assert np.max(np.abs(j - prod)) < 0.03


def test_bounded_variant_joint_without_failures_frechet_with_all() -> None:
    rng = np.random.default_rng(3)
    n = 200
    per = {k: rng.random((7, n)) for k in ("a", "b", "c")}
    tup = {k: rng.permutation(n) for k in per}
    mem = ["a", "b", "c"]
    edges = [("a", "b"), ("b", "c")]
    j = tj.component_curve(mem, per, tup)
    assert np.allclose(j, tj.joint_curve(mem, per, tup))
    m = {k: per[k][:, tup[k]].mean(axis=1) for k in mem}
    allf = tj.component_curve(mem, per, tup, failed=edges, passed=[])
    chain = np.minimum(np.minimum(m["a"], m["b"]), m["c"])
    assert np.allclose(allf, chain)
    part = tj.component_curve(mem, per, tup, failed=[("b", "c")], passed=[("a", "b")])
    ab = tj.joint_curve(["a", "b"], per, tup)
    assert np.allclose(part, np.minimum(ab, m["c"]))


def test_bounded_variant_bounds_a_failed_edge_inside_a_passed_part() -> None:
    # review: a failed a-c with a-b and b-c passed would stay inside the joint part {a, b, c}
    rng = np.random.default_rng(4)
    n = 200
    per = {k: rng.random((7, n)) for k in ("a", "b", "c", "d")}
    tup = {k: rng.permutation(n) for k in per}
    mem = ["a", "b", "c", "d"]
    fl, ps = tj.bound_inner(mem, [("a", "c")], [("a", "b"), ("b", "c"), ("c", "d")])
    assert ps == [] and set(fl) == {("a", "c"), ("a", "b"), ("b", "c"), ("c", "d")}
    assert tj.bound_inner(mem, [("c", "d")], [("a", "b")]) == ([("c", "d")], [("a", "b")])
    got = tj.component_curve(mem, per, tup, failed=[("a", "c")],
                             passed=[("a", "b"), ("b", "c")])  # fmt: skip
    m = {k: per[k][:, tup[k]].mean(axis=1) for k in mem}
    assert np.allclose(got, np.minimum(np.minimum(m["a"], m["b"]), m["c"]) * m["d"])
    assert not np.allclose(got, tj.joint_curve(["a", "b", "c"], per, tup) * m["d"])


def test_subcomponents() -> None:
    assert tj.subcomponents(["a", "b", "c", "d"], [("a", "c")]) == [["a", "c"], ["b"], ["d"]]


def test_reading_product_and_s1() -> None:
    q = {k: np.full(3, v) for k, v in (("Q3", 0.5), ("W121", 0.8), ("W57", 0.4), ("X", 0.9))}
    out = rep.reading(["Q3", "W121", "W57", "X"], q, None, [], None)
    assert np.allclose(out, 0.5 * 0.8 * 0.4 * 0.9)
    s1 = rep.reading(["Q3", "W121", "W57", "X"], q, None, [], None, s1=True)
    assert np.allclose(s1, min(0.5 * 0.8, 0.4 * 0.8) * 0.9)


def test_audit_rule_refuses_withdrawn_cache_and_p8_names() -> None:
    root, res, p8 = "/cache", "/repo/research/results", ["<P8>", "<P8V>"]
    assert tj.denied("/cache/tally-10-joint/prep-F5.npz", root, res, p8) is not None
    assert tj.denied("/cache/tally-2/x.npz", root, res, p8) is not None
    assert tj.denied("/cache/tally-5/A-W53.npz", root, res, p8) is not None
    assert tj.denied("/cache/hh/<P8>/x.csv", root, res, p8) is not None
    assert tj.denied("/cache/tally-11-open/q2-W56-J-000.npz", root, res, p8) is None
    assert tj.denied("/cache/tally-8/dose-R111.json", root, res, p8) is None
