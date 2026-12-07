"""rulec-speed-2 (research/lib/rulecspeed2.py): fitted GJR models and rule-X variants.

- The lane's C and X books are fastcap-nonstock-1's (#347) books exactly.
- The rule-X variant function equals kfair1.expanding_k_x without options; the rolling and
  yearly options behave as carded.
- The GJR fit recovers known parameters; the simulation has the fitted volatility.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType

import numpy as np

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


def _load(name: str) -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location(name, LIB / f"{name}.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


r2 = _load("rulecspeed2")
r1 = _load("rulecspeed1")
ns = _load("fastcap_nonstock1")
kf = _load("kfair1")


def test_books_equal_nonstock_books() -> None:
    rng = np.random.default_rng(3)
    days, px = r1.synthetic("garch-slow", 6, 0.3, rng)
    got = r2.books_cx(days, px)
    assert got is not None
    ref = ns.run_market("syn", "test", days, px)
    assert ref is not None
    for book in ("slow-d", "fc-ewma10", "rs-42"):
        assert math.isclose(got["C"][book], ref["C"].m[book]["sharpe"], abs_tol=1e-12)
        assert math.isclose(got["X"][book], ref["X"].m[book]["sharpe"], abs_tol=1e-12)


def _sig(n: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    d0 = date(2000, 1, 1)
    ords = np.array([(d0 + timedelta(days=i)).toordinal() for i in range(n)], dtype=np.int64)
    s = np.exp(rng.standard_normal(n) * 0.3) * 0.15
    s[:40] = np.nan
    return ords, s


def test_variant_defaults_equal_kfair() -> None:
    ords, s = _sig(2500, 1)
    a = kf.expanding_k_x(ords, s, 0.66)
    b = r2.k_x_var(ords, s, 0.66)
    assert np.array_equal(np.isnan(a), np.isnan(b))
    assert np.allclose(a[np.isfinite(a)], b[np.isfinite(b)], rtol=0, atol=0)


def test_rolling_and_yearly() -> None:
    ords, s = _sig(3000, 2)
    roll = r2.k_x_var(ords, s, 0.66, roll_days=400)
    i = 2900
    # the k in force at step i was solved at the last month start <= i on the last 400 days
    ms = np.flatnonzero(kf.month_start(ords)[: i + 1])[-1]
    win = s[(ords >= ords[ms] - 400) & (np.arange(len(s)) < ms)]
    win = win[np.isfinite(win)]
    assert math.isclose(roll[i], r2.fc.solve_k(win, 0.66), rel_tol=1e-12)
    yr = r2.k_x_var(ords, s, 0.66, yearly=True)
    fin = np.flatnonzero(np.isfinite(yr))
    changes = [j for j in fin[1:] if yr[j] != yr[j - 1]]
    assert all(date.fromordinal(int(ords[j])).month == 1 for j in changes)
    assert np.isnan(yr[: fin[0]]).all() and fin[0] == np.flatnonzero(np.isfinite(
        kf.expanding_k_x(ords, s, 0.66)))[0]  # fmt: skip


def test_gjr_fit_recovers_parameters() -> None:
    p = {"mu": 2e-4, "omega": 2e-6, "alpha": 0.05, "gamma": 0.08, "beta": 0.88, "nu": 6.0,
         "h0": 2e-6 / (1 - 0.05 - 0.04 - 0.88)}  # fmt: skip
    r, clipped = r2.sim_gjr(p, 20_000, np.random.default_rng(11), None)
    assert clipped == 0
    g = r2.fit_gjr(r)
    assert abs(g["gamma"] - 0.08) < 0.04
    assert abs(g["beta"] - 0.88) < 0.04
    assert abs(g["persistence"] - 0.97) < 0.02
    assert 4.0 < g["nu"] < 9.0


def test_edge_simulation_uses_drift() -> None:
    p = {"mu": 0.0, "omega": 1e-6, "alpha": 0.05, "gamma": 0.0, "beta": 0.9, "nu": 8.0,
         "h0": 2e-5}  # fmt: skip
    e = {"a": 5e-4, "b1": 0.0, "b2": 0.0, "hbar": 2e-5}
    r, _ = r2.sim_gjr(p, 50_000, np.random.default_rng(12), e)
    assert abs(float(r.mean()) - 5e-4) < 3 * float(r.std()) / math.sqrt(len(r))
    x = r2.edge_x(np.array([1.0, 2.0, 4.0]), 2.0)
    assert np.allclose(x[:, 0], [-0.5, 0.0, 1.0])
    assert np.allclose(x[:, 1], [0.0, math.log(2.0), math.log(4.0 / 1.5)])
