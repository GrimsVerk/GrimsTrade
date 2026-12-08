"""Discrete or continuous from the rule's code path (CoS ruling 2026-12-08 22:32 UTC, (c)).

`grimstrade.rulekind.classify` reads a decide function's code; `strategies.kinds` derives the
private-mode classes from it. A continuous rule can never be registered as discrete: there is no
list to put it on, and every way a price can reach a weight makes the book continuous.
"""

import math
from collections.abc import Callable

import pytest

from grimstrade import publish, rulekind
from grimstrade.data import History
from grimstrade.signals import daily_returns, realized_vol, trailing_return
from grimstrade.strategies import CONTINUOUS, DISCRETE, LIVE, kinds, presets

Weights = dict[str, float]


def test_the_live_books_classes_come_from_their_code() -> None:
    assert {
        "buy_hold_btc", "buy_hold_spy", "sixty_forty", "equal_weight", "xs_momentum",
        "crypto_mean_reversion", "preset_middle",
    } == DISCRETE  # fmt: skip
    assert {"ts_momentum", "vol_target_spy", "risk_parity", "preset_careful",
            "own_vol_70"} == CONTINUOUS  # fmt: skip
    # One closure, two books: the Careful preset's swing cap is a branch on a closure constant
    # that the Middle preset (cap None) never takes.
    assert rulekind.classify(presets.middle) == rulekind.DISCRETE
    assert rulekind.classify(presets.careful) == rulekind.CONTINUOUS


# Continuous rules written in ways a hand list or a runtime check could miss.


def capped_vol(history: History) -> tuple[Weights, str]:
    """vol_target's shape: at its cap of 1 it would publish `SPY 1/1` (inverting review, #5)."""
    vol = realized_vol(daily_returns(history["SPY"][-22:]), 252)
    return {"SPY": min(1.0, 0.10 / vol) if vol else 1.0}, "capped"


def rounded_vol(history: History) -> tuple[Weights, str]:
    vol = realized_vol(daily_returns(history["SPY"]), 252) or 0.2
    return {"SPY": round(0.1 / vol, 1)}, "a rounded continuous weight is still continuous"


def via_string(history: History) -> tuple[Weights, str]:
    r = trailing_return(history["SPY"], 365) or 0.0
    return {"SPY": float(f"{abs(r):.2f}") % 1}, "through a string"


def via_or(history: History) -> tuple[Weights, str]:
    level = history["SPY"][-1].close / 1000 or 0.5
    return {"SPY": min(level, 1.0)}, "through `or`"


def via_container(history: History) -> tuple[Weights, str]:
    scale: dict[str, float] = {}
    for bars in history.values():
        scale.setdefault("x", bars[-1].close)
    weights: Weights = {}
    weights.update({"SPY": 1 / scale["x"]})
    return weights, "through a dict"


def via_augmented(history: History) -> tuple[Weights, str]:
    w = 0.5
    for b in history["SPY"][-5:]:
        w *= 1 + b.close / 1e6
    return {"SPY": min(w, 1.0)}, "through *="


def via_sum(history: History) -> tuple[Weights, str]:
    n = sum(1 for b in history["SPY"] if b.close > 100) / max(len(history["SPY"]), 1)
    return {"SPY": n}, "a share of days is a price-driven fraction"


def nested(history: History) -> tuple[Weights, str]:
    def helper() -> float:
        return 0.5

    return {"SPY": helper()}, "a nested function is not followed"


def via_walrus(history: History) -> tuple[Weights, str]:
    if (v := history["SPY"][-1].close) > 0:
        return {"SPY": 1 / math.sqrt(v)}, "walrus"
    return {}, "cash"


def len_of_filtered(history: History) -> tuple[Weights, str]:
    bars = history["SPY"]
    up = [b for b in bars if b.close > bars[0].close]
    return {"SPY": len(up) / max(len(bars), 1)}, "the size of a price-filtered list"


def counter_under_test(history: History) -> tuple[Weights, str]:
    n = 0
    for b in history["SPY"][-100:]:
        if b.close > b.open:
            n += 1
    return {"SPY": n / 100}, "a counter grown under a price test"


CONTINUOUS_RULES: list[Callable[[History], tuple[Weights, str]]] = [
    capped_vol, rounded_vol, via_string, via_or, via_container, via_augmented, via_sum, nested,
    via_walrus, len_of_filtered, counter_under_test,
]  # fmt: skip


