"""A simulated perpetual-futures account: longs and shorts, funding payments, realistic fills.

Stands beside `gym.py` and shares no code with it: the live books never import this module, and
it never touches the ledger. Pretend money only.

Rules, for bars 0..T-1 of N contracts:

- A decision made at the close of bar k sees bars up to k. Its orders fill at the close of bar
  k + `lag` (default 1: one full bar later).
- A buy fills above the traded price and a sell below it, by half the spread plus an impact term
  `impact * vol * sqrt(order value / daily volume)`. The fee is a share of the traded value.
- Funding falls due at the end of a bar on the position held into that moment: a long pays
  `value * rate`, a short receives it (the reverse when the rate is negative). An order that
  fills at that same close neither pays nor receives it.
- A contract without a price for `delist_after` bars is settled at its last price with the usual
  cost; an order for a contract that does not trade in the fill bar is dropped, not delayed.
- Targets are made market-neutral (sum zero) unless `neutral=False`, and scaled down to
  `max_gross` times equity. A trade below `band` times equity or `min_order` USD is skipped,
  except a full exit.
- If equity falls below `maintenance` times the value held, everything is closed and the account
  stays in cash (`liquidated`).

Needs numpy (the optional `rl` dependency group); `PerpEnv` also needs gymnasium.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any

import gymnasium
import numpy as np
from gymnasium import spaces
from numpy.typing import NDArray

Floats = NDArray[np.floating[Any]]


@dataclass(frozen=True)
class PerpMarket:
    """Bars x contracts. `price` is the close (NaN where the contract did not trade)."""

    price: Floats
    funding: Floats  # rate falling due at the end of the bar (0 where none)
    half_spread: Floats  # share of price
    volume: Floats  # typical USD traded per day, known at the bar's close
    vol: Floats  # typical daily move, share of price, known at the bar's close

    def __post_init__(self) -> None:
        shape = self.price.shape
        for name in ("funding", "half_spread", "volume", "vol"):
            if getattr(self, name).shape != shape:
                raise ValueError(f"{name} has shape {getattr(self, name).shape}, want {shape}")


@dataclass(frozen=True)
class PerpCosts:
    fee: float = 0.0005  # taker fee, share of traded value
    impact: float = 0.1  # times daily move times sqrt(share of daily volume)


@dataclass(frozen=True)
class PerpRules:
    lag: int = 1
    band: float = 0.0
    min_order: float = 5.0
    max_gross: float = 1.0
    neutral: bool = True
    delist_after: int = 72
    maintenance: float = 0.05


@dataclass
class PerpAccount:
    """The account between bars. Equity = `cash` + units at the last traded prices."""

    cash: float
    units: Floats
    last: Floats  # last traded price seen, NaN before the first
    stale: NDArray[np.int64]  # bars since the contract last traded
    liquidated: bool = False

    def equity(self) -> float:
        return self.cash + float((self.units * np.nan_to_num(self.last)).sum())


@dataclass
class PerpResult:
    equity: Floats  # at each bar's close, after everything that happened in it
    price_pnl: Floats  # USD per bar
    funding_pnl: Floats
    costs: Floats  # fees, spread and impact, USD per bar (positive = paid)
    traded: Floats  # USD per bar
    gross: Floats  # value held / equity after the bar
    net: Floats
    liquidated: bool
    account: PerpAccount = field(repr=False)


def project(target: Floats, rules: PerpRules, tradable: NDArray[np.bool_] | None = None) -> Floats:
    """Target weights made finite, neutral over the contracts held and within the gross limit."""
    w = np.nan_to_num(np.asarray(target, dtype=float), nan=0.0, posinf=0.0, neginf=0.0)
    if tradable is not None:
        w = np.where(tradable, w, 0.0)
    if rules.neutral:
        longs, shorts = w[w > 0].sum(), -w[w < 0].sum()
        if longs <= 0 or shorts <= 0:
            return np.zeros_like(w)
        side = min(longs, shorts)  # scale the larger side down, so no contract changes sign
        w = np.where(w > 0, w * side / longs, w * side / shorts)
    gross = float(np.abs(w).sum())
    out: Floats = w * (rules.max_gross / gross) if gross > rules.max_gross else w
    return out


class PerpSim:
    """Steps an account over a market, one bar at a time."""

    def __init__(
        self,
        market: PerpMarket,
        cash: float = 10_000.0,
        costs: PerpCosts | None = None,
        rules: PerpRules | None = None,
        start: int = 0,
    ) -> None:
        self.m = market
        self.costs = costs or PerpCosts()
        self.rules = rules or PerpRules()
        if self.rules.lag < 1:
            raise ValueError("an order cannot fill at the close it was decided on")
        n = market.price.shape[1]
        self.k = start  # the last closed bar
        p = np.asarray(market.price[start], dtype=float)
        self.account = PerpAccount(
            cash, np.zeros(n), p.copy(), np.where(np.isfinite(p), 0, 1).astype(np.int64)
        )
        self.pending: list[tuple[int, Floats]] = []

    def order(self, target: Floats) -> None:
        """Decide now (at the close of bar k). A newer order due at the same bar replaces it."""
        due = self.k + self.rules.lag
        self.pending = [(d, w) for d, w in self.pending if d < due]
        self.pending.append((due, np.array(target, dtype=float)))

    def _trade(self, delta: Floats, price: Floats, k: int) -> tuple[float, float]:
        """Trade `delta` units at bar k's close. Returns (USD traded, cost)."""
        a, m = self.account, self.m
        value = np.abs(delta * price)
        share = value / np.maximum(np.nan_to_num(np.asarray(m.volume[k], dtype=float)), 1.0)
        slip = np.nan_to_num(np.asarray(m.half_spread[k], dtype=float)) + (
            self.costs.impact * np.nan_to_num(np.asarray(m.vol[k], dtype=float)) * np.sqrt(share)
        )
        cost = float((value * (slip + self.costs.fee)).sum())
        a.cash -= float((delta * price).sum()) + cost
        a.units = a.units + delta
        return float(value.sum()), cost

    def step(self) -> tuple[float, float, float, float]:
        """Move to the next bar's close. Returns USD (price result, funding, cost, traded)."""
        self.k += 1
        k, a, r = self.k, self.account, self.rules
        p = np.asarray(self.m.price[k], dtype=float)
        live = np.isfinite(p)
        old = np.nan_to_num(a.last)
        a.last = np.where(live, p, a.last)
        a.stale = np.where(live, 0, a.stale + 1)
        mark = np.nan_to_num(a.last)
        price_pnl = float((a.units * (mark - old)).sum())
        rate = np.nan_to_num(np.asarray(self.m.funding[k], dtype=float))
        funding = -float((a.units * mark * rate).sum())
        a.cash += funding
        traded = cost = 0.0

        gone = (a.stale >= r.delist_after) & (a.units != 0)
        if gone.any():
            traded, cost = self._trade(np.where(gone, -a.units, 0.0), mark, k)
        due = [w for d, w in self.pending if d == k]
        self.pending = [(d, w) for d, w in self.pending if d > k]
        if due and not a.liquidated:
            eq = a.equity()
            want = project(due[-1], r, live)
            goal = np.divide(want * eq, mark, out=np.zeros_like(mark), where=mark > 0)
            delta = np.where(live, goal - a.units, 0.0)
            small = np.abs(delta * mark) < max(r.band * eq, r.min_order)
            delta = np.where(small & (goal != 0), 0.0, delta)
            v, c = self._trade(delta, mark, k)
            traded, cost = traded + v, cost + c
        held = float(np.abs(a.units * mark).sum())
        if held > 0 and a.equity() < r.maintenance * held:
            v, c = self._trade(-a.units, mark, k)
            traded, cost = traded + v, cost + c
            a.liquidated = True
        return price_pnl, funding, cost, traded

    def exposure(self) -> tuple[float, float]:
        """(value held, long minus short), each as a share of equity."""
        v = self.account.units * np.nan_to_num(self.account.last)
        eq = self.account.equity()
        return (float(np.abs(v).sum()) / eq, float(v.sum()) / eq) if eq > 0 else (0.0, 0.0)

    def weights(self) -> Floats:
        eq = self.account.equity()
        v = self.account.units * np.nan_to_num(self.account.last)
        return v / eq if eq > 0 else np.zeros_like(v)


