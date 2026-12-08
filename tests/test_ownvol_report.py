"""`own_vol_70` in the reports: its fixed-70% stretch (no sigma yet) is labelled and shown apart,
and its record counts from its first decision with an active sigma (DECISIONS 2026-12-07)."""

from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from grimstrade import gym, ledger, report, weekly
from grimstrade.data import Bar, History

D0 = date(2026, 11, 1)
START = 14  # day index of the first decision with a sigma: 2026-11-15, mid-month
FIXED = "own-vol 70%: share 70% (no sigma yet) of tsmom12; BTC 70%"
ACTIVE = "own-vol 70%: share 64% (sigma 18.0%, k 0.1150) of tsmom12; BTC 64%"


def at(i: int) -> datetime:
    return datetime.combine(D0 + timedelta(days=i), datetime.min.time(), tzinfo=UTC).replace(
        hour=3, minute=40
    )


def write(root: Path, strategy: str, i: int, weights: dict[str, float], reason: str) -> None:
    seen = {"BTC": [Bar(D0 + timedelta(days=i - 1), 1, 1, 1, 1, 1)]}
    ledger.write_decision(root, at(i), strategy, weights, seen, reason)


def setup(root: Path, active_from: int | None = START, days: int = 50) -> History:
    """BTC doubles over the first two weeks (the fixed stretch), then drifts 0.1% a day."""
    prices = [100.0 * 2 ** (i / 13) for i in range(14)]
    prices += [prices[-1] * 1.001**k for k in range(1, days - 13)]
    history = {"BTC": [Bar(D0 + timedelta(days=i), p, p, p, p, 1) for i, p in enumerate(prices)]}
    write(root, "buy_hold_btc", 0, {"BTC": 1.0}, "hold")
    write(root, "buy_hold_spy", 0, {"SPY": 1.0}, "hold")
    for i in range(days):
        active = active_from is not None and i >= active_from
        w = 0.64 if active else 0.70
        write(root, "own_vol_70", i, {"BTC": w}, ACTIVE if active else FIXED)
    return history


def test_the_record_starts_at_the_first_decision_with_a_sigma(tmp_path: Path) -> None:
    setup(tmp_path)
    assert report.rule_starts(ledger.in_force(tmp_path)[0]) == {"own_vol_70": at(START)}


def test_no_start_while_every_decision_is_fixed(tmp_path: Path) -> None:
    setup(tmp_path, active_from=None)
    assert report.rule_starts(ledger.in_force(tmp_path)[0]) == {"own_vol_70": None}


def test_a_mid_month_start_splits_the_book_in_two(tmp_path: Path) -> None:
    history = setup(tmp_path)
    res = report.book_results(tmp_path, history)
    fixed, book = res["own_vol_70 (fixed 70%)"], res["own_vol_70"]
    # The fixed stretch ends the day before the start; the record begins on the start's day
    # with fresh cash. No day is in both.
    assert fixed.equity[-1][0] == D0 + timedelta(days=START - 1)
    assert book.equity[0][0] == D0 + timedelta(days=START)
    assert book.start_cash == gym.START_CASH
    # The fixed stretch's doubling is not in the record: the record only drifted 0.1% a day.
    assert report.score("f", fixed).total_return > 0.5
    assert 0 < report.score("b", book).total_return < 0.05
    # The full book (state, reconcile) is untouched.
    assert "own_vol_70" in report.live_results(tmp_path, history)
    assert "own_vol_70 (fixed 70%)" not in report.live_results(tmp_path, history)


def test_the_fixed_stretch_equals_the_full_book_up_to_the_start(tmp_path: Path) -> None:
    history = setup(tmp_path)
    full = report.live_results(tmp_path, history)["own_vol_70"]
    fixed = report.book_results(tmp_path, history)["own_vol_70 (fixed 70%)"]
    assert fixed.equity == full.equity[: len(fixed.equity)]


def test_before_any_sigma_only_the_fixed_row_exists(tmp_path: Path) -> None:
    history = setup(tmp_path, active_from=None)
    res = report.book_results(tmp_path, history)
    assert "own_vol_70" not in res
    assert (
        res["own_vol_70 (fixed 70%)"].equity
        == report.live_results(tmp_path, history)["own_vol_70"].equity
    )


