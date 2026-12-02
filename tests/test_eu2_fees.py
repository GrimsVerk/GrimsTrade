"""eu-2's fixed-fee wrapper still fits the gym's order step (research/lib/eu2.py, `fixed_fees`).

The wrapper replaced `gym._execute` with the argument list of an older gym (7 parameters, before
`unpaid` and `universe`), so every fee run after G2 reached main (2026-11-24) would crash with
a TypeError; the 2026-11-18 eu records predate it. These tests fail as soon as the gym's step
and the wrapper drift apart again.
"""

from __future__ import annotations

import importlib.util
import inspect
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType

import pytest

from grimstrade import gym
from grimstrade.data import ETF, Bar, History
from grimstrade.gym import Decision

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
NO_COSTS = {"crypto": gym.Costs(0, 0), "etf": gym.Costs(0, 0)}
UNI = {"SPY": ETF, "ZZEU": ETF}  # ZZEU: an ETF only this test's universe knows


@pytest.fixture(scope="module")
def eu2() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("eu2_under_test", LIB / "eu2.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _bars(prices: list[float]) -> list[Bar]:
    d0 = date(2026, 11, 9)  # a Monday: five weekday bars
    return [Bar(d0 + timedelta(days=i), p, p, p, p, 1.0) for i, p in enumerate(prices)]


def _at(d: int) -> datetime:
    return datetime(2026, 11, d, 22, 30, tzinfo=UTC)


HIST: History = {"SPY": _bars([10, 11, 12, 11, 13]), "ZZEU": _bars([20, 21, 19, 22, 23])}
DECS = [Decision(_at(9), {"SPY": 1.0}), Decision(_at(11), {"ZZEU": 1.0})]


def _run() -> gym.Result:
    return gym.simulate(DECS, HIST, costs=NO_COSTS, band=0.0, universe=UNI)


def test_wrapper_takes_the_gyms_parameters(eu2: ModuleType) -> None:
    orig = gym._execute
    with eu2.fixed_fees(eu2.FeeState(0.0, 0.0)):
        assert gym._execute is not orig
        assert list(inspect.signature(gym._execute).parameters) == list(
            inspect.signature(orig).parameters
        )
    assert gym._execute is orig


def test_zero_fee_wrapper_equals_the_plain_gym(eu2: ModuleType) -> None:
    plain = _run()
    with eu2.fixed_fees(eu2.FeeState(0.0, 0.0)):
        wrapped = _run()
    assert wrapped.equity == plain.equity and wrapped.fills == plain.fills


def test_fee_per_etf_order_is_debited(eu2: ModuleType) -> None:
    plain = _run()
    st = eu2.FeeState(per_order=0.001, per_year=0.0)
    with eu2.fixed_fees(st):
        res = _run()
    # Buy SPY, then sell SPY and buy ZZEU (classified through the passed universe): 3 orders.
    assert len(plain.fills) == 3 and st.orders == 3
    assert st.paid == pytest.approx(0.003)
    assert res.equity[-1][1] < plain.equity[-1][1]


def test_wrapper_restored_after_an_exception(eu2: ModuleType) -> None:
    orig = gym._execute
    with pytest.raises(RuntimeError), eu2.fixed_fees(eu2.FeeState(0.0, 0.0)):
        raise RuntimeError("boom")
    assert gym._execute is orig
