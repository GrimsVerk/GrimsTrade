"""The owner's weekly one-screen summary, `reports/weekly.md`, in plain language.

Who is ahead of the yardsticks after costs, and how sure we are (the deflated Sharpe in words).
Written by the daily runner on every run, so it is always current; it reads as "the week to
<latest date>". Only the forward record counts here; backtests are in `backtest.md`.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

from grimstrade import data, gym, leaklp, ledger, report
from grimstrade.data import History
from grimstrade.gym import Result
from grimstrade.strategies import BENCHMARKS

# Plain-language names for the owner. Unknown strategies show their code name.
PLAIN: dict[str, str] = {
    "buy_hold_btc": "Hold Bitcoin",
    "buy_hold_spy": "Hold the US stock market (SPY)",
    "sixty_forty": "60% stocks, 40% bonds",
    "equal_weight": "Equal parts of all six (also the Bold preset)",
    "ts_momentum": "Trend following: hold what rose over the last year",
    "xs_momentum": "Winners: hold the best risers of the last 6 months",
    "vol_target_spy": "Stocks, but less of them when markets are wild",
    "risk_parity": "Balanced risk: less of the wild assets, more of the calm",
    "crypto_mean_reversion": "Buy sharp crypto dips in an uptrend",
    "preset_careful": "Careful preset: trend, calmed when wild, 5% per coin",
    "preset_middle": "Middle preset: trend, 10% per coin",
    "own_vol_70": "Trend, sized by its own swings (aims at 70% in)",
    report.fixed_name("own_vol_70"): "Trend at a fixed 70% (own-vol not active yet)",
}


def equity_on(res: Result, d: date) -> float:
    """Equity at the end of the last day on or before `d` (the start cash before any mark)."""
    value = gym.START_CASH
    for day, e in res.equity:
        if day > d:
            break
        value = e
    return value


def change(res: Result, start: date, end: date) -> float:
    """Return from the end of `start` to the end of `end`."""
    return equity_on(res, end) / equity_on(res, start) - 1


# Real money is only discussed after this long (and beating every yardstick, 95%+ sure).
PROOF_DAYS = 182


def sureness(dsr: float | None, ahead: bool = True) -> str:
    """The deflated Sharpe in words. It says whether the risk-adjusted return beats luck, not
    whether the strategy beats the yardsticks, so "strong" needs `ahead` (beats all of them)."""
    if dsr is None:
        return "too early to tell"
    if dsr >= 0.95:
        if not ahead:
            return f"beats luck, but trails a yardstick ({dsr:.0%})"
        return f"strong evidence ({dsr:.0%})"
    if dsr >= 0.90:
        return f"promising ({dsr:.0%})"
    if dsr >= 0.50:
        return f"maybe, could be luck ({dsr:.0%})"
    return f"no sign of skill yet ({dsr:.0%})"


def verdict(days: int, proven: int, early: int) -> str:
    """The "In short" judgement. `proven` strategies beat every yardstick and luck (95%+) over at
    least PROOF_DAYS of their own record; `early` ones over less. `days`: the oldest record."""
    if days < report.MIN_DAYS_FOR_DSR:
        return f"the record is only {days} day{'s' * (days != 1)} old, far too early to judge."
    out = []
    if proven:
        out.append(f"{proven} beat every yardstick with strong evidence over 6+ months.")
    if early:
        out.append(f"{early} look{'s' * (early == 1)} strong, but under 6 months of record that "
                   "can still be the luck of the period; keep watching.")  # fmt: skip
    return " ".join(out) or "no strategy has shown real skill yet; keep watching."


def render(root: Path, history: History, repo: Path = Path(".")) -> str:
    results = report.book_results(root, history)
    marks = [r.equity[-1][0] for r in results.values() if r.equity]
    if not marks:
        return "# Weekly summary\n\nNo trading days recorded yet.\n"
    today = max(marks)
    week_ago = today - timedelta(days=7)
    trials = report.count_tries(root, repo)
    scores = {s.name: s for s in report.live_scores(root, history, trials)}
    benches = [b for b in BENCHMARKS if b in results]
    # A book's fixed stretch is listed but not judged (DECISIONS 2026-12-07).
    others = [n for n in results if n not in BENCHMARKS and not report.is_fixed(n)]
    fixed = [n for n in results if report.is_fixed(n)]

    def row(name: str) -> list[str]:
        r, s = results[name], scores[name]
        return [PLAIN.get(name, report.plain_name(name)), f"{s.equity:,.0f}",
                f"{change(r, week_ago, today):+.1%}", f"{s.total_return:+.1%}"]  # fmt: skip

    ahead_of_all = []
    lines = [
        f"# Weekly summary: the week to {today:%A %d %B %Y}",
        "",
        "Fake money on real prices. Every strategy started with 10,000 USD; all figures are "
        "after trading fees and slippage. Fund dividends are paid in as cash on the ex-dividend "
        "day; cash earns the 3-month US Treasury bill rate. A strategy only matters if it beats "
        "the yardsticks below.",
        "",
        "## Yardsticks",
        "",
        "| Yardstick | Now (USD) | This week | Since start |",
        "|---|---:|---:|---:|",
        *("| " + " | ".join(row(b)) + " |" for b in benches),
        "",
        "## Strategies",
        "",
        "| Strategy | Now (USD) | This week | Since start | Beats yardsticks* | How sure** |",
        "|---|---:|---:|---:|---|---|",
    ]
    # Against each yardstick restarted with fresh cash at the moment the strategy started: same
    # first prices, same costs. (The yardstick's own curve would hand one of the two the move
    # between the strategy's first decision and its first fills.)
    beaten = report.yardsticks_beaten(root, history, list(scores.values()))
    for name in sorted(others, key=lambda n: scores[n].total_return, reverse=True):
        s = scores[name]
        won, of = beaten.get(name, (0, 0))
        ahead = of > 0 and won == of
        if ahead:
            ahead_of_all.append(name)
        lines.append(
            "| " + " | ".join([*row(name), f"{won} of {of}", sureness(s.dsr, ahead)]) + " |"
        )
    for name in fixed:
        lines.append(
            "| " + " | ".join([*row(name), "-", "not judged: fixed 70%, not the rule"]) + " |"
        )
    days = max(s.days for s in scores.values())
    strong = [n for n in ahead_of_all if (scores[n].dsr or 0) >= 0.95]
    proven = [n for n in strong if scores[n].days >= PROOF_DAYS]
    lines[2:2] = [
        f"**In short:** {len(ahead_of_all)} of {len(others)} strategies are ahead of every "
        f"yardstick so far; {verdict(days, len(proven), len(strong) - len(proven))}",
        "",
    ]
    week = [r for r in ledger.problem_runs(root) if r["time"][:10] > week_ago.isoformat()]
    if week:
        lines[4:4] = [
            f"**Note:** {len(week)} run{'s' * (len(week) != 1)} this week reported problems "
            "(a price source or a strategy failing); see the end of `scoreboard.md`.",
            "",
        ]
    rewrites = report.accepted_rewrites(root)
    if rewrites or report.unwitnessed(root):  # the page the owner reads must say it too
        what = (
            "the record branch was rewritten, back-dated or written to by someone other than "
            f"the daily job ({len(rewrites)} accepted event{'s' * (len(rewrites) != 1)})"
            if rewrites
            else "the last run could not check the record branch against GitHub's log"
        )
        lines[4:4] = [f"**Warning:** {what}; see the end of `scoreboard.md`.", ""]
    fresh = report.freshness(history)
    if "STALE" in fresh:  # a stopped price source makes whoever holds that asset look calm
        lines[4:4] = [f"**Warning, old prices.** {fresh}", ""]
    lines += report.warm_up_note(root, lambda n: PLAIN.get(n, report.row_name(n)))
    lines += [
        "",
        "\\* Compared with each yardstick started afresh at the moment the strategy started "
        "(same first prices, same costs).  ",
        "\\*\\* How confident we can be that its return for the risk taken is real and not "
        f"luck, allowing for all {trials.count} strategies we have tried (deflated Sharpe). It "
        "does not by itself mean it beats the yardsticks. Real money is only discussed after 6 "
        "months, beating every yardstick, and strong evidence (95%+).  ",
        f"Strong evidence takes years, not months: {report.years_of_patience(trials)}. Until "
        'then "no sign of skill yet" is what an honest table says about a good strategy too.',
        "",
        "Details: `scoreboard.md`. Backtests (hindsight, not evidence): `backtest.md`.",
    ]
    return "\n".join(lines) + "\n"


# --- private mode (data-exit-2; docs/data-sources.md, "The runner's data path") ---

PRIVATE_STUB = (
    "# The {what}\n\n"
    "Kept private since the record switched to the licensed price feed: its daily figures in "
    "dollars would let anyone recalculate the feed's prices, which its licence forbids "
    "publishing. The owner reads the full version in the private ledger, rebuilt from this "
    'branch and the feed (docs/data-sources.md, "The runner\'s data path"). The public summary '
    "is `weekly.md`.\n"
)
MONTHS_SHOWN = 12


def month_end(day: date) -> date:
    """The last day of `day`'s month."""
    nxt = date(day.year + day.month // 12, day.month % 12 + 1, 1)
    return nxt - timedelta(days=1)


def whole_percent(n: int) -> str:
    return f"{n:+d}%" if n else "0%"


def monthly_returns(res: Result, newest: date) -> dict[date, int]:
    """{month end: the book's return over that calendar month, in whole percent} for every
    month the book was in the record from its first day (it had a mark on or before the
    previous month's end) and that ended before `newest`."""
    if not res.equity:
        return {}
    out: dict[date, int] = {}
    end = month_end(res.equity[0][0])
    while True:
        nxt = month_end(end + timedelta(days=1))
        if nxt >= newest:
            return out
        out[nxt] = round(100 * (equity_on(res, nxt) / equity_on(res, end) - 1))
        end = nxt


# --- the performance table in private mode (CoS ruling 2026-12-08 22:32 UTC; private-publish-3) ---
#
# The binding rule is the LP leak test (`grimstrade.leaklp`): over everything published together,
# no P2 instrument's return over any span of months may be bounded tighter than 1 percentage
# point. The schedule below was chosen by running that LP on many synthetic quarters with exact
# weights (research/private-publish-3.md): a book whose return involves a P2 instrument is
# published per calendar quarter in 5-point bands; a book that never holds one (its return is a
# function of the public crypto prices and the cash rate only) per calendar month in whole
# percent. Before publishing, every candidate cell goes through `leaklp.admit` over the whole
# history the record has (each period adds constraints): a cell that would bring any P2 span
# under PUBLISH_MIN is withheld (fail closed) and shows as "-".

QUARTER, MONTH = "Q", "M"
P2_FREE = frozenset({"buy_hold_btc", "crypto_mean_reversion"})  # coins and cash only, by rule
BAND = 5  # percentage points, the quarterly cells
PUBLISH_MIN = 1.5  # pp: the runner's margin over leaklp.THRESHOLD (the CI's fail line)
QUARTERS_SHOWN = 4


def schedule(book: str) -> tuple[str, int]:
    """(period, band in percentage points) of a book's public cells."""
    base = next((b for b in report.WARM_UP if book == report.fixed_name(b)), book)
    return (MONTH, 1) if base in P2_FREE else (QUARTER, BAND)


def quarter_end(day: date) -> date:
    return month_end(date(day.year, 3 * ((day.month - 1) // 3) + 3, 1))


def period_label(period: str, end: date) -> str:
    return f"{end.year}-Q{(end.month - 1) // 3 + 1}" if period == QUARTER else f"{end:%Y-%m}"


def band_of(value: float, band: int) -> tuple[float, float]:
    """The interval a published cell says `value` (percentage points) lies in."""
    if band == 1:
        c = round(value)
        return c - 0.5, c + 0.5
    k = math.floor(value / band)
    return float(k * band), float(k * band + band)


def band_text(value: float, band: int) -> str:
    if band == 1:
        return whole_percent(round(value))
    lo, hi = band_of(value, band)
    return f"{int(lo):+d} to {int(hi):+d}%"


@dataclass(frozen=True)
class Candidate:
    book: str
    period: str  # MONTH / QUARTER
    end: date
    text: str
    cell: leaklp.Cell


def _p2_month_returns(history: History) -> dict[tuple[str, str], float]:
    """{(P2 instrument, "YYYY-MM"): its close-to-close return over the month, in pp}."""
    out = {}
    for sym, bars in history.items():
        if data.UNIVERSE.get(sym) != data.ETF or not bars:
            continue
        ends: dict[str, float] = {}
        for b in bars:
            ends[f"{b.date:%Y-%m}"] = b.close
        months = sorted(ends)
        for prev, cur in zip(months, months[1:], strict=False):
            out[sym, cur] = 100 * (ends[cur] / ends[prev] - 1)
    return out


def _mean_weights(
    counted: list[tuple[datetime, dict[str, Any]]], first: date, last: date
) -> dict[str, dict[str, dict[str, float]]]:
    """{book: {"YYYY-MM": {P2 instrument: its weight in force, averaged over the month's days
    (taken at each day's start)}}} from the decisions in force."""
    by: dict[str, list[tuple[datetime, dict[str, float]]]] = {}
    for t, row in counted:
        by.setdefault(row["strategy"], []).append((t, row["weights"]))
    out: dict[str, dict[str, dict[str, float]]] = {}
    for book, steps in by.items():
        sums: dict[str, dict[str, float]] = {}
        days: dict[str, int] = {}
        i, w = 0, {}
        d = first
        while d <= last:
            at = datetime(d.year, d.month, d.day, tzinfo=UTC)
            while i < len(steps) and steps[i][0] <= at:
                w = steps[i][1]
                i += 1
            m = f"{d:%Y-%m}"
            days[m] = days.get(m, 0) + 1
            acc = sums.setdefault(m, {})
            for sym, x in w.items():
                if data.UNIVERSE.get(sym) == data.ETF:
                    acc[sym] = acc.get(sym, 0.0) + x
            d += timedelta(days=1)
        out[book] = {m: {s: x / days[m] for s, x in acc.items()} for m, acc in sums.items()}
    return out


def _months_between(start: date, end: date) -> list[str]:
    """The "YYYY-MM" of every month after `start`'s up to `end`'s."""
    out, d = [], month_end(start) + timedelta(days=1)
    while d <= end:
        out.append(f"{d:%Y-%m}")
        d = month_end(d) + timedelta(days=1)
    return out


def candidates(root: Path, history: History, results: dict[str, Result]) -> list[Candidate]:
    """Every cell the schedule would publish over the whole record, oldest period first, each
    with the slab the strongest reader sees (`leaklp`): the book's mean P2 weights per month
    (known exactly, labels or not) and the rest of its return (coins, cash, costs, drift),
    computed from the true path so the true P2 returns satisfy it exactly."""
    marks = [r.equity[-1][0] for r in results.values() if r.equity]
    if not marks:
        return []
    newest = max(marks)
    first = min(r.equity[0][0] for r in results.values() if r.equity)
    weights = _mean_weights(ledger.in_force(root)[0], first, newest)
    x = _p2_month_returns(history)
    out = []
    for name, res in results.items():
        if not res.equity:
            continue
        base = next((b for b in report.WARM_UP if name == report.fixed_name(b)), name)
        period, band = schedule(name)
        step = quarter_end if period == QUARTER else month_end
        end = step(res.equity[0][0])
        while True:
            nxt = step(end + timedelta(days=1))
            if nxt >= newest:
                break
            value = 100 * (equity_on(res, nxt) / equity_on(res, end) - 1)
            coef = {}
            p2_part = 0.0
            for m in _months_between(end, nxt):
                for sym, w in weights.get(base, {}).get(m, {}).items():
                    if w and (sym, m) in x:
                        coef[sym, m] = w
                        p2_part += w * x[sym, m]
            lo, hi = band_of(value, band)
            known = value - p2_part
            cell = leaklp.Cell(name, period_label(period, nxt), coef, lo - known, hi - known)
            out.append(Candidate(name, period, nxt, band_text(value, band), cell))
            end = nxt
    return sorted(out, key=lambda c: (c.end, c.period, c.book))


def published_cells(
    root: Path, history: History, results: dict[str, Result], minimum: float = PUBLISH_MIN
) -> tuple[list[Candidate], list[Candidate]]:
    """(published, withheld): the schedule's cells after the LP check over the whole record,
    oldest first (`leaklp.admit`; fail closed)."""
    cands = candidates(root, history, results)
    kept, _ = leaklp.admit([c.cell for c in cands], threshold=minimum)
    ids = {id(c) for c in kept}
    return [c for c in cands if id(c.cell) in ids], [c for c in cands if id(c.cell) not in ids]


def render_public(root: Path, history: History, repo: Path = Path(".")) -> str:
    """The public summary in private mode (CoS rulings 2026-12-08 17:30 and 22:32 UTC): per
    book, its return per calendar quarter in 5-point bands (books with a P2 instrument) or per
    calendar month in whole percent (books of coins and cash only), each cell only if the LP
    leak test admits it. Nothing per day or per week, no dollars, no rank, no lead on a
    yardstick, no sureness words. The full summary is in the private ledger."""
    del repo  # the try count is public in `ledger/tries.jsonl`; nothing here depends on it
    results = report.book_results(root, history)
    title = "# Performance summary"
    shown, _ = published_cells(root, history, results)
    cand = candidates(root, history, results)
    if not cand:
        return f"{title}\n\nThe first figures come after the first complete calendar month.\n"
    text = {(c.book, c.period, c.end): c.text for c in shown}
    lines = [
        title,
        "",
        "Fake money on real prices, after trading fees and slippage. The record's ETF prices "
        "come from a licensed feed whose licence forbids publishing anything they could be "
        "recalculated from, so each book's return is shown only as coarsely as a linear-"
        'programming leak test allows (docs/data-sources.md, "Private-mode publishing"): per '
        "calendar quarter in five-point bands for a book that holds ETFs, per calendar month in "
        "whole percent for a book of coins and cash only. A dash is a period not complete for "
        "the book, or a figure the test withheld. Daily and weekly figures, dollar amounts and "
        "the books' weights stay in the private ledger.",
    ]
    names = sorted({c.book for c in cand}, key=lambda n: (n not in BENCHMARKS, n))
    for period, shown_n, head in ((QUARTER, QUARTERS_SHOWN, "Per quarter"),
                                  (MONTH, MONTHS_SHOWN, "Per month")):  # fmt: skip
        ends = sorted({c.end for c in cand if c.period == period})[-shown_n:]
        books = [n for n in names if schedule(n)[0] == period and
                 any(c.book == n for c in cand)]  # fmt: skip
        if not ends or not books:
            continue
        lines += ["", f"## {head}", "",
                  "| Strategy | " + " | ".join(period_label(period, e) for e in ends) + " |",
                  "|---|" + "---:|" * len(ends)]  # fmt: skip
        for name in books:
            plain = PLAIN.get(name, report.plain_name(name))
            if name in BENCHMARKS:
                plain += " (yardstick)"
            cells = [text.get((name, period, e), "-") for e in ends]
            lines.append(f"| {plain} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"
