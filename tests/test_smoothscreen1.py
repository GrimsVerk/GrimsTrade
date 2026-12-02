"""smooth-screen-1: the screen statistics and classes on synthetic series (offline, seeded)."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "research" / "lib" / "smoothscreen1.py"


@pytest.fixture(scope="module")
def m() -> ModuleType:
    spec = importlib.util.spec_from_file_location("smoothscreen1_under_test", PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def walk(n: int, seed: int, sd: float = 0.04) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return 100.0 * np.exp(np.cumsum(rng.normal(0.0, sd, n)))


def test_working_formula(m: ModuleType) -> None:
    assert m.working_rho(1) == 0.0
    assert m.working_rho(22) == pytest.approx((22**2 - 1) / (2 * (2 * 22**2 + 1)))
    assert m.working_rho(100_000) == pytest.approx(0.25, abs=1e-6)


def test_random_walk_reads_raw(m: ModuleType) -> None:
    s = m.screen(walk(5_000, 1))
    assert abs(s.acf1.rho) < 0.04
    assert abs(s.acf2.rho) < 0.04
    assert s.vr[6][0] == pytest.approx(1.0, abs=0.12)
    assert s.zero == 0.0
    assert m.classify(s)[0] == "raw"


def test_working_average_gives_a_quarter_and_reads_mild(m: ModuleType) -> None:
    # Daily random walk, each month's level = the mean of its 21 daily levels.
    daily = walk(21 * 3_000, 2, sd=0.01)
    s = m.screen(m.period_average(daily, 21))
    assert s.acf1.rho == pytest.approx(m.working_rho(21), abs=0.04)
    assert abs(s.acf2.rho) < 0.05
    assert s.working
    cls, fl = m.classify(s)
    assert cls == "mild"
    assert "3a" in fl


def test_centred_moving_average_reads_smoothed(m: ModuleType) -> None:
    lev = walk(3_000, 3)
    sm = np.exp(m.centred_ma(np.log(lev), 7))
    s = m.screen(sm)
    assert s.acf1.rho > 0.8
    assert s.vr[6][0] > 3.0
    cls, fl = m.classify(s)
    assert cls == "smoothed"
    assert {"1a", "1b", "1c"} <= set(fl)


def test_two_sided_smoother_leads_a_point_reference(m: ModuleType) -> None:
    lev = walk(3_000, 4)
    x_ref = m.changes(lev)
    sm = np.exp(m.centred_ma(np.log(lev), 5))
    x = m.changes(sm)
    r = m.reference(x, x_ref, "point", True)
    assert r.lead > 0.3  # the smoothed change of t already holds part of the true t+1 change
    assert r.lag > 0.3


def test_trailing_average_lags_a_point_reference(m: ModuleType) -> None:
    daily = walk(21 * 2_000, 5, sd=0.01)
    avg = m.period_average(daily, 21)
    point = daily[20::21][: len(avg)]
    r = m.reference(m.changes(avg), m.changes(point), "point", True)
    assert r.lag > 0.25  # last month's point move shows up in this month's average
    assert abs(r.lead) < 0.06


def test_repeated_values_read_stale(m: ModuleType) -> None:
    lev = np.repeat(walk(100, 6), 12)  # one annual value repeated twelve times
    s = m.screen(lev)
    assert s.zero == pytest.approx(11 / 12, abs=0.01)
    assert s.zrun == 11
    assert m.classify(s)[0] == "stale"


def test_linear_interpolation_reads_interpolated(m: ModuleType) -> None:
    rng = np.random.default_rng(7)
    jan = 4.0 + np.cumsum(rng.normal(0.0, 0.3, 120))  # a yield sampled each January
    months = np.arange(0, 12 * 119 + 1)
    y = np.round(np.interp(months / 12.0, np.arange(120), jan), 4)
    s = m.screen(y, kind="yield")
    assert s.step > 0.8
    assert s.step_base < 0.3
    cls, fl = m.classify(s)
    assert cls == "smoothed"
    assert "1d" in fl


def test_gaps_break_pairs(m: ModuleType) -> None:
    lev = walk(400, 8)
    lev[200] = np.nan
    x = m.changes(lev)
    assert np.isnan(x[199]) and np.isnan(x[200])
    s = m.screen(lev)
    assert s.n == 397
    assert s.acf1.pairs == 395


def test_short_series_is_not_classed(m: ModuleType) -> None:
    s = m.screen(walk(20, 9))
    assert m.classify(s) == ("short", [])
    a = m.screen(walk(25, 9), annual=True)
    assert m.classify(a)[0] != "short"


def test_return_series_screen(m: ModuleType) -> None:
    rng = np.random.default_rng(10)
    r = rng.normal(0.005, 0.04, 2_000)
    s = m.screen(np.array([]), kind="return", x=np.log1p(r))
    assert s.n == 2_000
    assert abs(s.acf1.rho) < 0.05
    assert np.isnan(s.step)


def test_variance_ratio_of_working_average(m: ModuleType) -> None:
    daily = walk(21 * 4_000, 11, sd=0.01)
    s = m.screen(m.period_average(daily, 21))
    # MA(1)-like with rho 0.25: VR(q) = 1 + 2 * 0.25 * (1 - 1/q)
    assert s.vr[2][0] == pytest.approx(1.25, abs=0.06)
    assert s.vr[6][0] == pytest.approx(1 + 0.5 * (5 / 6), abs=0.12)


def test_variance_ratio_z_of_random_walk_is_standard(m: ModuleType) -> None:
    # Robust z* is N(0, 1) under a random walk: one draw stays small, many draws have sd ~1.
    r = np.diff(np.log(walk(601, 21)))
    for q in (2, 6):
        assert abs(m.variance_ratio(r, q)[1]) < 3.0
    zs = [m.variance_ratio(np.diff(np.log(walk(601, 100 + i))), 2)[1] for i in range(200)]
    assert 0.8 < float(np.std(zs)) < 1.2


def test_variance_ratio_z_of_smoothed_series_is_large(m: ModuleType) -> None:
    daily = walk(21 * 600, 22, sd=0.01)
    r_avg = np.diff(np.log(m.period_average(daily, 21)))
    assert m.variance_ratio(r_avg, 2)[1] > 3.0
    r_ma = np.diff(m.centred_ma(np.log(walk(600, 23)), 7))
    assert m.variance_ratio(r_ma, 6)[1] > 3.0
