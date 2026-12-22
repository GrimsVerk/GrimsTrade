"""The perpetuals simulator: hand-worked cases, agreement with the long-only gym, no peeking."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import numpy as np
import pytest

from grimstrade import gym
from grimstrade.data import CRYPTO, Bar
from grimstrade.perp_gym import (
    PerpCosts,
    PerpEnv,
    PerpMarket,
    PerpRules,
    PerpSim,
    peek_test,
    project,
    simulate,
)

FREE = PerpCosts(fee=0.0, impact=0.0)
LOOSE = PerpRules(neutral=False, min_order=0.0)


def market(
    price: list[list[float]], funding: list[list[float]] | None = None, spread: float = 0.0
) -> PerpMarket:
    p = np.array(price, dtype=float)
    f = np.zeros_like(p) if funding is None else np.array(funding, dtype=float)
    return PerpMarket(p, f, np.full_like(p, spread), np.full_like(p, 1e9), np.full_like(p, 0.05))


def noise(t: int = 200, n: int = 6, seed: int = 1) -> PerpMarket:
    rng = np.random.default_rng(seed)
    p = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, (t, n)), 0))
    f = np.where(np.arange(t)[:, None] % 8 == 7, rng.normal(0, 3e-4, (t, n)), 0.0)
    return PerpMarket(p, f, np.full_like(p, 2e-4), np.full_like(p, 1e8), np.full_like(p, 0.05))


def test_short_gains_when_the_price_falls_and_fills_one_bar_late() -> None:
    m = market([[100.0], [100.0], [90.0]])
    r = simulate(m, [(0, np.array([-1.0]))], 1000.0, FREE, LOOSE)
    assert r.equity.tolist() == pytest.approx([1000.0, 1100.0])
    # the move from bar 0 to bar 1 happens before the fill
    m = market([[100.0], [50.0], [50.0]])
    assert simulate(m, [(0, np.array([-1.0]))], 1000.0, FREE, LOOSE).equity[-1] == 1000.0


@pytest.mark.parametrize(("side", "gain"), [(1.0, -10.0), (-1.0, 10.0)])
def test_funding_is_paid_by_longs_and_received_by_shorts(side: float, gain: float) -> None:
    # due at the fill bar's own close (not charged) and at the next one (charged)
    m = market([[100.0]] * 3, [[0.0], [0.01], [0.01]])
    r = simulate(m, [(0, np.array([side]))], 1000.0, FREE, LOOSE)
    assert r.equity[-1] == pytest.approx(1000.0 + gain)
    assert r.funding_pnl.sum() == pytest.approx(gain)


def test_costs_are_fee_plus_half_spread_plus_impact() -> None:
    m = market([[100.0]] * 3, spread=0.0002)
    r = simulate(m, [(0, np.array([1.0]))], 1e5, PerpCosts(fee=0.0005, impact=0.1), LOOSE)
    want = 1e5 * (0.0005 + 0.0002 + 0.1 * 0.05 * np.sqrt(1e5 / 1e9))
    assert r.costs.sum() == pytest.approx(want)
    assert r.equity[-1] == pytest.approx(1e5 - want)


def test_dead_contract_is_settled_at_its_last_price() -> None:
    m = market([[10.0, 10.0]] * 2 + [[8.0, 10.0]] + [[np.nan, 10.0]] * 5)
    rules = PerpRules(min_order=0.0, delist_after=3)
    r = simulate(m, [(0, np.array([0.5, -0.5]))], 1000.0, FREE, rules)
    assert r.account.units[0] == 0.0 and r.account.units[1] < 0.0
    assert r.equity[-1] == pytest.approx(900.0)


def test_order_for_a_contract_that_does_not_trade_is_dropped() -> None:
    m = market([[10.0, 10.0, 10.0], [10.0, np.nan, 10.0], [10.0, 10.0, 10.0]])
    r = simulate(m, [(0, np.array([0.3, 0.2, -0.5]))], 1000.0, FREE, PerpRules(min_order=0.0))
    assert r.account.units[1] == 0.0
    assert r.net[-1] == pytest.approx(0.0, abs=1e-12)  # still neutral without it


def test_losing_everything_closes_the_account() -> None:
    m = market([[100.0], [100.0], [196.0], [400.0], [10.0]])
    r = simulate(m, [(0, np.array([-1.0]))], 1000.0, FREE, LOOSE)
    assert r.liquidated and r.account.units[0] == 0.0
    assert r.equity[-1] == r.equity[1]


def test_projection_is_neutral_and_within_the_limit() -> None:
    w = project(np.array([3.0, 1.0, -1.0, np.nan, 0.0]), PerpRules(max_gross=1.0))
    assert w.sum() == pytest.approx(0.0) and np.abs(w).sum() == pytest.approx(1.0)
    assert (np.sign(w) == [1, 1, -1, 0, 0]).all()
    assert not project(np.array([1.0, 2.0]), PerpRules()).any()  # nothing to short against


def test_books_add_up_every_bar() -> None:
    m, rng = noise(), np.random.default_rng(3)
    r = simulate(m, [(k, rng.normal(size=6)) for k in range(0, 190, 10)], 1e4)
    steps = np.diff(np.concatenate([[1e4], r.equity]))
    assert steps == pytest.approx(r.price_pnl + r.funding_pnl - r.costs, abs=1e-7)
    assert np.abs(r.net).max() < 0.05 and r.gross.max() < 1.2


def test_same_answer_as_the_long_only_gym() -> None:
    """One coin, long only, no funding: the two simulators must agree to the cent."""
    rng = np.random.default_rng(5)
    opens = 100 * np.exp(np.cumsum(rng.normal(0, 0.03, 60)))
    day = [date(2024, 1, 1) + timedelta(days=i) for i in range(60)]
    bars = [
        Bar(d, float(o), float(o), float(o), float(o), 1.0) for d, o in zip(day, opens, strict=True)
    ]
    weights = rng.uniform(0.1, 0.9, 58)
    costs = {CRYPTO: gym.Costs(fee=0.0005, slip=0.0002)}
    decisions = [
        gym.Decision(datetime(d.year, d.month, d.day, 12, tzinfo=UTC), {"BTC": float(w)})
        for d, w in zip(day[:58], weights, strict=True)
    ]
    old = gym.simulate(decisions, {"BTC": bars}, costs=costs)
    m = market([[float(o)] for o in opens], spread=0.0002)
    rules = PerpRules(neutral=False, band=gym.BAND, min_order=0.0)
    new = simulate(m, list(enumerate(weights[:, None])), 1e4, PerpCosts(0.0005, 0.0), rules)
    assert new.equity[-1] == pytest.approx(old.equity[-1][1], rel=2e-6)


def test_env_gives_the_simulators_result() -> None:
    m, rng = noise(), np.random.default_rng(3)
    acts = [rng.uniform(-1, 1, 6).astype(np.float32) for _ in range(8)]
    env = PerpEnv(m, lambda k: m.price[k] / m.price[max(k - 24, 0)] - 1, 24, 199)
    obs, _ = env.reset(seed=0)
    assert env.observation_space.contains(obs)
    total, end = 0.0, False
    for a in acts:
        _, reward, _, end, _ = env.step(a)
        total += reward
    r = simulate(m, [(24 + 24 * i, a.astype(float)) for i, a in enumerate(acts)], start=24)
    assert end and total == pytest.approx(np.log(r.equity[-1] / 1e4))


def test_peek_test_finds_a_leak_and_clears_an_honest_rule() -> None:
    def honest(x: PerpMarket) -> np.ndarray:
        return np.vstack([np.zeros((1, 6)), x.price[1:] / x.price[:-1] - 1])

    def leaky(x: PerpMarket) -> np.ndarray:
        return np.vstack([x.price[1:] / x.price[:-1] - 1, np.zeros((1, 6))])

    assert peek_test(honest, noise(), 100) == 0.0
    assert peek_test(leaky, noise(), 100) > 0.0


def test_an_order_cannot_fill_on_the_bar_it_was_decided() -> None:
    with pytest.raises(ValueError, match="close it was decided"):
        PerpSim(noise(), rules=PerpRules(lag=0))
