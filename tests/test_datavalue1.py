"""Offline tests of research/lib/datavalue1.py (power arithmetic per data class)."""

from __future__ import annotations

import importlib
import math
import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
dv: Any = importlib.import_module("datavalue1")


def test_n_eff_limits() -> None:
    assert dv.n_eff(50, 0.0) == pytest.approx(50.0)
    assert dv.n_eff(50, 1.0) == pytest.approx(1.0)
    assert dv.n_eff(1, 0.3) == 1.0
    # saturates at 1 / rho: thousands of instruments at rho 0.02 give fewer than 50
    assert dv.n_eff(4000, 0.02) < 50.0
    assert dv.n_eff(100_000, 0.02) == pytest.approx(1 / 0.02, rel=0.01)


def test_portfolio_ir_matches_equicorrelated_book() -> None:
    # Sharpe of the mean of n streams with Sharpe s and correlation rho
    s, n, rho = 0.3, 10, 0.2
    var = (1 + (n - 1) * rho) / n
    assert dv.portfolio_ir(s, n, rho) == pytest.approx(s / math.sqrt(var))


def test_mde_and_pass_chance_agree() -> None:
    for years in (8, 40, 99):
        m80 = dv.mde(years, dv.Z_PICK, 0.80)
        assert dv.pass_chance(dv.z_expected(m80, years), dv.Z_PICK) == pytest.approx(0.80)
        m50 = dv.mde(years, dv.Z_PICK, 0.50)
        assert m50 == pytest.approx(dv.Z_PICK * dv.K / math.sqrt(years))


def test_mechanism_bar_is_one_sided_p() -> None:
    assert 1 - dv.ND.cdf(dv.Z_MECH) == pytest.approx(0.10 / dv.MECHANISMS)
    assert 3.0 < dv.Z_MECH < 3.4


def test_pooling_adds_information() -> None:
    assert dv.pool_z(3.0, 4.0, 0.0) == pytest.approx(5.0)
    assert dv.pool_z(3.0, 4.0, 1.0) == pytest.approx(3.0)
    assert dv.pooled_years(99, 60, 0.0) == 159
    # a negative sample pulls the pooled z down
    assert dv.pool_z(3.0, -4.0, 0.0) < 0


def test_cost_drag_scales_with_bets_and_matches_bet_ir() -> None:
    d1 = dv.drag_consecutive(1.0, 1, 100.0)
    assert d1 == pytest.approx(math.sqrt(252) / 100)
    assert dv.drag_consecutive(1.0, 13, 100.0) == pytest.approx(13 * d1)
    # an edge per bet equal to the cost nets to zero
    assert dv.ir_from_bet_bps(8.0, 13, 180.0) == pytest.approx(dv.drag_consecutive(8.0, 13, 180.0))
    # one bet over the whole session equals the consecutive case with b = 1
    assert dv.drag_one_bet(1.0, 100.0, 1.0) == pytest.approx(d1)


def test_implied_rho_inverts_width_formula() -> None:
    s, n, rho = 0.3, 58, 0.045
    ir = dv.portfolio_ir(s, n, rho)
    assert dv.implied_rho(s, ir, n) == pytest.approx(rho)


def test_labels() -> None:
    assert dv.label(0.6, 0.1, 0.3, 0.6) == "DECIDES"
    assert dv.label(0.6, 0.4, 0.3, 0.6) == "COULD PASS"  # passes often but a null cannot refute
    assert dv.label(0.2, 0.1, 0.3, 0.6) == "COULD PASS"
    assert dv.label(0.01, 0.3, 0.2, 0.5) == "CLEANER NEGATIVES ONLY"
    assert dv.label(0.01, 0.6, 0.2, 0.5) == "NEITHER"
    assert dv.label(0.0, 0.6, float("nan"), None) == "NEITHER"


def test_table_rows_and_ranking() -> None:
    res = dv.build()
    keys = [r["key"] for r in res["rows"]]
    assert len(keys) == len(set(keys)) == len(res["rank"])
    main = {m["key"]: m for m in res["main"]}
    # unknown edge: no chance computed, label NEITHER
    assert main["G1"]["p_top_pick"] is None and main["G1"]["label_pick"] == "NEITHER"
    # pooling a second era can only add years
    assert main["A2"]["years_eff"] > main["A1"]["years_eff"]
    assert main["A2"]["p_top_mech"] > main["A1"]["p_top_mech"]
    # ranking is by the pick-bar chance at the plausible top
    p = [main[k]["p_top_pick"] or 0.0 for k in res["rank"]]
    assert p == sorted(p, reverse=True)


def test_simulation_checks_formula_small() -> None:
    out = dv.simulate(n=20, rho=0.1, s=0.25, years=30, draws=600, seed=7, chunk=200)
    assert out["ok"] == 1.0
