"""Offline tests for research/lib/panelcycle1.py (lane panel-cycle-1)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
sys.path.insert(0, str(LIB))
pc: Any = importlib.import_module("panelcycle1")
hc: Any = importlib.import_module("hhcredit1")
gp: Any = importlib.import_module("gatepower")


def test_dk_cov_matches_gatepower_dk_fit() -> None:
    rng = np.random.default_rng(3)
    n = 400
    x = np.column_stack([rng.normal(size=n), rng.normal(size=n), np.ones(n)])
    y = 0.3 * x[:, 0] + rng.normal(size=n)
    per = np.repeat(np.arange(100), 4)
    b, v = pc.dk_cov(x, y, per, 6)
    for j in range(2):
        bj, tj = gp.dk_fit(x, y, per, 6, j)
        assert abs(b[j] - bj) < 1e-10
        assert abs(b[j] / math.sqrt(v[j, j]) - tj) < 1e-8


def test_wald_two_df_closed_form() -> None:
    b = np.array([1.0, 2.0])
    v = np.eye(2)
    chi, p = pc.wald(b, v, [0, 1])
    assert abs(chi - 5.0) < 1e-12
    assert abs(p - math.exp(-2.5)) < 1e-12
    chi1, p1 = pc.wald(b, v, [0])
    assert abs(chi1 - 1.0) < 1e-12
    assert abs(p1 - 0.3173105) < 1e-6


def test_blocks_cover_the_card_months() -> None:
    e = {m: float(m) for m in range(0, 400)}
    m = 300
    assert pc.block(e, m, pc.BLOCKS["L6"]) == sum(range(m - 83, m - 59))
    assert pc.block(e, m, pc.BLOCKS["L9"]) == sum(range(m - 119, m - 83))
    assert pc.year_lag(e, m, 13) == sum(range(m - 39 - 11, m - 39 + 1))
    assert math.isnan(pc.block(e, 100, pc.BLOCKS["L9"]))


def test_fit_blocks_finds_a_planted_reversal() -> None:
    # Monthly relative returns with a planted dependence of the next year on L6.
    rng = np.random.default_rng(5)
    e: dict[str, dict[int, float]] = {}
    for c in ("A", "B", "C", "D"):
        s = {m: float(rng.normal(0, 0.05)) for m in range(1975 * 12, 2025 * 12)}
        e[c] = s
    rows = pc.cycle_rows(e)
    assert rows and all(not math.isnan(r.lag["L9"]) for r in rows)
    ft = pc.fit_blocks(rows, ["L6", "L9"], ["L6", "L9"])
    assert ft.n == len(rows)
    assert ft.p > 0.001  # no planted effect: no strong rejection
    planted = [
        pc.CRow(r.i, r.d, -0.5 * r.lag["L6"] + 0.01 * r.y, r.c12, r.c36, r.lag) for r in rows
    ]
    fp = pc.fit_blocks(planted, ["L6", "L9"], ["L6", "L9"])
    assert fp.b[0] < -0.4 and fp.t[0] < -5 and fp.p < 1e-6


def test_variance_ratio_iid_near_one_and_reverting_below() -> None:
    rng = np.random.default_rng(7)
    x = rng.normal(size=20000)
    assert abs(pc.variance_ratio(x, 12) - 1) < 0.1
    # x_t = u_t - u_{t-1}: sums telescope, so long-horizon variance collapses
    u = rng.normal(size=20001)
    assert pc.variance_ratio(u[1:] - u[:-1], 24) < 0.2


def test_band_share_finds_a_seven_year_cycle() -> None:
    n = 49
    t = np.arange(n)
    a = np.sin(2 * math.pi * t / 7)
    assert pc.band_share(a) > 0.9
    assert pc.band_share(np.sin(2 * math.pi * t / 2.5)) < 0.05


def test_bootstrap_identity_order_reproduces_real() -> None:
    yrs = {"A": {2000: [0.1] * 12, 2001: [0.2] * 12, 2002: [-0.1] * 12}}
    mon, ann = pc.resample(yrs, [2000, 2001, 2002])
    assert len(mon["A"]) == 36
    assert np.allclose(ann["A"], [1.2, 2.4, -1.2])


def test_gate_fits_equals_hhcredit1_fit() -> None:
    rng = np.random.default_rng(11)
    markets = [f"M{j}" for j in range(6)]
    dose = {c: {d: float(rng.normal()) for d in range(7900, 8100)} for c in markets}
    rows = [
        (c, d, float(rng.normal(0, 0.1)), float(rng.normal(0, 0.1)), float(rng.normal(0, 0.2)))
        for c in markets
        for d in range(7960, 8090)
    ]
    t0, ts = pc.gate_fits(rows, dose, None, shifts=(13, 20))
    assert abs(t0 - hc.fit(rows, dose, hc.Spec())[1]) < 1e-8
    assert abs(ts[1] - hc.fit(rows, dose, hc.Spec(), 20)[1]) < 1e-8
    # extra controls equal to zero-information noise change t but keep rows
    extra = {(r[0], r[1]): (float(rng.normal()), float(rng.normal())) for r in rows}
    t1, _ = pc.gate_fits(rows, dose, extra, shifts=(13,))
    assert not math.isnan(t1)


def test_explained_share() -> None:
    assert pc.explained(-1.0, -0.4) == 0.6
    assert pc.explained(-1.0, 0.5) == 0.5
    assert pc.explained(-1.0, -1.5) == -0.5


def test_derangement_partner_never_self() -> None:
    e = {c: {m: 0.0 for m in range(1975 * 12, 2025 * 12)} for c in ("A", "B", "C")}
    rng = np.random.default_rng(1)
    part = pc.derangement_partner(rng, ["A", "B", "C"], e)
    for c in ("A", "B", "C"):
        assert part(c, hc.qi(2010, 1)) not in (c, None)


def test_year_permutation_keeps_each_year_cross_section() -> None:
    e = {
        "A": {m: float(m) for m in range(2000 * 12, 2005 * 12)},
        "B": {m: -float(m) for m in range(2002 * 12, 2005 * 12)},
    }
    out = pc.year_permutation(e, np.random.default_rng(3))
    assert sorted(out["A"].values()) == sorted(e["A"].values())
    assert len(out["B"]) == len(e["B"])
    # every new year holds one old year's months for both markets together
    for y in range(2000, 2005):
        a = out["A"][y * 12]
        src = int(a) // 12
        if y * 12 in out["B"]:
            assert out["B"][y * 12] == -a
        assert all(out["A"][y * 12 + mo] == src * 12 + mo for mo in range(12))
