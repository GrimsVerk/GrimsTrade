"""The owner's weekly one-screen summary, `reports/weekly.md`, in plain language.

Who is ahead of the yardsticks after costs, and how sure we are (the deflated Sharpe in words).
Written by the daily runner on every run, so it is always current; it reads as "the week to
<latest date>". Only the forward record counts here; backtests are in `backtest.md`.
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from grimstrade import gym, ledger, publish, report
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


# --- the performance table in private mode (CoS ruling 2026-12-08 23:50 UTC; private-publish-4) ---
#
# Only coin-only books have figures: a book none of whose private lines read or held an
# instrument priced by P2 (`publish.coin_only_books`, measured by `grimstrade.pricesource`). Its
# return is a function of the public coin prices and the cash rate, so it is shown per calendar
# month in whole percent, as before. A P2-priced book, the ETF yardsticks included, has no row,
# no figure, no band and no dash: its public trail is its daily commitment line only. No linear
# program and no optional dependency runs here (the LP is a CI test on a simulated record,
# tests/test_leak_lp.py). A cell the previous page showed keeps its text (frozen; a revised row
# or a line that no longer reopens cannot publish a second version).


def base_book(book: str) -> str:
    """The live book a report row belongs to (a warm-up's fixed stretch -> its book)."""
    return next((b for b in report.WARM_UP if book == report.fixed_name(b)), book)


def row_label(book: str) -> str:
    """A book's row name in the public summary."""
    plain = PLAIN.get(book, report.plain_name(book))
    return f"{plain} (yardstick)" if book in BENCHMARKS else plain


def page_cells(text: str) -> dict[tuple[str, str], str]:
    """{(row name, column header): cell text} of a summary page `render_public` wrote."""
    out: dict[tuple[str, str], str] = {}
    header: list[str] = []
    for line in text.splitlines():
        if not line.startswith("|"):
            header = []
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == "Strategy":
            header = cells
        elif header and len(cells) == len(header) and not set(cells[0]) <= set("-:"):
            out.update({(cells[0], p): t for p, t in zip(header[1:], cells[1:], strict=True)})
    return out


def public_cells(
    root: Path, history: History, results: dict[str, Result], previous: str | None = None
) -> dict[str, dict[date, str]]:
    """{coin-only book: {month end: cell text}} for every complete month of its record; a cell
    the previous page (`previous`, default the record's `reports/weekly.md`) showed keeps that
    text."""
    del history  # the figures come from the replay alone
    coin = publish.coin_only_books(root)
    marks = [r.equity[-1][0] for r in results.values() if r.equity]
    if not marks:
        return {}
    newest = max(marks)
    if previous is None:
        page = root / "reports" / "weekly.md"
        previous = page.read_text() if page.exists() else ""
    frozen = page_cells(previous)
    out: dict[str, dict[date, str]] = {}
    for name, res in results.items():
        if base_book(name) not in coin:
            continue
        row = {}
        for end, pct in monthly_returns(res, newest).items():
            row[end] = frozen.get((row_label(name), f"{end:%Y-%m}"), whole_percent(pct))
        out[name] = row
    return out


def render_public(root: Path, history: History, repo: Path = Path(".")) -> str:
    """The public summary in private mode (CoS ruling 2026-12-08 23:50 UTC): the coin-only
    books' returns per calendar month in whole percent, nothing else. Nothing per day or per
    week, no dollars, no rank, no lead on a yardstick, no sureness words, and nothing at all
    about a book that reads or holds a P2-priced instrument. The full summary is in the private
    ledger."""
    del repo  # the try count is public in `ledger/tries.jsonl`; nothing here depends on it
    results = report.book_results(root, history)
    cells = public_cells(root, history, results)
    lines = [
        "# Performance summary",
        "",
        "Fake money on real prices, after trading fees and slippage. The record's ETF prices "
        "come from a licensed feed whose licence forbids publishing anything they could be "
        "recalculated from. So a book that reads or holds an ETF publishes only a daily "
        "commitment line in `ledger/decisions.jsonl`: proof that a decision was fixed that day, "
        'nothing about what it was or how it did (docs/data-sources.md, "Private-mode '
        'publishing"). Only the books of coins and cash, whose prices are public, are shown '
        "here: per calendar month, in whole percent. Daily and weekly figures, dollar amounts, "
        "the books' weights and every ETF book's full record stay in the private ledger.",
    ]
    ends = sorted({e for row in cells.values() for e in row})[-MONTHS_SHOWN:]
    if not ends:
        return "\n".join([*lines, "", "The first figures come after the first complete "
                          "calendar month."]) + "\n"  # fmt: skip
    names = sorted(cells, key=lambda n: (n not in BENCHMARKS, n))
    lines += ["", "## Per month", "",
              "| Strategy | " + " | ".join(f"{e:%Y-%m}" for e in ends) + " |",
              "|---|" + "---:|" * len(ends)]  # fmt: skip
    for name in names:
        lines.append(f"| {row_label(name)} | " +
                     " | ".join(cells[name].get(e, "-") for e in ends) + " |")  # fmt: skip
    return "\n".join(lines) + "\n"
