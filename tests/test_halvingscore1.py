"""halving-score-1 (research/lib/halvingscore1_core.py): the forward window's pure parts.

- The window is days 548..912 after the 2024 halving, the same days as the frozen rule's.
- Coinbase daily close = the close of the day's latest 1-minute candle (UTC), order-free.
- The window score reads equity at the close before the window and at its last day.
- Source differences: identical series give no gap; a constant 1% gap is reported as such.
- The frozen rule on random prices holds BTC on the Friday before the window and is in cash
  from the first Friday inside it to the window's end.
"""

from __future__ import annotations

import importlib.util
import math
import random
import sys
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from types import ModuleType

import pytest

from grimstrade import data

LIB = Path(__file__).resolve().parents[1] / "research" / "lib"


@pytest.fixture(scope="module")
def lib() -> Iterator[dict[str, ModuleType]]:
    pytest.importorskip("numpy")
    saved_universe = dict(data.UNIVERSE)
    saved_path = list(sys.path)
    sys.path.insert(0, str(LIB))
    mods: dict[str, ModuleType] = {}
    for name in ("harness", "common", "macro", "halving2_core", "halving2", "halvingscore1_core"):
        spec = importlib.util.spec_from_file_location(name, LIB / f"{name}.py")
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        mods[name] = mod
    yield mods
    data.UNIVERSE.clear()
    data.UNIVERSE.update(saved_universe)
    sys.path[:] = saved_path


def _ts(d: date, minute: int) -> int:
    return int(datetime.combine(d, datetime.min.time(), UTC).timestamp()) + 60 * minute


def test_window_is_the_rules_days(lib: dict[str, ModuleType]) -> None:
    h, k = lib["halving2_core"], lib["halvingscore1_core"]
    assert (date(2025, 10, 19), date(2026, 10, 18)) == (k.WIN_FIRST, k.WIN_LAST)
    cal = h.CALENDARS["BTC"]
    assert cal[-1] == k.HALVING
    assert not h.in_window(cal, k.WIN_FIRST - timedelta(days=1))
    assert h.in_window(cal, k.WIN_FIRST) and h.in_window(cal, k.WIN_LAST)
    assert not h.in_window(cal, k.WIN_LAST + timedelta(days=1))
    assert k.RUN_START.weekday() == 4 and (k.WIN_FIRST - k.RUN_START).days < 7


def test_coinbase_close_is_last_minute_of_utc_day(lib: dict[str, ModuleType]) -> None:
    k = lib["halvingscore1_core"]
    d1, d2 = date(2026, 1, 1), date(2026, 1, 2)
    candles = [
        [_ts(d1, 1439), 1, 1, 1, 101.0, 1],  # 23:59 of d1: d1's close
        [_ts(d1, 0), 1, 1, 1, 90.0, 1],
        [_ts(d2, 0), 1, 1, 1, 102.0, 1],  # 00:00 of d2 belongs to d2
        [_ts(d1, 600), 1, 1, 1, 95.0, 1],
        [_ts(d2, 30), 1, 1, 1, 103.0, 1],
        [_ts(d1, 1439), 1, 1, 1, 101.0, 1],  # a duplicate from an overlapping file
    ]
    assert k.coinbase_daily_closes(candles) == {d1: 101.0, d2: 103.0}


def test_window_score(lib: dict[str, ModuleType]) -> None:
    k = lib["halvingscore1_core"]
    a = k.WIN_FIRST - timedelta(days=3)
    days = [a + timedelta(days=i) for i in range(380)]
    eq = [100.0 + i for i in range(380)]
    i0 = days.index(k.WIN_FIRST - timedelta(days=1))
    i1 = days.index(k.WIN_LAST)
    assert k.window_score(days, eq) == pytest.approx(eq[i1] / eq[i0] - 1)
    assert k.window_score(days, [5.0] * 380) == 0.0


def test_differences(lib: dict[str, ModuleType]) -> None:
    k = lib["halvingscore1_core"]
    rng = random.Random(1)
    a0 = date(2025, 1, 1)
    a, p = {}, 100.0
    for i in range(50):
        p *= math.exp(rng.gauss(0, 0.03))
        a[a0 + timedelta(days=i)] = p
    same = k.differences(a, dict(a), a0, a0 + timedelta(days=49))
    assert same["gap_max_abs"] == 0.0 and same["ret_corr"] == pytest.approx(1.0)
    assert same["logret_a"] == same["logret_b"]
    b = {d: v * 1.01 for d, v in a.items() if d != a0 + timedelta(days=10)}
    off = k.differences(a, b, a0, a0 + timedelta(days=49))
    assert off["days"] == 49
    assert off["gap_median"] == pytest.approx(0.01) and off["gap_max_abs"] == pytest.approx(0.01)
    with pytest.raises(ValueError):
        k.differences(a, b, a0 + timedelta(days=100), a0 + timedelta(days=120))


def test_rule_is_cash_through_the_window(lib: dict[str, ModuleType]) -> None:
    h, k, harness, halving2 = (
        lib["halving2_core"], lib["halvingscore1_core"], lib["harness"], lib["halving2"],
    )  # fmt: skip
    rng = random.Random(7)
    a0 = date(2024, 6, 1)
    px, p = {}, 100.0
    for i in range((k.WIN_LAST - a0).days + 1):
        p *= math.exp(rng.gauss(0, 0.03))
        px[a0 + timedelta(days=i)] = p
    hist = {"BTC": h.bars(px)}
    run = harness.run(
        "test", "t", halving2.alone({"BTC": h.CALENDARS["BTC"]}), period="heldout",
        panel=harness.Panel(hist), history=hist, start=k.RUN_START, end=k.WIN_LAST, log=False,
    )  # fmt: skip
    by_day = {d.time.date(): d.weights for d in run.decisions}
    assert by_day[k.RUN_START] == {"BTC": 1.0}
    first_cash = date(2025, 10, 24)  # the first Friday inside the window
    for d, w in by_day.items():
        if d < first_cash:
            assert w == {"BTC": 1.0}, d
        else:
            assert w == {}, d
