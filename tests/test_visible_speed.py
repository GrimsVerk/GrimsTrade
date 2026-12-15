"""`data.VisibleHistory` (visible-speed-1) gives, for every decision time, exactly the bars
`data.visible_history` gives: the same Bar objects, in the same order, in a fresh plain list, for
sorted, tied, gapped, NaN, empty, unsorted and non-list histories; and `gym.backtest` hands every
strategy, every day, what the old filter loop handed it. Seeded randomness only."""

from __future__ import annotations

import math
import random
from collections import deque
from collections.abc import Sequence
from datetime import UTC, date, datetime, time, timedelta

import pytest

from grimstrade import data, gym
from grimstrade.data import CRYPTO, ETF, UNIVERSE, Bar, History, Universe, VisibleHistory
from grimstrade.strategies import LIVE

D0 = date(2025, 1, 1)


def old_visible(bars: Sequence[Bar], asset_class: str, at: datetime) -> list[Bar]:
    """The filter as it was before visible-speed-1 (frozen here as the oracle)."""
    return [b for b in bars if data.close_time(asset_class, b.date) <= at]


def old_backtest(
    strategy: gym.Strategy, history: History, start: date, end: date, u: Universe | None = None
) -> list[gym.Decision]:
    """`gym.backtest` as it was before visible-speed-1."""
    out = []
    d = start
    while d <= end:
        t = datetime.combine(d, gym.DECIDE_AT, tzinfo=UTC)
        weights, _ = strategy(data.visible_history(history, t, u))
        out.append(gym.Decision(t, weights))
        d += timedelta(days=1)
    return out


class Tup(tuple[Bar, ...]):
    """A non-list Sequence: a slice of it is a tuple, the old filter gave a list."""


class Sub(list[Bar]):
    """A list subclass: a slice of it is a plain list, as the filter did."""


def random_bars(rng: random.Random, asset_class: str, shape: str) -> Sequence[Bar]:
    n = rng.choice([0, 1, 2, 3, 7, 40, 120])
    days: list[date] = []
    d = D0 + timedelta(days=rng.randrange(0, 30))
    for _ in range(n):
        days.append(d)
        r = rng.random()
        if r < 0.15:
            continue  # a tie: the same day again
        d += timedelta(days=1 if r < 0.7 else rng.randrange(2, 9))  # a step or a gap
    if shape == "unsorted":
        rng.shuffle(days)
    elif shape == "one_swap" and len(days) > 2:
        i = rng.randrange(len(days) - 1)
        days[i], days[i + 1] = days[i + 1], days[i]
    if asset_class == ETF and rng.random() < 0.5:
        days = [x for x in days if x.weekday() < 5]
    bars = []
    for x in days:
        px = rng.choice([math.nan, 0.0, -1.0, 1e300, rng.uniform(1, 500)])
        bars.append(Bar(x, px, px, px, px, rng.choice([math.nan, 0.0, 1.0])))
    kind = rng.random()
    if kind < 0.15:
        return Tup(bars)
    if kind < 0.3:
        return Sub(bars)
    return bars


def times_to_ask(rng: random.Random, history: History, u: Universe) -> list[datetime]:
    """Every close time present, a second either side of some, the decision times of each day in
    range, and times before and after everything."""
    out = {datetime.combine(D0 - timedelta(days=5), time(0), tzinfo=UTC)}
    for s, bars in history.items():
        for b in bars:
            c = data.close_time(u[s], b.date)
            out |= {c, c - timedelta(seconds=1), c + timedelta(seconds=1)}
    for k in range(-3, 200):
        day = D0 + timedelta(days=k)
        out.add(datetime.combine(day, gym.DECIDE_AT, tzinfo=UTC))
        out.add(datetime.combine(day, data.ETF_CLOSE_UTC, tzinfo=UTC))
        extra = rng.choice([time(0), time(13, 30), time(23, 59)])
        out.add(datetime.combine(day, extra, tzinfo=UTC))
    return sorted(out)


def same(got: dict[str, list[Bar]], want: dict[str, list[Bar]]) -> None:
    assert list(got) == list(want)  # same symbols, same order
    for s in want:
        assert type(got[s]) is list
        assert len(got[s]) == len(want[s])
        assert all(a is b for a, b in zip(got[s], want[s], strict=True)), s


@pytest.mark.parametrize("shape", ["sorted", "one_swap", "unsorted"])
def test_the_bisect_gives_the_filter_s_bars_at_every_time(shape: str) -> None:
    rng = random.Random(f"visible-speed-1 {shape}")
    for _ in range(60):
        u: dict[str, str] = {}
        history: dict[str, Sequence[Bar]] = {}
        for j in range(rng.randrange(0, 6)):
            s = f"S{j}"
            u[s] = rng.choice([CRYPTO, ETF, "other"])  # an unknown class is timed like an ETF
            history[s] = random_bars(rng, u[s], shape)
        view = VisibleHistory(history, u)
        for t in times_to_ask(rng, history, u):
            got = view.at(t)
            same(got, data.visible_history(history, t, u))
            same(got, {s: old_visible(b, u[s], t) for s, b in history.items()})


