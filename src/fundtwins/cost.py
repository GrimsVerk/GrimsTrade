"""What the cheaper copy saves, and what the switch costs. General arithmetic, not advice."""

from __future__ import annotations

import math


def yearly_saving(amount: float, fee: float, twin_fee: float) -> float:
    """Dollars a year for ``amount`` invested; fees are fractions (0.0009 is 0.09%)."""
    return amount * (fee - twin_fee)


def tax_now(amount: float, gain_share: float, rate: float) -> float:
    """Tax due when selling ``amount`` of which ``gain_share`` is unrealised gain."""
    return amount * gain_share * rate


def round_trip(amount: float, spread: float, twin_spread: float) -> float:
    """Half the spread to sell the old fund and half to buy the new one."""
    return amount * (spread + twin_spread) / 2


def break_even_years(
    gap: float,
    gain_share: float,
    rate: float,
    trade: float,
    growth: float = 0.05,
    later_rate: float | None = None,
    limit: int = 100,
) -> float | None:
    """Years until switching leaves you richer than staying, after tax on both sides.

    ``later_rate`` is the rate paid on the final sale: equal to ``rate`` when you will sell one
    day (then today's tax is only paid earlier), 0 when you never will (then it is a pure cost).
    ``growth`` is the yearly growth before the saving. None: not within ``limit`` years.
    """
    if gap <= 0:
        return None
    later = rate if later_rate is None else later_rate
    basis = 1 - gain_share
    start = 1 - gain_share * rate - trade

    def ahead(t: float) -> float:
        stay: float = (1 + growth) ** t
        move: float = start * (1 + growth + gap) ** t
        after_move = move - later * max(0.0, move - start)
        after_stay = stay - later * max(0.0, stay - basis)
        return float(after_move - after_stay)

    if ahead(0) >= 0 and ahead(0.01) >= 0:
        return 0.0
    if ahead(limit) < 0:
        return None
    lo, hi = 0.0, float(limit)
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if ahead(mid) >= 0 else (mid, hi)
    return hi


def tick_spread(price: float, tick: float = 0.01) -> float:
    """The smallest spread the exchange allows, as a share of the price: a floor, not a quote."""
    if not price > 0 or not math.isfinite(price):
        raise ValueError("price must be positive")
    return tick / price