def simulate(
    market: PerpMarket,
    decisions: Sequence[tuple[int, Floats]],
    cash: float = 10_000.0,
    costs: PerpCosts | None = None,
    rules: PerpRules | None = None,
    start: int | None = None,
    end: int | None = None,
) -> PerpResult:
    """Replay `decisions` (bar index, target weights), oldest first, over the market."""
    if any(b[0] <= a[0] for a, b in zip(decisions, decisions[1:], strict=False)):
        raise ValueError("decisions must be in time order, one per bar")
    first = decisions[0][0] if start is None else start
    last = market.price.shape[0] - 1 if end is None else end
    sim = PerpSim(market, cash, costs, rules, first)
    rows = np.zeros((last - first, 7))
    i = 0
    for k in range(first, last):
        while i < len(decisions) and decisions[i][0] < k:
            i += 1
        if i < len(decisions) and decisions[i][0] == k:
            sim.order(decisions[i][1])
        rows[k - first, :4] = sim.step()
        rows[k - first, 4] = sim.account.equity()
        rows[k - first, 5:] = sim.exposure()
    return PerpResult(
        equity=rows[:, 4],
        price_pnl=rows[:, 0],
        funding_pnl=rows[:, 1],
        costs=rows[:, 2],
        traded=rows[:, 3],
        gross=rows[:, 5],
        net=rows[:, 6],
        liquidated=sim.account.liquidated,
        account=sim.account,
    )


