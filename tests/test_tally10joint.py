"""Offline tests of lane tally-10-joint's pure pieces (constrained re-pairing, cells, curves)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
t2: Any = importlib.import_module("tally2")
t3: Any = importlib.import_module("tally3")
t9: Any = importlib.import_module("tally9")
tj: Any = importlib.import_module("tally10joint")
rj: Any = importlib.import_module("tally10joint_report")


def _ar1(rng: np.random.Generator, g: int, m: int, s: int, phi: float) -> np.ndarray:
    x = np.zeros((g, m, s))
    e = rng.standard_normal((g, m, s))
    x[0] = e[0]
    for i in range(1, g):
        x[i] = phi * x[i - 1] + e[i]
    return x


def test_corr_matrix_equals_dict_corr() -> None:
    rng = np.random.default_rng(1)
    a, b = rng.standard_normal((30, 3)), rng.standard_normal((30, 4))
    gid = np.repeat([0, 1, 2], 10)
    c = tj.corr_matrix(a, b, gid)
    for i in range(3):
        for j in range(4):
            da = {m: {k: float(a[10 * m + k, i]) for k in range(10)} for m in range(3)}
            db = {m: {k: float(b[10 * m + k, j]) for k in range(10)} for m in range(3)}
            assert abs(c[i, j] - t3.dict_corr(da, db)[0]) < 1e-12


def test_matching_hits_target_and_keeps_marginals() -> None:
    rng = np.random.default_rng(2)
    n, cells = 300, 40
    a = _ar1(rng, cells, 1, n, 0.8)[:, 0, :]
    b = _ar1(rng, cells, 1, n, 0.8)[:, 0, :]
    gid = np.zeros(cells, int)
    c = tj.corr_matrix(a, b, gid)
    rho = 0.3
    col = tj.place({"a": np.arange(n)}, "b", {"a": c}, {"a": np.full(n, rho)})
    assert sorted(col.tolist()) == list(range(n))  # every draw once: marginal unchanged
    got = c[np.arange(n), col]
    assert abs(got.mean() - rho) < 0.02
    assert abs(c[np.arange(n), np.arange(n)].mean()) < 0.1  # independent pairing near 0


def test_to_cells_matches_to_period() -> None:
    rng = np.random.default_rng(3)
    g, m0 = 40, 24000
    grid = rng.standard_normal((g, 2))
    mask = np.ones((g, 2), bool)
    mask[5, 0] = mask[6, 0] = mask[7, 0] = mask[30, 1] = False
    isos, offs = ["AAA", "BBB"], [m0, m0 + 2]
    for months, need in ((3, 3), (12, 9)):
        keys, v = tj.to_cells(grid, mask, isos, offs, months, need)
        dose = {c: {offs[j] + i: float(grid[i, j]) for i in np.flatnonzero(mask[:, j])}
                for j, c in enumerate(isos)}  # fmt: skip
        ref = t9.to_period(dose, months, need)
        got: dict[str, dict[int, float]] = {}
        for (c, p), x in zip(keys, v[:, 0], strict=True):
            got.setdefault(c, {})[p] = float(x)
        assert got.keys() == ref.keys()
        for c in ref:
            assert got[c].keys() == ref[c].keys()
            for p in ref[c]:
                assert abs(got[c][p] - ref[c][p]) < 1e-12


def test_common_groups_need_two_cells() -> None:
    ka = [("A", 1), ("A", 2), ("B", 1), ("C", 1), ("C", 2)]
    kb = [("C", 2), ("A", 1), ("B", 1), ("A", 2), ("C", 1)]
    ra, rb, gid = tj.common(ka, kb)
    assert [ka[i] for i in ra] == [kb[j] for j in rb]
    assert ("B", 1) not in [ka[i] for i in ra]  # one common cell: dropped
    assert len(set(gid.tolist())) == 2


def test_fine_curves_average_to_marginal() -> None:
    rng = np.random.default_rng(4)
    passes = rng.random((len(t2.R2), 200)) < np.linspace(0.05, 0.95, len(t2.R2))[:, None]
    per = tj.fine_curves(passes, t2.R2)
    ref = 1 - t2.on_fine(passes.mean(axis=1), t2.R2)
    assert np.max(np.abs(per.mean(axis=1) - ref)) < 1e-12
    p1 = rng.random((len(t2.R1), 50)) < 0.5
    assert np.max(np.abs(tj.fine_curves(p1, t2.R1).mean(axis=1) -
                         (1 - t2.on_fine(p1.mean(axis=1), t2.R1)))) < 1e-12  # fmt: skip


def test_joint_reading_identity_pairing_of_independent_draws() -> None:
    rng = np.random.default_rng(5)
    n, fine = 4000, 5
    per = {g: (rng.random((fine, n)) < 0.4).astype(float) for g in (*rj.COMP, *rj.PAIR)}
    marg = {g: v.mean(axis=1) for g, v in per.items()}
    marg["X"] = np.full(fine, 0.5)
    tup = {g: rng.permutation(n) for g in per}
    gates = ("F5", "W115", "R111", "X")
    joint = rj.reading(gates, marg, per, tup)
    prod = rj.reading(gates, marg, None, None)
    assert np.max(np.abs(joint - prod)) < 0.02  # independent draws: product within MC error
    same = {g: np.arange(n) for g in per}
    per2 = dict(per)
    per2["W115"] = per["F5"]  # identical fail draws paired: joint = the smaller marginal
    j2 = rj.reading(("F5", "W115"), {**marg, "W115": marg["F5"]}, per2, same)
    assert np.allclose(j2, marg["F5"])


def test_classes_and_months() -> None:
    assert tj.classes_needed("R111", tj.EDGES_CARD) == {"Q", "M"}
    assert tj.classes_needed("R106", tj.EDGES_CARD) == {"A"}
    assert tj.months_of("M", "Q") == (3, 3)
    assert tj.months_of("M", "A") == (12, 9)
    assert tj.edge_class("R117", "R106") == "A"


def test_bound_failed_variant_is_between_joint_and_frechet() -> None:
    rng = np.random.default_rng(6)
    n, fine = 2000, 4
    per = {g: (rng.random((fine, n)) < 0.5).astype(float) for g in (*rj.COMP, *rj.PAIR)}
    marg = {g: v.mean(axis=1) for g, v in per.items()}
    tup = {g: rng.permutation(n) for g in per}
    pair = rj.reading(("W125", "R53"), marg, per, tup, bound_failed=True)
    assert np.allclose(pair, np.minimum(marg["W125"], marg["R53"]))
    gates = ("F5", "R106", "W39", "R106b")
    b = rj.reading(gates, marg, per, tup, bound_failed=True)
    j = rj.reading(gates, marg, per, tup)
    assert np.all(b >= j - 0.03)  # the bound is never tighter than the (independent) joint
    core = rj.joint_curve(["F5", "R106"], per, tup)
    assert np.all(b <= core + 1e-12)
