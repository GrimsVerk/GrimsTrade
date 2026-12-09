"""Strategies: one file each, one function `decide(history) -> (target weights, reason)`.

`history` holds only bars closed before the decision. Weights are shares of equity, >= 0, sum <= 1;
the rest is cash. Add a strategy: new file, add it to LIVE and NOTES (the runner registers the try
in `ledger/tries.jsonl` on its next run; see AGENTS.md).
"""

from collections.abc import Mapping

from grimstrade import rulekind
from grimstrade.gym import Strategy
from grimstrade.strategies import (
    buy_hold_btc,
    buy_hold_spy,
    crypto_mean_reversion,
    equal_weight,
    own_vol,
    presets,
    risk_parity,
    sixty_forty,
    ts_momentum,
    vol_target,
    xs_momentum,
)

# name -> strategy. Names are permanent: they key the ledger.
LIVE: dict[str, Strategy] = {
    "buy_hold_btc": buy_hold_btc.decide,
    "buy_hold_spy": buy_hold_spy.decide,
    "sixty_forty": sixty_forty.decide,
    "equal_weight": equal_weight.decide,
    "ts_momentum": ts_momentum.decide,
    "xs_momentum": xs_momentum.decide,
    "vol_target_spy": vol_target.decide,
    "risk_parity": risk_parity.decide,
    "crypto_mean_reversion": crypto_mean_reversion.decide,
    "preset_careful": presets.careful,
    "preset_middle": presets.middle,
    "own_vol_70": own_vol.decide,
}

# Private mode (docs/data-sources.md, "Private-mode publishing"; CoS rulings 2026-12-08): a book
# that reads or holds an instrument priced by P2 publishes its commitment only, whatever its rule
# (`grimstrade.pricesource`, measured from what its code touches; ruling 23:50 UTC). For a
# coin-only book, what it publishes per day depends on its rule. DISCRETE: the weights take a
# few fixed levels chosen by comparisons (in / out, a set of picks); the line carries the label.
# CONTINUOUS: the weights move with the prices themselves (volatility scaling, inverse-vol,
# a share re-solved from realized swings); the public line carries no weight, state or reason,
# only the commitment. Not a hand-kept list (ruling 22:32 UTC, (c)): `rulekind.classify` reads
# each decide function's code and calls a book discrete only if nothing derived from the prices
# can reach its weights; anything it cannot follow is continuous.


def kinds(live: Mapping[str, Strategy]) -> tuple[frozenset[str], frozenset[str]]:
    """(discrete, continuous) book names of `live`, each read from the book's own code."""
    discrete = frozenset(n for n, f in live.items() if rulekind.classify(f) == rulekind.DISCRETE)
    return discrete, frozenset(live) - discrete


DISCRETE, CONTINUOUS = kinds(LIVE)

# The yardsticks every other strategy must beat after costs.
BENCHMARKS = ("buy_hold_btc", "buy_hold_spy", "sixty_forty", "equal_weight")

# name -> note for its line in ledger/tries.jsonl (written once, the first time it runs).
NOTES: dict[str, str] = {
    **{name: "benchmark (M0)" for name in BENCHMARKS},
    "ts_momentum": "M1 classic: time-series momentum, Moskowitz/Ooi/Pedersen 2012, paper params",
    "xs_momentum": "M1 classic: cross-sectional momentum 6/6, Jegadeesh/Titman 1993, top third",
    "vol_target_spy": "M1 classic: SPY vol targeting 10%, 1-month vol, Harvey et al. 2018",
    "risk_parity": "M1 classic: inverse-vol risk parity, 3y vol, Asness/Frazzini/Pedersen 2012",
    "crypto_mean_reversion": "M1 classic: BTC/ETH RSI(2)<10 above 200d SMA, exit >5d SMA, Connors",
    "preset_careful": "risk preset Careful (risk map, run 3): trend + 20% vol cap, 5% per coin",
    "preset_middle": "risk preset Middle (risk map, run 3): trend rule, 10% per coin",
    "own_vol_70": "own-vol target 70% (owner C2): tsmom12 x min(1, k / its own 52-week vol), k "
    "re-solved monthly from known vols for a 70% mean share, no look-ahead (risk-menu-3, #110)",
}