def test_each_call_gives_fresh_lists() -> None:
    bars = [Bar(D0 + timedelta(days=k), 1.0, 1.0, 1.0, 1.0, 1.0) for k in range(10)]
    view = VisibleHistory({"BTC": bars})
    t = datetime.combine(D0 + timedelta(days=20), time(0), tzinfo=UTC)
    first = view.at(t)
    first["BTC"].clear()
    assert view.at(t)["BTC"] == bars and len(bars) == 10


def test_sequences_that_cannot_be_sliced_and_later_changes_to_the_lists() -> None:
    bars = [Bar(D0 + timedelta(days=k), 1.0, 1.0, 1.0, 1.0, 1.0) for k in range(10)]
    t = datetime.combine(D0 + timedelta(days=5), time(0), tzinfo=UTC)
    q = deque(bars)  # a Sequence that cannot be sliced: the filter took it, so must the bisect
    same(VisibleHistory({"BTC": q}).at(t), data.visible_history({"BTC": q}, t))
    mine = list(bars)
    view = VisibleHistory({"BTC": mine})
    want = view.at(t)
    mine.insert(0, Bar(D0 - timedelta(days=9), 2.0, 2.0, 2.0, 2.0, 2.0))
    same(view.at(t), want)  # read once, at the start: the insert is not seen


def test_the_default_universe_and_its_errors_are_unchanged() -> None:
    t = datetime(2025, 3, 1, 22, 30, tzinfo=UTC)
    bars = [Bar(D0 + timedelta(days=k), 1.0, 1.0, 1.0, 1.0, 1.0) for k in range(100)]
    h = {"BTC": bars, "SPY": [b for b in bars if b.date.weekday() < 5]}
    same(VisibleHistory(h).at(t), data.visible_history(h, t))
    with pytest.raises(KeyError, match="NOPE"):
        data.visible_history({"NOPE": bars}, t)
    with pytest.raises(KeyError, match="NOPE"):
        VisibleHistory({"NOPE": bars})
    # No decision day: neither backtest looks the symbol up.
    assert gym.backtest(LIVE["equal_weight"], {"NOPE": bars}, D0, D0 - timedelta(days=1)) == []
    assert old_backtest(LIVE["equal_weight"], {"NOPE": bars}, D0, D0 - timedelta(days=1)) == []
    with pytest.raises(KeyError, match="NOPE"):
        gym.backtest(LIVE["equal_weight"], {"NOPE": bars}, D0, D0)


def synthetic(rng: random.Random, n: int) -> dict[str, list[Bar]]:
    out = {}
    for s, c in UNIVERSE.items():
        px, bars = 100.0, []
        for k in range(n):
            d = D0 + timedelta(days=k)
            if c == ETF and d.weekday() >= 5:
                continue
            if rng.random() < 0.03:
                continue  # a missing bar
            nxt = px * math.exp(rng.gauss(0.0003, 0.02))
            bars.append(Bar(d, px, max(px, nxt), min(px, nxt), nxt, 1.0))
            px = nxt
        out[s] = bars
    return out


def test_every_live_strategy_sees_the_old_bars_and_decides_the_same_every_day() -> None:
    rng = random.Random("visible-speed-1 live")
    history = synthetic(rng, 420)
    start, end = D0 + timedelta(days=200), D0 + timedelta(days=425)  # past the last bar too
    for name, strategy in LIVE.items():
        seen_new: list[dict[str, list[Bar]]] = []
        seen_old: list[dict[str, list[Bar]]] = []

        def rec(into: list[dict[str, list[Bar]]], s: gym.Strategy = strategy) -> gym.Strategy:
            def strat(h: History) -> tuple[gym.Weights, str]:
                into.append({k: list(v) for k, v in h.items()})
                return s(h)

            return strat

        new = gym.backtest(rec(seen_new), history, start, end)
        old = old_backtest(rec(seen_old), history, start, end)
        assert repr(new) == repr(old), name  # repr: NaN weights compare too
        assert len(seen_new) == len(seen_old) == (end - start).days + 1
        for a, b in zip(seen_new, seen_old, strict=True):
            same(a, b)


def test_a_strategy_that_changes_its_input_does_not_change_later_days() -> None:
    rng = random.Random("visible-speed-1 mutate")
    history = synthetic(rng, 120)
    start, end = D0 + timedelta(days=30), D0 + timedelta(days=60)

    def greedy(h: History) -> tuple[gym.Weights, str]:
        n = {s: len(b) for s, b in h.items()}
        for b in h.values():
            b.clear()  # type: ignore[attr-defined]
        return {"BTC": n["BTC"] / 1000}, ""

    assert gym.backtest(greedy, history, start, end) == old_backtest(greedy, history, start, end)
