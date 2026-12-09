"""Which price source a book reads (CoS ruling 2026-12-08 23:50 UTC, (4); private-publish-4).

In private mode a book that reads or holds a P2-priced instrument publishes commitment lines
only. The split comes from what the book's code touches (`grimstrade.pricesource`), never from a
list of books or from the rule's shape. Adversarial cases: direct and indirect reads, reads in
helper functions, walks over the keys, copies, reads from disk or from the caller's frame, a
book that peeks into the mapping's internals, and yardsticks that read nothing but hold an ETF.
Offline, synthetic bars only.
"""

import ast
import gc
import random
import sys
from collections.abc import Callable
from datetime import date, timedelta
from pathlib import Path

import pytest

from grimstrade import data, pricesource, sources
from grimstrade.data import Bar, History
from grimstrade.strategies import LIVE

Weights = dict[str, float]
Rule = Callable[[History], tuple[Weights, str]]


def history(seed: int = 5, days: int = 420) -> dict[str, list[Bar]]:
    rng = random.Random(seed)
    first = date(2025, 1, 1)
    out: dict[str, list[Bar]] = {}
    for sym, cls in data.UNIVERSE.items():
        c, bars = 100.0 + 10 * len(out), []
        for i in range(days):
            d = first + timedelta(days=i)
            if cls == data.ETF and d.weekday() >= 5:
                continue
            c *= 1 + rng.gauss(0.0004, 0.02)
            bars.append(Bar(d, c, c * 1.01, c * 0.99, c, 1000.0))
        out[sym] = bars
    return out


def dummy_daily(ticker: str, since: date, get: sources.Get) -> list[Bar]:
    raise AssertionError("never called")


P2 = pricesource.p2_symbols(
    sources.licensed_sources(dummy_daily), sources.OPEN_SOURCES, sources.DIVIDEND_TICKERS
)
H = history()


def priced(rule: Rule, h: History = H) -> bool:
    weights, _, read = pricesource.decide(rule, h, P2)
    return pricesource.p2_priced(read, weights, P2)


def test_the_p2_instruments_come_from_the_source_table() -> None:
    assert {s for s, c in data.UNIVERSE.items() if c == data.ETF} == P2
    assert not P2 & {s for s, c in data.UNIVERSE.items() if c == data.CRYPTO}
    # Public mode's table has no licensed source: nothing is P2 there.
    assert pricesource.p2_symbols(sources.SOURCES, (*sources.OPEN_SOURCES, sources.yahoo)) == (
        frozenset()
    )


def test_the_live_books_split_by_what_they_read_and_hold() -> None:
    coin = {name for name, rule in LIVE.items() if not priced(rule)}
    assert coin == {"buy_hold_btc", "crypto_mean_reversion"}
    # Every ETF yardstick is P2-priced, whether it reads prices or not.
    for name in ("buy_hold_spy", "sixty_forty", "equal_weight"):
        assert priced(LIVE[name]), name


def test_the_read_log_answers_like_the_plain_history() -> None:
    for name, rule in LIVE.items():
        weights, reason, _ = pricesource.decide(rule, H, P2)
        assert (weights, reason) == rule(H), name


# --- adversarial books: each holds only BTC, and each looks at an ETF somehow ---


def btc_if(flag: bool) -> tuple[Weights, str]:
    return ({"BTC": 1.0} if flag else {}), "btc or cash"


def direct(h: History) -> tuple[Weights, str]:
    return btc_if(h["SPY"][-1].close > h["SPY"][-20].close)


def through_get(h: History) -> tuple[Weights, str]:
    bars = h.get("QQQ", [])
    return btc_if(bool(bars) and bars[-1].close > 0)


def _spy_up(h: History) -> bool:  # a helper, as a shared signal module would have
    return trailing(h, "SPY") > 0


def trailing(h: History, sym: str) -> float:
    bars = h[sym]
    return bars[-1].close / bars[-60].close - 1


def through_helper(h: History) -> tuple[Weights, str]:
    return btc_if(_spy_up(h))


def through_lambda(h: History) -> tuple[Weights, str]:
    pick: Callable[[History], float] = lambda m: m["GLD"][-1].close  # noqa: E731
    return btc_if(pick(h) > 1)


def membership(h: History) -> tuple[Weights, str]:
    return btc_if("TLT" in h)


def walk(h: History) -> tuple[Weights, str]:
    up = [s for s, bars in h.items() if bars[-1].close > bars[0].close]
    return btc_if("BTC" in up)


def count(h: History) -> tuple[Weights, str]:
    return btc_if(len(h) > 3)


def copy(h: History) -> tuple[Weights, str]:
    return btc_if(dict(h)["SPY"][-1].close > 1)


def unpack(h: History) -> tuple[Weights, str]:
    return btc_if({**h}["SPY"][-1].close > 1)


def sort_names(h: History) -> tuple[Weights, str]:
    return btc_if(sorted(h)[0] == "BTC")


