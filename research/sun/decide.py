"""From a forecast with a range to what to sell and when to switch off. Advice only: nothing here can place an order.

Prices are euro per MWh. `support` is what the park still earns on top of the market price for each
MWh it makes (a subsidy or certificate; 0 when a negative-price rule stops it).
"""

import numpy as np


def sell(levels, values, short_cost=1.0, long_cost=1.0, limit=None):
    """How much to sell for one quarter hour.

    levels, values: the forecast range, for example 0.05..0.95 and the output at each level.
    short_cost: expected euro lost per MWh sold but not made; long_cost: per MWh made but not sold.
    Equal costs give the middle of the range. If falling short costs three times as much, this sells
    what the park beats three times out of four.
    """
    if short_cost < 0 or long_cost < 0 or short_cost + long_cost == 0:
        raise ValueError("costs must be zero or more, and not both zero")
    v = np.maximum.accumulate(np.asarray(values, float))
    q = float(np.interp(long_cost / (short_cost + long_cost), levels, v))
    return max(0.0, q if limit is None else min(q, limit))


def day_ahead_offer(levels, values, short_cost=1.0, long_cost=1.0, support=0.0, limit=None):
    """Volume and lowest acceptable price. Below that price the park earns more by standing still."""
    return dict(volume=sell(levels, values, short_cost, long_cost, limit), lowest_price=-support)


def run_or_stop(imbalance_price, support=0.0, sold=0.0, can_make=0.0, surplus_price=None):
    """What to do now. imbalance_price: what a missing MWh costs; surplus_price: what an extra MWh
    earns (the same number unless the grid operator uses two prices in one quarter hour).

    'run' at full output, 'hold' output down to what was sold, or 'stop' and buy back what was sold.
    """
    up = imbalance_price if surplus_price is None else surplus_price
    if imbalance_price + support < 0:
        return dict(action="stop", output=0.0)
    if up + support < 0 and can_make > sold:
        return dict(action="hold", output=sold)
    return dict(action="run", output=can_make)


def money(sold, made, day_ahead_price, short_price, surplus_price, support=0.0):
    """Euro for one quarter hour with sold and made in MWh."""
    d = made - sold
    return (
        sold * day_ahead_price + (d * surplus_price if d > 0 else d * short_price) + made * support
    )
