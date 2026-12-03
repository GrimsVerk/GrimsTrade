"""Offline tests for research/lib/affinetp1.py: the ACM estimator on a synthetic affine model,
the Nelson-Siegel short-rate rule, the clean-offset rule of the shifted placebos, the outcome
rows and the ACM file parser."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))

import affinetp1 as a  # type: ignore[import-not-found]  # noqa: E402


def _truth() -> a.Acm:
    k = 3
    return a.Acm(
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


def _simulate(m: a.Acm, t: int, seed: int) -> tuple[np.ndarray, list[dict[int, float]], np.ndarray]:
    rng = np.random.default_rng(seed)
    k = len(m.mu)
    f = np.zeros((t, k))
    ch = np.linalg.cholesky(m.sigma)
    for i in range(1, t):
        f[i] = m.mu + m.phi @ f[i - 1] + ch @ rng.standard_normal(k)
    ya, yb = a.loadings(m, 120)
    ns = np.arange(1, 121)
    ys = -1200.0 * (ya[1:][None, :] + f @ yb[1:].T) / ns[None, :]
    yd = [{int(n): float(ys[i, n - 1]) for n in ns} for i in range(t)]
    return f, yd, np.array([d[1] / 1200.0 for d in yd])


def test_acm_recovers_an_exact_affine_model() -> None:
    truth = _truth()
    f, yd, r = _simulate(truth, 1000, 1)
    ypc = np.array([[d[n] for n in a.PC_MATS] for d in yd])
    model, x = a.fit_acm(ypc, a.excess_returns(yd, r), r, k=3)
    # cross-section: model yields reproduce the data
    for n in (24, 60, 120):
        obs = np.array([d[n] for d in yd])
        assert np.sqrt(np.mean((a.model_yields(model, x, n) - obs) ** 2)) < 0.01
    # risk-neutral (Q) dynamics recovered: same eigenvalues as the truth's Phi - lambda_1
    eq = np.sort(np.abs(np.linalg.eigvals(model.phi - model.lam1)))
    et = np.sort(np.abs(np.linalg.eigvals(truth.phi - truth.lam1)))
    assert np.allclose(eq, et, atol=1e-3)
    # term premium close to the truth's (P dynamics estimated with sampling error)
    tp_true = a.term_premium(truth, f, 120)
    tp_hat = a.term_premium(model, x, 120)
    assert tp_true.mean() > 0.3
    assert np.corrcoef(tp_true, tp_hat)[0, 1] > 0.9
    assert abs(tp_hat.mean() - tp_true.mean()) < 0.35 * abs(tp_true.mean())


def test_no_risk_prices_no_term_premium_by_construction() -> None:
    m = _truth()
    rn = a.Acm(**{**m.__dict__, "lam0": np.zeros(3), "lam1": np.zeros((3, 3))})
    x = np.random.default_rng(2).standard_normal((5, 3))
    assert np.allclose(a.term_premium(rn, x, 120), 0.0)


def test_nelson_siegel_short_rate_recovers_an_ns_curve() -> None:
    b = np.array([4.0, -2.0, 1.0])
    pts = {n: float(a.ns_loadings(np.array([12.0 * n]))[0] @ b) for n in a.NS_POINTS}
    v = a.ns_short(pts, 1.0)
    assert v is not None
    assert abs(v - float(a.ns_loadings(np.array([1.0]))[0] @ b)) < 1e-9
    assert a.ns_short({1.0: 1.0, 2.0: 2.0}) is None


def test_ns_points_reads_exact_grid_points_only() -> None:
    c = {0.25: 1.0, 0.5: 2.0, 0.75: 9.0, 1.0: 3.0, 10.0: 4.0, 12.0: 5.0}
    assert a.ns_points(c) == {0.5: 2.0, 1.0: 3.0, 10.0: 4.0}


def test_gating_shifts_are_clean_and_w66_shifts_are_not() -> None:
    assert len(a.SHIFTS) == 40
    for k in a.SHIFTS:
        assert a.clean_shift(k)
        # explicit window check for one gate month
        m = 2000 * 12
        real = set(range(m - k + a.LEAD - a.BASE, m - k + a.LEAD + 1))
        gate = set(range(m + a.LEAD - a.BASE, m + a.LEAD + 1))
        assert not real & gate
    assert not a.clean_shift(25) and not a.clean_shift(60)


def test_outcome_rows_and_lead_change() -> None:
    y = {"A": {10: 1.0, 11: 2.0, 12: 3.0}}
    d = {"A": {8: 0.5, 9: 0.1, 10: 0.2}}
    assert a.outcome_rows(y, d, 0, 100) == [
        ("A", 8, 1.0, 0.0, 0.0),
        ("A", 9, 2.0, 0.0, 0.0),
        ("A", 10, 3.0, 0.0, 0.0),
    ]
    assert a.outcome_rows(y, d, 9, 9) == [("A", 9, 2.0, 0.0, 0.0)]
    s = {t: float(t) ** 2 for t in range(30)}
    ch = a.lead_change(s, 12)
    assert ch[5] == 17.0**2 - 5.0**2 and 20 not in ch


def test_parse_acm_rows() -> None:
    rows = [
        ["DATE", "ACMY10", "ACMTP10"],
        ["30-Jun-1961", "3.8", "0.5"],
        ["31-Jul-1961", "4.0", "-0.25"],
        ["", "", ""],
    ]
    out = a.parse_acm_rows(rows)
    assert out == {a.mi(1961, 6): 0.5, a.mi(1961, 7): -0.25}


def test_longest_run() -> None:
    assert a.longest_run([1, 2, 3, 7, 8, 9, 10, 20]) == [7, 8, 9, 10]