def values(h: History) -> tuple[Weights, str]:
    return btc_if(max(len(b) for b in h.values()) > 10)


def text(h: History) -> tuple[Weights, str]:
    return btc_if("SPY" in repr(h))


def frame(h: History) -> tuple[Weights, str]:
    outer = sys._getframe(1).f_locals
    return btc_if(any("SPY" in str(v)[:200] for v in outer.values()))


def gc_walk(h: History) -> tuple[Weights, str]:
    return btc_if(len(gc.get_objects()) > 0)


def peek(h: History) -> tuple[Weights, str]:
    inner = getattr(h, "_inner", h)  # the mapping's own attribute, around the log
    return btc_if(inner["SPY"][-1].close > inner["SPY"][-2].close)


def reads_disk(path: Path) -> Rule:
    def rule(h: History) -> tuple[Weights, str]:
        return btc_if(path.read_text().startswith("date"))

    return rule


def coin_only(h: History) -> tuple[Weights, str]:
    bars = h.get("BTC", [])
    return btc_if(len(bars) > 200 and bars[-1].close > bars[-200].close)


def test_every_way_of_reading_an_etf_makes_a_book_p2_priced(tmp_path: Path) -> None:
    csv = tmp_path / "SPY.csv"
    csv.write_text("date,open,high,low,close,volume\n")
    rules: list[Rule] = [direct, through_get, through_helper, through_lambda, membership, walk,
                         count, copy, unpack, sort_names, values, text, frame, gc_walk,
                         reads_disk(csv)]  # fmt: skip
    for rule in rules:
        assert priced(rule), getattr(rule, "__name__", rule)
    assert not priced(coin_only)


def test_a_book_that_peeks_around_the_log_is_caught_by_the_second_run() -> None:
    """`peek` reads the mapping's own attribute, which the log does not see; it is run again on
    a history without the P2 instruments, cannot decide the same, and so counts as P2-priced."""
    weights, _, read = pricesource.decide(peek, H, P2)
    assert read == {pricesource.DIFFERS}
    assert pricesource.p2_priced(read, weights, P2)


def test_a_yardstick_that_reads_nothing_is_p2_priced_by_what_it_holds() -> None:
    def spy(h: History) -> tuple[Weights, str]:
        return {"SPY": 1.0}, "hold SPY"

    def coins(h: History) -> tuple[Weights, str]:
        return {"BTC": 0.5, "ETH": 0.5}, "hold coins"

    _, _, read = pricesource.decide(spy, H, P2)
    assert read == frozenset() and priced(spy)
    assert not priced(coins)
    assert not pricesource.p2_priced(set(), {"SPY": 0.0, "BTC": 1.0}, P2)  # a zero weight


def test_a_branch_that_reads_an_etf_only_on_some_days_is_seen_on_those_days() -> None:
    """A read that depends on the coins: seen on the days it happens (the runner then keeps the
    book commitment-only for good; tests/test_private_publish.py checks that on a record)."""
    threshold = H["BTC"][-1].close

    def sometimes(h: History) -> tuple[Weights, str]:
        if h["BTC"][-1].close < threshold:
            return btc_if(h["SPY"][-1].close > 1)
        return btc_if(True)

    assert not priced(sometimes)
    low = {**H, "BTC": [*H["BTC"][:-1], H["BTC"][-1].__class__(H["BTC"][-1].date, 1, 1, 1, 1, 1)]}
    assert priced(sometimes, low)


def test_no_live_strategy_imports_what_holds_records_or_fetches() -> None:
    """The log sees every read through the history and the audit hook every file, socket and
    frame walk; what neither sees is module state other code filled (e.g. opened records). So
    no strategy module may import more than the bar types, the signal helpers and the gym."""
    allowed = {"grimstrade.data", "grimstrade.signals", "grimstrade.gym"}
    folder = Path(sources.__file__).parent / "strategies"
    for path in sorted(folder.glob("*.py")):
        if path.name == "__init__.py":
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("grimstrade"):
                mod = node.module or ""
                assert mod in allowed or mod.startswith("grimstrade.strategies"), (path, mod)
            elif isinstance(node, ast.Import):
                assert not any(a.name.startswith("grimstrade") for a in node.names), path


def test_the_audit_hook_is_quiet_outside_a_decision(tmp_path: Path) -> None:
    pricesource.decide(coin_only, H, P2)  # installs the hook
    (tmp_path / "x.txt").write_text("x")
    assert (tmp_path / "x.txt").read_text() == "x"
    assert pricesource._CURRENT == []


@pytest.mark.parametrize("name", sorted(LIVE))
def test_a_coin_only_decision_is_the_same_without_the_etfs(name: str) -> None:
    rule = LIVE[name]
    weights, reason, read = pricesource.decide(rule, H, P2)
    if not pricesource.p2_priced(read, weights, P2):
        assert rule({s: b for s, b in H.items() if s not in P2}) == (weights, reason)
