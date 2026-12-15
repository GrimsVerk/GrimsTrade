"""Offline tests of research/lib/fwdpower1.py (forward-record power; synthetic, no data, no git)."""

from __future__ import annotations

import importlib
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "lib"))
fp: Any = importlib.import_module("fwdpower1")


def test_levels_and_analytic_years() -> None:
    assert pytest.approx(3.209, abs=0.001) == fp.Z_BAR
    # R1's anchor: 0.70 power at IR 0.30 on the bar needs about 155 years (power-calib-1)
    assert fp.analytic_years(0.30, 0.70, fp.Z_BAR) == pytest.approx(155, abs=1)
    assert fp.analytic_years(0.30, 0.50, fp.Z_05) == pytest.approx(30.06, abs=0.01)


def test_years_needed_matches_analytic_with_constant_critical_value() -> None:
    for ir in (0.15, 0.30, 0.50):
        for tg in (0.5, 0.8):
            y = fp.years_needed(ir, tg, 12, lambda n: fp.Z_BAR)
            assert y == pytest.approx(fp.analytic_years(ir, tg, fp.Z_BAR), abs=0.011)


def test_nw_t_equals_plain_t_without_lags() -> None:
    rng = np.random.default_rng(1)
    x = rng.standard_normal((3, 50)) + 0.2
    t = fp.nw_t(x, lags=0)
    plain = x.mean(axis=1) / (x.std(axis=1) / np.sqrt(50))
    assert t == pytest.approx(plain)


def test_series_long_run_scale_and_plant() -> None:
    rng = np.random.default_rng(2)
    x = fp.series(rng, 400, 2000, "normal", 0.10, 0.0)
    # long-run SD 1: the SD of the mean times sqrt(n) is about 1
    assert float(x.mean(axis=1).std() * np.sqrt(2000)) == pytest.approx(1.0, abs=0.1)
    assert fp.plant_mu(0.30, 12) == pytest.approx(0.30 / np.sqrt(12))


def test_k_eff_and_rounding() -> None:
    assert fp.k_eff(12, 0.0) == pytest.approx(12.0)
    assert fp.k_eff(12, 1.0) == pytest.approx(1.0)
    # 12% a year -> monthly SD about 3.46 points; rounding adds 1/12 of a point squared
    assert fp.rounding_multiplier(12.0, 1) == pytest.approx(1 + (1 / 12) / 12.0)
    c = np.array([[1.0, 0.5], [0.5, 1.0]])
    assert fp.mean_offdiag(c) == pytest.approx(0.5)
    assert fp.participation_ratio(c) == pytest.approx(4 / 2.5)


def test_record_helpers_take_last_snapshot_per_day() -> None:
    snaps = [
        {"a": {"equity": 100.0, "marked_on": "2026-11-11"}},
        {"a": {"equity": 101.0, "marked_on": "2026-11-12"}},
        {"a": {"equity": 102.0, "marked_on": "2026-11-12"}},
        {"a": {"equity": 99.96, "marked_on": "2026-11-13"}},
    ]
    eq = fp.equity_by_day(snaps)
    assert eq["a"] == {"2026-11-11": 100.0, "2026-11-12": 102.0, "2026-11-13": 99.96}
    r = fp.daily_returns(eq["a"])
    assert r["2026-11-12"] == pytest.approx(0.02)
    assert r["2026-11-13"] == pytest.approx(-0.02)
    flat = {
        "x": {"d1": 0.0, "d2": 0.0, "d3": 0.0, "d4": 0.0},
        "y": {"d1": 0.1, "d2": -0.1, "d3": 0.2, "d4": 0.0},
    }
    c, dropped = fp.corr_of(flat, ["x", "y"])
    assert dropped == ["x"] and c.shape == (1, 1)


def test_all_cash_book_is_left_out_of_the_correlation() -> None:
    snaps = [
        {"cash": {"positions": {}}, "held": {"positions": {}}},
        {"cash": {"positions": {}}, "held": {"positions": {"SPY": 1.0}}},
    ]
    assert fp.all_cash_books(snaps) == ["cash"]
    rets = {
        "cash": {"d1": 1e-4, "d2": 0.0, "d3": 1e-4, "d4": 0.0},
        "y": {"d1": 0.1, "d2": -0.1, "d3": 0.2, "d4": 0.0},
        "z": {"d1": 0.05, "d2": -0.02, "d3": 0.1, "d4": 0.01},
    }
    c, dropped = fp.corr_of(rets, ["cash", "y", "z"], fp.all_cash_books(snaps))
    assert dropped == ["cash"] and c.shape == (2, 2)
    c_all, dropped_all = fp.corr_of(rets, ["cash", "y", "z"])
    assert dropped_all == [] and c_all.shape == (
        3,
        3,
    )  # accrual has variance: only the cash test drops it