def test_every_way_a_price_reaches_a_weight_is_continuous() -> None:
    for rule in CONTINUOUS_RULES:
        assert rulekind.classify(rule) == rulekind.CONTINUOUS, rule.__name__


# Discrete rules: prices only through comparisons, weights from constants and counts.


def trend_in_out(history: History) -> tuple[Weights, str]:
    held = [s for s, bars in sorted(history.items()) if bars]
    weights: Weights = {}
    for s in held:
        r = trailing_return(history[s], 365)
        if r is not None and r > 0:
            weights[s] = 1 / len(held)
    return weights, "in or out"


def pick_best(history: History) -> tuple[Weights, str]:
    rets = {s: b[-1].close / b[0].close for s, b in history.items() if b}
    best = sorted(rets, key=lambda s: -rets[s])[:2]
    return {s: 1 / len(best) for s in best}, "the two best, half each"


def half_or_full(history: History) -> tuple[Weights, str]:
    calm = (realized_vol(daily_returns(history["SPY"]), 252) or 1.0) < 0.15
    return {"SPY": 1.0 if calm else 0.5}, "a level chosen by a comparison"


def test_comparison_only_rules_are_discrete() -> None:
    for rule in (trend_in_out, pick_best, half_or_full):
        assert rulekind.classify(rule) == rulekind.DISCRETE, rule.__name__


def test_a_continuous_book_can_never_be_registered_as_discrete() -> None:
    """Adding a continuous rule to the live set puts it among the continuous books whatever its
    name; the weights it would return are refused as a label too (belt and braces)."""
    for rule in CONTINUOUS_RULES:
        live = {**LIVE, "buy_hold_spy_v2": rule}  # a name that looks like a yardstick
        discrete, continuous = kinds(live)
        assert "buy_hold_spy_v2" in continuous and "buy_hold_spy_v2" not in discrete
    assert kinds(LIVE) == (DISCRETE, CONTINUOUS)


def test_unreadable_code_is_continuous() -> None:
    assert rulekind.classify(len) == rulekind.CONTINUOUS  # a builtin: no source
    assert rulekind.classify(lambda h: ({"SPY": 1.0}, "x")) == rulekind.CONTINUOUS


def test_a_discrete_books_label_is_a_small_fraction() -> None:
    assert publish.state_label({"SPY": 1 / 3, "TLT": 1 / 3}) == "SPY 1/3, TLT 1/3"


# Inverting review 2 (research/private-publish-3.md, finding 5): rules whose weights are many
# levels chosen by many price comparisons. Each comparison is clean on its own, so the analysis
# calls them discrete, yet the label publishes a 20-day return to a sixth of a point. Strict
# xfail: the gap is documented here until the label constraints are in the LP or the number of
# comparisons is bounded; whoever closes it removes the mark.


def ladder(history: History) -> tuple[Weights, str]:
    closes = [b.close for b in history["SPY"]]
    r = closes[-1] / closes[-21] - 1
    k = 0
    for i in range(1, 120):
        if r > (i - 60) / 600:
            k = i
    return {"SPY": k / 120}, "a ladder of thresholds"


def bisection(history: History) -> tuple[Weights, str]:
    closes = [b.close for b in history["SPY"]]
    r = closes[-1] / closes[-21] - 1
    lo, hi = 0, 120
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if r > (mid - 60) / 600:
            lo = mid
        else:
            hi = mid
    return {"SPY": lo / 120}, "a bisection"


def list_of_tests(history: History) -> tuple[Weights, str]:
    closes = [b.close for b in history["SPY"]]
    r = closes[-1] / closes[-21] - 1
    ok = [r > (i - 60) / 600 for i in range(121)]
    return {"SPY": ok.index(False) / 120 if False in ok else 1.0}, "the first failing test"


@pytest.mark.xfail(strict=True, reason="many clean comparisons make a fine level (finding 5)")
@pytest.mark.parametrize("rule", [ladder, bisection, list_of_tests])
def test_many_comparisons_are_continuous(rule: Callable[[History], tuple[Weights, str]]) -> None:
    assert publish.state_label({"SPY": 37 / 120}) == "SPY 37/120"  # such a level is a label
    assert rulekind.classify(rule) == rulekind.CONTINUOUS
