"""Offline tests for research/lib/tprealtime1.py: the fixed-basis estimator reproduces
affinetp1's ACM fit on its own factors, the Shapley split of the gap is exact, the comparison
statistics and the card's reading rules."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import affinetp1 as a  # type: ignore[import-not-found]  # noqa: E402
import tprealtime1 as t  # type: ignore[import-not-found]  # noqa: E402


def _data(n: int = 400, seed: int = 3) -> tuple[list[dict[int, float]], np.ndarray]:
    k = 3
    truth = a.Acm(
        mu=np.zeros(k),
        phi=np.diag([0.99, 0.95, 0.85]),
        sigma=np.diag([0.04, 0.03, 0.02]) ** 2,
        s2=0.0,
        lam0=np.array([-0.05, 0.0, 0.0]),
        lam1=np.array([[-0.005, 0.0, 0.0], [0.0, -0.03, 0.0], [0.0, 0.0, -0.05]]),
        d0=0.003,
        d1=np.array([0.001, 0.0008, 0.0005]),
        mean=np.zeros(k),
        w=np.eye(k),
        r2_short=1.0,
    )
    rng = np.random.default_rng(seed)
    f = np.zeros((n, k))
    ch = np.linalg.cholesky(truth.sigma)
    for i in range(1, n):
        f[i] = truth.phi @ f[i - 1] + ch @ rng.standard_normal(k)
    ya, yb = a.loadings(truth, 120)
    ns = np.arange(1, 121)
    ys = -1200.0 * (ya[1:][None, :] + f @ yb[1:].T) / ns[None, :]
    ys = ys + 0.01 * rng.standard_normal(ys.shape)  # measurement noise
    yd = [{int(m): float(ys[i, m - 1]) for m in ns} for i in range(n)]
    return yd, np.array([d[1] / 1200.0 for d in yd])


def test_fit_on_x_reproduces_fit_acm_on_its_own_factors() -> None:
    yd, r = _data()
    ypc = np.array([[d[n] for n in a.PC_MATS] for d in yd])
    rx = a.excess_returns(yd, r)
    m, x = a.fit_acm(ypc, rx, r, k=3)
    m2 = t.fit_on_x(x, rx, r, m.mean, m.w)
    for f in ("mu", "phi", "sigma", "lam0", "lam1", "d1"):
        assert np.allclose(getattr(m, f), getattr(m2, f), atol=1e-12)
    assert abs(m.s2 - m2.s2) < 1e-15 and abs(m.d0 - m2.d0) < 1e-15
    assert np.allclose(a.term_premium(m, x, 120), a.term_premium(m2, x, 120), atol=1e-10)


def test_gap_split_is_exact_and_hybrids_take_the_right_groups() -> None:
    yd, r = _data()
    ypc = np.array([[d[n] for n in a.PC_MATS] for d in yd])
    rx = a.excess_returns(yd, r)
    fs, x = a.fit_acm(ypc, rx, r, k=3)
    sub = t.fit_on_x(x[:150], rx[:149], r[:150], fs.mean, fs.w)
    h = t.hybrid(fs, sub, ["Q"])  # risk-neutral dynamics from sub, P dynamics from fs
    assert np.allclose(h.phi - h.lam1, sub.phi - sub.lam1, atol=1e-15)
    assert np.allclose(h.mu - h.lam0, sub.mu - sub.lam0, atol=1e-15)
    assert np.array_equal(h.phi, fs.phi) and h.d0 == fs.d0
    # every group from sub reproduces sub's term premium; none reproduces fs's
    x0 = x[300]
    assert abs(t.tp10_one(t.hybrid(fs, sub, ["VL", "S"]), x0) - t.tp10_one(sub, x0)) < 1e-10
    assert abs(t.tp10_one(t.hybrid(fs, sub, ["P", "Q", "S"]), x0) - t.tp10_one(sub, x0)) < 1e-10
    assert abs(t.tp10_one(t.hybrid(fs, sub, []), x0) - t.tp10_one(fs, x0)) < 1e-12
    for i in (149, 300):
        gap = t.tp10_one(sub, x[i]) - t.tp10_one(fs, x[i])
        for gs in (t.GROUPS, t.GROUPS2):
            sp = t.split_gap(fs, sub, x[i], gs)
            assert abs(sum(sp.values()) - gap) < 1e-10
    # only the short-rate loadings differ: the whole gap is S's
    only_s = t.hybrid(fs, sub, ["S"])
    sp = t.split_gap(fs, only_s, x[300])
    assert abs(sp["P"]) < 1e-12 and abs(sp["Q"]) < 1e-12
    assert abs(t.split_gap(fs, only_s, x[300], t.GROUPS2)["VL"]) < 1e-12


def test_shapley_on_an_additive_and_an_interaction_game() -> None:
    w = {"V": 1.0, "L": 2.0, "S": -0.5}
    sp = t.shapley(lambda s: sum(w[g] for g in s), ("V", "L", "S"))
    assert all(abs(sp[g] - w[g]) < 1e-12 for g in w)
    sp2 = t.shapley(lambda s: 3.0 if {"V", "L"} <= s else 0.0, ("V", "L", "S"))
    assert abs(sp2["V"] - 1.5) < 1e-12 and abs(sp2["L"] - 1.5) < 1e-12 and sp2["S"] == 0.0


def test_compare_and_shares() -> None:
    b = {m: float(np.sin(m / 7.0)) for m in range(100)}
    a2 = {m: v + 0.3 for m, v in b.items()}
    s = t.compare(a2, b, 10, 89)
    assert s["n"] == 80 and abs(s["mean"] - 0.3) < 1e-12 and abs(s["corr"] - 1.0) < 1e-12
    assert s["n12"] == 78  # changes need t - 12 >= 0 and abs(s["corr12"] - 1.0) < 1e-12
    g = np.array([1.0, 2.0, -1.0])
    sh = t.shares(g, {"x": 0.25 * g, "y": 0.75 * g})
    assert abs(sh["x"] - 0.25) < 1e-12 and abs(sum(sh.values()) - 1.0) < 1e-12


def test_reading_rules() -> None:
    def cell(n: float, mean: float, corr: float) -> dict[str, float]:
        return {"n": n, "mean": mean, "corr": corr}

    close = [cell(60, 0.1, 0.95), cell(120, -0.2, 0.93)]
    assert t.r1_label(close, 0.95) == "close"
    assert t.r1_label(close, 0.85) == "similar, with drift"
    assert t.r1_label([*close, cell(30, 0.6, 0.95)], 0.95) == "different series"
    assert t.r1_label([*close, cell(30, 0.1, 0.7)], 0.95) == "different series"
    assert t.r1_label([*close, cell(10, 2.0, 0.1)], 0.95) == "close"  # short cell not read
    assert t.r2_label({"B": 0.1, "VL": 0.7, "S": 0.2}) == "VAR / price-of-risk drift"
    assert t.r2_label({"B": 0.1, "VL": 0.2, "S": 0.7}) == "short-rate fit"
    assert t.r2_label({"B": 0.7, "VL": 0.2, "S": 0.1}) == "PC basis"
    assert t.r2_label({"B": 0.4, "VL": 0.2, "S": 0.4}).startswith("mixed")
    main = {"mean": 0.3, "corr": 0.9}
    assert t.r3_label(main, [{"mean": 0.5, "corr": 0.85}]) == "start-robust"
    assert t.r3_label(main, [{"mean": 0.6, "corr": 0.9}]) == "start-sensitive"