def test_the_fixed_row_is_not_deflated_and_not_in_the_spread(tmp_path: Path) -> None:
    history = setup(tmp_path)
    trials = report.Trials(20)
    scores = {s.name: s for s in report.live_scores(tmp_path, history, trials)}
    assert scores["own_vol_70 (fixed 70%)"].dsr is None
    assert scores["own_vol_70"].days == 50 - START
    # Deflating without the fixed row gives the same numbers: it is not in the spread.
    rest = [report.score(n, r) for n, r in report.book_results(tmp_path, history).items()]
    alone = report.deflate([s for s in rest if not report.is_fixed(s.name)], trials)
    assert {s.name: s.dsr for s in alone} == {
        n: s.dsr for n, s in scores.items() if not report.is_fixed(n)
    }


def test_the_scoreboard_labels_the_fixed_stretch(tmp_path: Path) -> None:
    history = setup(tmp_path)
    text = report.render(tmp_path, history, tmp_path)
    fixed = next(x for x in text.splitlines() if x.startswith("| own_vol_70 (fixed 70%) |"))
    book = next(x for x in text.splitlines() if x.startswith("| own_vol_70 |"))
    assert "| - |" in fixed  # not judged against the yardsticks
    assert f"| {D0 + timedelta(days=START)} | {50 - START} |" in book
    assert "of 2 |" in book
    assert f"from {D0 + timedelta(days=START)}, its first decision with an active sigma" in text
    assert f"({D0} to {D0 + timedelta(days=START - 1)})" in text


def test_the_scoreboard_says_the_record_has_not_started(tmp_path: Path) -> None:
    history = setup(tmp_path, active_from=None)
    text = report.render(tmp_path, history, tmp_path)
    assert "| own_vol_70 (fixed 70%) |" in text
    assert not any(x.startswith("| own_vol_70 |") for x in text.splitlines())
    assert "has not started" in text and '"own_vol_70" holds a fixed 70%' in text


def test_the_yardsticks_restart_at_the_rule_start(tmp_path: Path) -> None:
    history = setup(tmp_path)
    scores = report.live_scores(tmp_path, history, report.Trials(20))
    beaten = report.yardsticks_beaten(tmp_path, history, scores)
    # Holding BTC from the start (the record's start, not the book's first decision) gains
    # 0.1% a day at full size; the book holds 64%: behind BTC, ahead of flat SPY.
    assert beaten["own_vol_70"] == (1, 2)
    assert "own_vol_70 (fixed 70%)" not in beaten


def test_the_weekly_summary_lists_the_fixed_stretch_apart(tmp_path: Path) -> None:
    history = setup(tmp_path, active_from=None)
    text = weekly.render(tmp_path, history, tmp_path)
    row = next(x for x in text.splitlines() if x.startswith("| Trend at a fixed 70%"))
    assert "not judged: fixed 70%, not the rule" in row
    assert "Trend, sized by its own swings" in text  # the note names the book
    # The fixed stretch is not one of the strategies judged.
    assert "**In short:** 0 of 0 strategies" in text


@pytest.mark.parametrize("reason", ["warm-up", "no sigma yet", "no sigma yet, share kept"])
def test_warm_up_reasons_are_fixed(reason: str) -> None:
    assert not report.WARM_UP["own_vol_70"][1](f"own-vol 70%: share 70% ({reason}) of tsmom12")


def test_an_active_reason_with_a_kept_share_counts(tmp_path: Path) -> None:
    assert report.WARM_UP["own_vol_70"][1]("share 61% (sigma 0.0%, k 0.1, share kept)")


def test_the_backtest_labels_a_replay_that_never_had_a_sigma() -> None:
    # A month of bars: the replay never gets a sigma (it needs a year plus 52 weeks).
    days = [date(2026, 1, 1) + timedelta(days=i) for i in range(40)]
    history = {
        s: [Bar(d, 100.0, 100.0, 100.0, 100.0, 1) for d in days]
        for s in ("BTC", "ETH", "SPY", "QQQ", "GLD", "TLT")
    }
    assert report.still_fixed(history) == {"own_vol_70"}
    names = {s.name for s in report.backtest_scores(history, report.Trials(20))}
    assert "own_vol_70 (fixed 70%)" in names and "own_vol_70" not in names
