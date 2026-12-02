"""Research replays other symbols without touching the live universe (#252, eng-universe-1).

- `gym.simulate(..., universe=)` classifies symbols by the mapping passed, and the global
  `data.UNIVERSE` stays the live six.
- `harness.live_strategies_see(syms)` lends research symbols to the global for one `with`
  block (for unmodified live strategies) and restores it exactly, also when the block raises.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType

import pytest

from grimstrade import data, gym
from grimstrade.data import CRYPTO, ETF, Bar, History
from grimstrade.gym import Decision

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"
NO_COSTS = {CRYPTO: gym.Costs(0, 0), ETF: gym.Costs(0, 0)}


@pytest.fixture(scope="module")
def harness() -> ModuleType:
    sys.path.insert(0, str(LIB))
    spec = importlib.util.spec_from_file_location("harness_under_test_universe", LIB / "harness.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _week(sym_price: float = 10.0) -> list[Bar]:
    d0 = date(2026, 11, 2)  # Monday; bars every calendar day for two weeks
    return [Bar(d0 + timedelta(days=i), sym_price, sym_price, sym_price, sym_price, 1.0)
            for i in range(14)]  # fmt: skip


FRIDAY = datetime(2026, 11, 6, 22, 30, tzinfo=UTC)
HIST: History = {"ZZZ": _week()}  # a symbol the live universe does not know


def test_simulate_rejects_a_symbol_outside_the_universe() -> None:
    with pytest.raises(ValueError, match="unknown symbols"):
        gym.simulate([Decision(FRIDAY, {"ZZZ": 1.0})], HIST, costs=NO_COSTS)


@pytest.mark.parametrize("cls", [CRYPTO, ETF])
def test_simulate_times_fills_by_the_passed_universe(cls: str) -> None:
    live = dict(data.UNIVERSE)
    res = gym.simulate(
        [Decision(FRIDAY, {"ZZZ": 1.0})], HIST, costs=NO_COSTS, universe={"ZZZ": cls}
    )
    (fill,) = res.fills
    # Same next bar (Saturday's), opened at the class's own time: crypto at 00:00 UTC, an ETF
    # at its exchange open later that day.
    sat = datetime(2026, 11, 7, tzinfo=UTC)
    if cls == CRYPTO:
        assert fill.time == sat
    else:
        assert fill.time.date() == sat.date() and fill.time > sat
    assert live == data.UNIVERSE and "ZZZ" not in data.UNIVERSE


def test_live_strategies_see_lends_and_restores(harness: ModuleType) -> None:
    extra = next(s for s in harness.UNIVERSE if s not in data.UNIVERSE)
    live = dict(data.UNIVERSE)
    with harness.live_strategies_see([extra]):
        assert data.UNIVERSE[extra] == harness.UNIVERSE[extra]
        assert {k: v for k, v in data.UNIVERSE.items() if k != extra} == live
    assert live == data.UNIVERSE


def test_live_strategies_see_restores_on_an_exception(harness: ModuleType) -> None:
    extra = next(s for s in harness.UNIVERSE if s not in data.UNIVERSE)
    live = dict(data.UNIVERSE)
    with pytest.raises(RuntimeError), harness.live_strategies_see([extra]):
        data.UNIVERSE["ALSO-ADDED-INSIDE"] = ETF  # even edits inside the block are undone
        raise RuntimeError("strategy failed")
    assert live == data.UNIVERSE