class PerpEnv(gymnasium.Env[NDArray[np.float32], NDArray[np.float32]]):
    """The simulator as a Gymnasium environment: one step is one decision period.

    Action: a score per contract, made neutral and scaled to `rules.max_gross` by `project`.
    Observation: `features(k)` (from bars up to k only; the caller's duty, and `peek_test` checks
    it), then the weight held in each contract. Reward: log growth of equity after all costs.
    """

    def __init__(
        self,
        market: PerpMarket,
        features: Callable[[int], Floats],
        start: int,
        end: int,
        every: int = 24,
        costs: PerpCosts | None = None,
        rules: PerpRules | None = None,
    ) -> None:
        self.market, self.features = market, features
        self.start, self.end, self.every = start, end, every
        self.costs, self.rules = costs, rules
        n = market.price.shape[1]
        size = int(np.asarray(features(start)).size) + n
        self.observation_space = spaces.Box(-np.inf, np.inf, (size,), np.float32)
        self.action_space = spaces.Box(-1.0, 1.0, (n,), np.float32)
        self.sim = PerpSim(market, costs=costs, rules=rules, start=start)

    def _obs(self) -> NDArray[np.float32]:
        f = np.asarray(self.features(self.sim.k), dtype=np.float32).ravel()
        return np.concatenate([f, self.sim.weights().astype(np.float32)])

    def reset(
        self, *, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> tuple[NDArray[np.float32], dict[str, Any]]:
        super().reset(seed=seed)
        self.sim = PerpSim(self.market, costs=self.costs, rules=self.rules, start=self.start)
        return self._obs(), {}

    def step(
        self, action: NDArray[np.float32]
    ) -> tuple[NDArray[np.float32], float, bool, bool, dict[str, Any]]:
        before = self.sim.account.equity()
        self.sim.order(np.asarray(action, dtype=float))
        out = np.zeros(4)
        for _ in range(min(self.every, self.end - self.sim.k)):
            out += self.sim.step()
        after = self.sim.account.equity()
        dead = after <= 0 or self.sim.account.liquidated
        reward = float(np.log(after / before)) if after > 0 else -10.0
        info = dict(zip(("price", "funding", "cost", "traded"), out.tolist(), strict=True))
        return self._obs(), reward, dead, self.sim.k >= self.end, info


def peek_test(
    build: Callable[[PerpMarket], Floats], market: PerpMarket, k: int, seed: int = 0
) -> float:
    """Largest change in rows 0..k of `build(market)` when every bar after k is scrambled.

    0 means the output at k uses nothing from the future."""
    rng = np.random.default_rng(seed)

    def scramble(x: Floats) -> Floats:
        y = np.array(x, dtype=float)
        tail = y[k + 1 :]
        y[k + 1 :] = tail[rng.permutation(len(tail))] * rng.uniform(0.2, 5.0, tail.shape)
        return y

    names = ("price", "funding", "half_spread", "volume", "vol")
    fake = PerpMarket(*(scramble(getattr(market, f)) for f in names))
    a, b = np.asarray(build(market))[: k + 1], np.asarray(build(fake))[: k + 1]
    both = np.isfinite(a) & np.isfinite(b)
    if (np.isfinite(a) != np.isfinite(b)).any():
        return float("inf")
    return float(np.abs(a - b)[both].max(initial=0.0))
