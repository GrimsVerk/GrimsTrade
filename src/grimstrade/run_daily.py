"""The daily run: fetch bars, ask every live strategy, append to the ledger, replay, score.

`uv run python -m grimstrade.run_daily --root trail` (trail/ = the paper-trail branch checkout).
Plain Python, no LLM. Exits 1 if any data source failed (after still doing what it could), and
2 without writing anything if the ledger's history was rewritten.

`--intraday DIR` runs only the finer-data collection (`grimstrade.intraday`) into DIR and always
exits 0. The daily job calls it in a later step, after the record is committed and pushed, so it
can never break or delay the trades, the ledger or the record checks. DIR is not part of the
record (the sources' terms forbid re-publishing; docs/DECISIONS.md), and nothing that trades or
scores reads it.
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import sys
import time
from collections import Counter
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from functools import partial
from itertools import groupby
from pathlib import Path
from typing import Any

from grimstrade import (
    corrections,
    data,
    divcheck,
    gym,
    intraday,
    ledger,
    marketdata,
    pricesource,
    publish,
    rates,
    reconcile,
    report,
    signals,
    sources,
    weekly,
)
from grimstrade.strategies import DISCRETE, LIVE, NOTES

# First run: fetch this much history (Kraken serves at most 720 daily bars).
BOOTSTRAP_DAYS = 700
# All fetching in one run stops after this many seconds (`sources.Budget`; `--fetch-cap`): the
# job's timeout is 20 minutes, and a run killed by it would leave bars stored without the
# decisions on them. A normal run fetches in well under a minute (about 25 calls).
FETCH_CAP = 600.0


WRITTEN_EACH_RUN = ("state/portfolio.json", "state/witness.txt", "reports/scoreboard.md",
                    "reports/backtest.md", "reports/weekly.md")  # fmt: skip


def check_record(root: Path, now: datetime) -> None:
    """Raise LedgerTampered unless the record under `root` can be believed: its history as a
    whole (`ledger.check_history`), every file only ever grew, none is a symbolic link, and the
    bars are rows the runner could have written. The bars are the record too: every score is
    recomputed from them."""
    ledger.check_history(root, now)
    bars = [data.bars_path(root, sym).relative_to(root) for sym in data.UNIVERSE]
    record = (data.REVISIONS, data.SOURCES_LOG, data.DIVIDENDS, rates.RATES)
    # The digests of the private record files and of the detailed state (private mode,
    # data-exit-2; none exist without the secret).
    digests = sorted(p.relative_to(root) for p in (root / publish.DIGESTS).glob("*.sha256"))
    if (root / publish.STATE_DIGESTS).exists():
        digests.append(publish.STATE_DIGESTS)
    for rel in (*ledger.APPEND_ONLY, *bars, *record, *digests):
        ledger.refuse_links(root, rel)
        ledger.check_append_only(root / rel)
    for name in WRITTEN_EACH_RUN:  # a link here would swallow what the run writes
        ledger.refuse_links(root, Path(name))
    # A line a crash cut short: refused here, before anything is written, not by a crash later.
    # (`data/sources.jsonl` is only ever appended to, never read by a run.)
    for rel in (ledger.DECISIONS, ledger.TRIES, ledger.RESEARCH_FLOOR, ledger.PROBLEMS,
                ledger.CORRECTIONS, data.REVISIONS):  # fmt: skip
        ledger.check_lines(root, rel)
    # Appending is all it takes to add a row by hand, and the append-only check has nothing to
    # say about an append. What no run would write: rows `data.load` refuses (a second row for a
    # stored day, an ETF bar on a weekend) and a bar that has not closed yet.
    for sym, cls in data.UNIVERSE.items():
        try:
            stored = data.load(root, sym)
        except ValueError as e:
            raise ledger.LedgerTampered(str(e)) from e
        if stored and data.close_time(cls, stored[-1].date) > now:
            raise ledger.LedgerTampered(f"{sym}: the bar for {stored[-1].date} has not closed yet")
    # Dividends are paid into every score: a row no run would write (a second payout for one day,
    # one on a day with no session, one far too large) is refused like a bad bar.
    try:
        dividends = data.load_dividends(root)
    except ValueError as e:
        raise ledger.LedgerTampered(str(e)) from e
    for sym, divs in dividends.items():
        stored = data.load(root, sym)
        for d in divs:
            if problem := data.dividend_problem(sym, d, stored):
                raise ledger.LedgerTampered(problem)
    # The cash rate is credited in every score: a row no run writes is refused like a bad bar.
    try:
        stored_rates = rates.load(root)
    except ValueError as e:
        raise ledger.LedgerTampered(str(e)) from e
    if stored_rates and max(r.seen for r in stored_rates) > now:
        raise ledger.LedgerTampered("a stored cash rate claims to be stored in the future")


# The record line `privacy_migration` writes (in `ledger/corrections.jsonl`, the log of changes
# the runner made to the record other than its own daily appends).
PRIVACY_KIND = "privacy-ids"


def privacy_migration(root: Path, now: datetime) -> int:
    """Idempotent (trail-privacy-1, register-redact-1; docs/DECISIONS.md 2026-12-08): replace each
    research variant in `ledger/research_tries.jsonl` that holds a video link or is listed in
    `ledger.REDACTED_KEYS`, and each idea listed in `ledger.REDACTED_IDEAS`, by its opaque id
    (`ledger.migrate_research_floor_counts`), and log that it
    happened in `ledger/corrections.jsonl`: when, which file, how many, the rule, and the code
    commit. No old text goes anywhere. The
    change lands in this run's commit; the run after it finds nothing to replace and writes
    nothing. Returns how many were replaced."""
    replaced, ideas = ledger.migrate_research_floor_counts(root)
    if not replaced and not ideas:
        return 0
    entry: dict[str, Any] = {
        "time": ledger.iso(now),
        "kind": PRIVACY_KIND,
        "file": ledger.RESEARCH_FLOOR.as_posix(),
        "count": replaced,
        "rule": "variant -> 'src-' + first 12 hex of sha256(variant as recorded)",
        "which": "variants with a video link or a sha256 listed in ledger.REDACTED_KEYS",
        "reason": "owner privacy rule: research keys replaced by opaque ids; history left as is",
        "outcome": "replaced in the commit that adds this line",
    }
    if ideas:  # register-redact-3: the same line also counts the idea names it replaced
        entry["ideas"] = ideas
        entry["idea_rule"] = "idea -> 'idea-' + first 12 hex of sha256(idea as recorded)"
        entry["idea_which"] = "ideas with a sha256 listed in ledger.REDACTED_IDEAS"
    code = os.environ.get("GITHUB_SHA")
    if code:
        entry["code"] = code
    ledger.record_correction(root, entry)
    also = f", {ideas} idea names" if ideas else ""
    print(f"research tries: {replaced} keys replaced by opaque ids{also} (privacy migration)")
    return replaced + ideas


def fingerprint(decide: gym.Strategy) -> str:
    """A short hash of the code behind a strategy: its own file plus the shared signal helpers.
    Written into each decision, so a strategy that changes under the same name cannot pass as
    one unbroken track record. The raw text is hashed (stable across Python versions), so a
    change of comments or layout shows up as a change too. Empty if the source can't be read:
    a missing fingerprint must never cost a decision."""
    try:
        files = [sys.modules[decide.__module__], signals]
        text = "".join(inspect.getsource(m) for m in files)
    except (OSError, TypeError, KeyError):
        return ""
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def state_row(r: gym.Result) -> dict[str, Any]:
    """One book's row in `state/portfolio.json`."""
    return {
        "cash": round(r.cash, 2),
        "positions": {s: q for s, q in r.positions.items() if q},
        "equity": round(r.equity[-1][1], 2) if r.equity else gym.START_CASH,
        "marked_on": r.equity[-1][0].isoformat() if r.equity else None,
        "fills": len(r.fills),
    }


def run(
    root: Path,
    now: datetime,
    get: sources.Get = sources.runner_get,
    repo: Path = Path("."),
    fetch_cap: float | None = FETCH_CAP,
    clock: Callable[[], float] = time.monotonic,
    key: str | None = None,
    salt: str | None = None,
) -> list[str]:
    """One daily run. Returns the list of data problems (empty if all went well).

    `repo` is the code checkout, whose `research/` files (on every branch but the record's) count
    towards the number of strategies tried. `fetch_cap` (seconds by `clock`; None: no cap) limits
    all fetching together: a fetch after it fails like a source that is down. `key`: the
    market-data secret (`marketdata.key`); None (today) keeps every source and every output as
    it was. With it (private mode, data-exit-1 and data-exit-2, docs/data-sources.md): ETF bars
    and distributions come from the licensed vendor (the bill rate from the Treasury and H.15
    either way); every downloaded row since the switch day is re-fetched (the frozen public
    files are where the fetch starts) and checked against its digest (`publish.compare`);
    decision lines leave out the closes and their reasons are scrubbed of numbers; the public
    state and reports carry no cash, units, equity or daily returns (`publish.public_state`,
    `weekly.render_public`). A book that reads or holds a P2-priced instrument
    (`pricesource`) publishes its commitment line only, for good; a coin-only book also its
    label (if discrete) and its monthly whole-percent returns (private-publish-4). `salt`: the
    salt secret (`publish.salt_secret`), required with `key`: every keyed digest, commitment
    and salt is derived from it, never from `key` (private-publish-3)."""
    private = key is not None
    if private and salt is None:
        raise ValueError(f"private mode needs the salt secret {publish.SALT_SECRET}")
    salt_key = salt or ""  # used only in private mode, where it is set
    check_record(root, now)
    privacy_migration(root, now)
    if fetch_cap is not None:
        get = sources.Budget(get, fetch_cap, clock)
    table = None if key is None else sources.licensed_sources(marketdata.daily_source(key))

    problems = []
    for sym in data.UNIVERSE:
        stored = data.load(root, sym)
        since = (
            stored[-1].date + timedelta(days=1)
            if stored
            else now.date() - timedelta(days=BOOTSTRAP_DAYS)
        )
        try:
            source, bars = sources.fetch_from(
                sym, since, now, get, continues=bool(stored), table=table
            )
            before = len(stored)
            try:
                added = data.append(root, sym, bars)
            finally:  # append may store some bars and then refuse the rest: log what got in
                new = data.load(root, sym)[before:]
                data.log_source(root, sym, source, new, ledger.iso(now))
            print(f"{sym}: +{added} bars ({source})")
        except Exception as e:  # noqa: BLE001 - one bad source must not stop the others
            problems.append(str(e))
            print(f"{sym}: FAILED {e}", file=sys.stderr)

    problems += _dividends(root, get, key, now)
    # Private mode applies no hand corrections: their log carries amounts on the public branch
    # and a stored correction would not survive `publish.split` (data-exit-2 follow-up); the
    # distributions after the switch come from the licensed source.
    if key is None:
        problems += _corrections(root, repo, now)
    _distribution_check(root)
    problems += _rates(root, now, get, publish.first_seen(root) if private else None)
    problems += _overdue(root, now)
    problems += _etf_holes(root)
    if key is None:
        problems += _revisions(root, now, get, table)
    else:  # every re-fetched row is checked against its digest instead
        problems += publish.compare(root, salt_key)
    history = data.load_all(root)
    seen = data.visible_history(history, now)
    through = {s: b[-1].date.isoformat() for s, b in seen.items() if b}
    lines_before = len(ledger.decisions(root))
    records: list[dict[str, Any]] = []  # private mode: this run's full decision records
    made: dict[str, dict[str, Any]] = {}  # ... by their commitments
    p2: frozenset[str] = frozenset()
    held_back: frozenset[str] = frozenset()
    if key is not None:
        # The instruments P2 prices, from the source table this run used; a book that reads or
        # holds one publishes its commitment only, for good (private-publish-4).
        assert table is not None
        ledger.forget_records()  # none is opened until every book has decided (see below)
        p2 = pricesource.p2_symbols(table, sources.OPEN_SOURCES, sources.DIVIDEND_TICKERS)
        held_back = publish.commitment_only_books(root)
    for name, decide in LIVE.items():
        ledger.register_try(root, name, NOTES[name], now)
        previous = ledger.decisions(root, name)
        if previous and previous[-1]["data_through"] == through:
            print(f"{name}: no new data since the last decision, skipped")
            continue
        try:
            if key is None:
                weights, reason = decide(seen)
            else:
                weights, reason, read = pricesource.decide(decide, seen, p2)
            gym.validate(weights)
            if key is not None:
                p2_priced = name in held_back or pricesource.p2_priced(read, weights, p2)
                record = publish.decision_record(name, ledger.iso(now), through,
                                                 fingerprint(decide), weights, reason,
                                                 name in DISCRETE)  # fmt: skip
        except Exception as e:  # noqa: BLE001 - one broken strategy must not stop the others
            problems.append(f"{name}: {e}")
            print(f"{name}: FAILED {e}", file=sys.stderr)
            continue
        if key is not None:  # the public line: the commitment (and a coin-only book's state)
            c = publish.commit(publish.decision_salt(salt_key, name, record["time"]), record)
            if p2_priced:
                kind, state = publish.COMMITMENT_ONLY, None
            else:
                kind = "discrete" if name in DISCRETE else "continuous"
                state = record.get("state")
            ledger.write_private_decision(root, now, name, seen, c, kind, state,
                                          record["code_hash"])  # fmt: skip
            records.append(record)
            made[c] = record
            print(f"{name}: decided ({kind}; record committed, kept private)")
            continue
        ledger.write_decision(root, now, name, weights, seen, reason, fingerprint(decide))
        print(f"{name}: {weights} ({reason})")

    if key is not None:  # a book that left LIVE: one final commitment line, then nothing
        for name, last in publish.closings(root, LIVE):
            record = publish.close_record(name, ledger.iso(now), through, last)
            c = publish.commit(publish.decision_salt(salt_key, name, record["time"]), record)
            ledger.write_private_decision(root, now, name, seen, c, publish.CLOSE)
            print(f"{name}: left the live set; close line committed")
        # Every private line's record (weights included) is opened for the replay only now that
        # every book has decided: while a book decides, no other book's record sits in module
        # state it could read unseen (inverting review 3). This run's own records are known.
        problems += publish.reopen(root, salt_key, history, LIVE, DISCRETE, made)[1]
    ledger.record_research(root, repo, now)
    # The source problems are saved even if the replay, the state write or the check raises.
    try:
        results = report.live_results(root, history)
        state = {name: state_row(r) for name, r in results.items()}
        state_path = root / "state" / "portfolio.json"
        state_path.parent.mkdir(parents=True, exist_ok=True)
        if key is None:
            state_path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")
        else:  # the detailed state stays in memory; the branch gets its keyed digest
            public = publish.public_state(state)
            state_path.write_text(json.dumps(public, indent=2, sort_keys=True) + "\n")
            ledger._append(root / publish.STATE_DIGESTS, {
                "time": ledger.iso(now), "state": publish.commitment(salt_key, state),
                "data_through": through})  # fmt: skip
        # The record just written, checked against the rules (`grimstrade.reconcile`): a failure
        # is a problem line like a failed source, so the run exits 1 and the record is committed.
        new_lines = ledger.decisions(root)[lines_before:] if key is None else records
        if key is None:
            checked = reconcile.check_state(root, results)
        else:
            checked = reconcile.check_state(root, results, state=state)
        coarsen = publish.coarse if key is not None else None
        checked += reconcile.check_lines(new_lines, data.load_all(root), LIVE, coarsen)
        for line in checked:
            print(f"FAILED {line}", file=sys.stderr)
        books, n_new = len(results), len(new_lines)
        print(f"reconcile: {books} books, {n_new} new lines, {len(checked)} problems")
        problems += checked
    finally:
        if private:  # generic lines only; the detail is rebuilt in the private ledger
            problems[:] = [publish.generic(p, LIVE) for p in problems]
        ledger.record_problems(root, now, problems)
    reports = root / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    if key is None:
        (reports / "scoreboard.md").write_text(report.render(root, history, repo))
        (reports / "backtest.md").write_text(report.render_backtest(root, history, repo))
        (reports / "weekly.md").write_text(weekly.render(root, history, repo))
    else:
        (reports / "scoreboard.md").write_text(weekly.PRIVATE_STUB.format(what="scoreboard"))
        (reports / "backtest.md").write_text(weekly.PRIVATE_STUB.format(what="backtests"))
        (reports / "weekly.md").write_text(weekly.render_public(root, history, repo))
    return problems


def _dividends(
    root: Path, get: sources.Get, key: str | None = None, now: datetime | None = None
) -> list[str]:
    """Append each ETF's distributions not stored yet (Yahoo, keyless; the licensed vendor with
    the market-data `key`). Each run asks for the whole stored span, so a failed or late answer
    is caught up by the next run; a refused distribution (no session on its day, far too large)
    is a problem line on every run."""
    out = []
    name = "yahoo" if key is None else marketdata.NAME
    for sym, ticker in sources.DIVIDEND_TICKERS.items():
        bars = data.load(root, sym)
        if not bars:
            continue
        try:
            if key is None:
                fetched = sources.yahoo_dividends(ticker, bars[0].date, get)
            else:
                fetched = marketdata.dividends(ticker, bars[0].date, get, now)
        except Exception as e:  # noqa: BLE001 - one bad answer must not stop the run
            out.append(f"{sym}: dividends not fetched: {e}")
            print(f"{sym}: dividends FAILED {e}", file=sys.stderr)
            continue
        added, refused = data.append_dividends(root, sym, fetched, bars)
        out += refused
        if added:
            print(f"{sym}: +{added} dividends ({name})")
    return out


def _corrections(root: Path, repo: Path, now: datetime) -> list[str]:
    """Apply the reviewed corrections on `main` (`grimstrade.corrections`) not applied yet. A
    failure is a problem line, never a stop."""
    try:
        return corrections.apply_dividends(root, repo, now)
    except Exception as e:  # noqa: BLE001 - one bad correction must not stop the run
        print(f"corrections: FAILED {e}", file=sys.stderr)
        return [f"corrections: not applied: {e}"]


def _distribution_check(root: Path) -> None:
    """Print the distribution check's lines (`divcheck.run_lines`) in the run's log: WARNING for
    a missing or off-window distribution or a paying ETF it cannot check, NOTE for a young ETF.
    Never a problem line and never a stop: the run goes on and its exit code is unchanged
    whatever the check finds (eng-divwire-1). On GitHub Actions each warning is also an
    annotation on the run's page."""
    actions = os.environ.get("GITHUB_ACTIONS") == "true"
    try:
        lines = divcheck.run_lines(root)
    except Exception as e:  # noqa: BLE001 - run_lines never raises; belt and braces
        lines = [f"{divcheck.WARNING} the check raised {e!r}; not checked"]
    for line in lines:
        print(line)
        if actions and line.startswith(divcheck.WARNING):
            text = line.removeprefix(divcheck.WARNING).strip().replace("%", "%25")
            print(f"::warning title=Distribution check::{text}")


def _rates(
    root: Path, now: datetime, get: sources.Get, seen: dict[Any, datetime] | None = None
) -> list[str]:
    """Append the T-bill rates not stored yet: from the first stored bar on the first run, then
    from the day after the newest stored rate. The Treasury first, the Fed's H.15 for sessions
    the Treasury lacks (DECISIONS, 2026-12-07, bill rate from the Treasury and the Fed; no Yahoo
    request); each stored row's source goes in `data/sources.jsonl`. Only when no source
    answered is it a problem line; the gym carries the last known rate forward meanwhile
    (DECISIONS, 2026-11-18, cash interest). `seen` (private mode): when each re-fetched rate was
    first stored; such a rate keeps that time, not this run's."""
    stored = rates.load(root)
    if stored:
        since = stored[-1].date + timedelta(days=1)
    else:
        firsts = [b[0].date for b in data.load_all(root).values() if b]
        since = min(firsts) if firsts else now.date() - timedelta(days=BOOTSTRAP_DAYS)
    try:
        found, failed, answered = rates.fetch(since, now, get)
        if seen:
            found = [(s, replace(r, seen=seen.get(r.date, r.seen))) for s, r in found]
        for f in failed:
            print(f"rates: FAILED {f}", file=sys.stderr)
        if not answered:
            return [f"rates not fetched: {'; '.join(failed)}"]
        source_of = {r.date: src for src, r in found}
        try:
            added, refused = rates.append(root, [r for _, r in found])
        finally:  # append may store some rows and then refuse the rest: log what got in
            new = rates.load(root)[len(stored) :]
            for src, run in groupby(new, key=lambda r: source_of[r.date]):
                data.log_days(root, rates.SYMBOL, src, [r.date for r in run], ledger.iso(now))
    except Exception as e:  # noqa: BLE001 - one bad answer must not stop the run
        print(f"rates: FAILED {e}", file=sys.stderr)
        return [f"rates not fetched: {e}"]
    by = Counter(source_of[r.date] for r in new)
    print(f"rates: +{added} ({', '.join(f'{n} {s}' for s, n in sorted(by.items())) or 'none new'})")
    # A session with no rate before the newest stored one stays a gap for good (only newer rows
    # are appended). With H.15's answer it is a holiday (neither has it); without it, it may be
    # a hole in the Treasury's answer, so it is said. The gym carries the previous rate over.
    h15_failed = [f for f in failed if f.startswith(rates.H15)]
    if h15_failed and new:
        missing = [d for d in rates.lacking(since, now, set(source_of)) if d < new[-1].date]
        if missing:
            listed = ", ".join(d.isoformat() for d in missing)
            refused = [*refused, f"rates: no rate stored for {listed} (a holiday, or a gap that "
                       f"stays: the Treasury lacks it and {h15_failed[0]})"]  # fmt: skip
    return refused


# Crypto closes every day: a new bar is overdue when the newest stored one closed longer ago
# than this. ETFs: when this many weekday sessions have closed since the newest stored bar (one
# missing session can be a market holiday, two in a row never are).
CRYPTO_OVERDUE = timedelta(hours=36)
ETF_SESSIONS_OVERDUE = 2


def _overdue(root: Path, now: datetime) -> list[str]:
    """A problem line per symbol whose newest stored bar is older than it can honestly be. Sources
    that answer "nothing new" for days produce no error anywhere else: the data just stops, and
    whoever holds that asset looks calm."""
    out = []
    for sym, cls in data.UNIVERSE.items():
        stored = data.load(root, sym)
        if not stored:
            continue
        last = stored[-1].date
        if cls == data.CRYPTO:
            age = now - data.close_time(cls, last)
            if age > CRYPTO_OVERDUE:
                out.append(f"{sym}: no new bar for {age.days} days (newest stored: {last})")
            continue
        missed, day = 0, last + timedelta(days=1)
        while data.close_time(cls, day) + data.SETTLE <= now:
            missed += day.weekday() < 5
            day += timedelta(days=1)
        if missed >= ETF_SESSIONS_OVERDUE:
            out.append(f"{sym}: no new bar for {missed} sessions (newest stored: {last})")
    return out


def _etf_holes(root: Path, recent: int = 10) -> list[str]:
    """The ETFs trade on one calendar, so a session one of them lacks while another has it (and
    has later ones too) is a hole in the data, not a holiday. It can't be filled any more (only
    newer bars are appended); it can at least be said."""
    days = {
        sym: [b.date for b in data.load(root, sym)[-recent:]]
        for sym, cls in data.UNIVERSE.items()
        if cls == data.ETF
    }
    days = {sym: d for sym, d in days.items() if d}
    out = []
    for sym, mine in days.items():
        others = {d for other, theirs in days.items() if other != sym for d in theirs}
        missing = sorted(d for d in others if mine[0] < d < mine[-1] and d not in mine)
        if missing:
            listed = ", ".join(d.isoformat() for d in missing)
            out.append(f"{sym}: no bar for {listed}, a session the other ETFs have")
    return out


def _revisions(
    root: Path,
    now: datetime,
    get: sources.Get,
    table: dict[str, list[tuple[sources.Source, str]]] | None = None,
) -> list[str]:
    """Ask each symbol's first-choice source again for the last few stored days and log what it
    now says differently (a bar is stored soon after its close; sources correct theirs later).
    Best effort: a failure here is not a data problem, the ingest above already reported those.
    Returns a problem line for each new difference of 1 basis point or more. A stored day the
    source does not list is said on every run while it lies inside the REVISION_DAYS window, so
    one Kraken hole makes several red runs in a row (about REVISION_DAYS - 1 daily runs); that is
    expected, not a new fault each time."""
    out = []
    for sym in data.UNIVERSE:
        stored = data.load(root, sym)
        if not stored:
            continue
        source, ticker = (sources.SOURCES if table is None else table)[sym][0]
        since = stored[-1].date - timedelta(days=data.REVISION_DAYS)
        try:
            again = data.settled(source(ticker, since, get), data.UNIVERSE[sym], now)
            sources.check_sane(again)
        except Exception:  # noqa: BLE001, S112 - best effort, see the docstring
            continue
        # A stored day the source does not list at all, inside the days it does list: a bar
        # nobody could have fetched (a holiday, or a row added by hand).
        listed = {b.date for b in again}
        for b in stored:
            if listed and min(listed) < b.date < max(listed) and b.date not in listed:
                out.append(f"{sym} {b.date}: a bar is stored, but {source.__name__} lists no "
                           "such day")  # fmt: skip
        for day, diff in data.log_revisions(root, sym, source.__name__, again, ledger.iso(now)):
            print(f"{sym} {day}: the source now differs from the stored bar by {diff:.4%}")
            if diff >= 1e-4:
                out.append(f"{sym} {day}: {source.__name__} now shows prices {diff:.2%} away from "
                           "the stored bar (kept as stored; see data/revisions.jsonl)")  # fmt: skip
    return out


def collect_intraday(
    base: Path,
    root: Path,
    now: datetime,
    get: sources.Get = sources.http_get,
    collect: Callable[[Path, datetime, sources.Get], dict[str, str]] = intraday.collect,
) -> dict[str, str]:
    """Collect the finer data into `base`; best effort, never raises. Refuses a `base` inside the
    record `root`: the record checks know nothing of these files, and the terms forbid
    publishing them."""
    if base.resolve().is_relative_to(root.resolve()):
        out = {"intraday": f"error: {base} is inside the record {root}; not collecting"}
    else:
        try:
            out = collect(base, now, get)
        except Exception as e:  # noqa: BLE001 - nothing here may stop the daily job
            out = {"intraday": f"error: {e!r}"}
    for name, result in sorted(out.items()):
        print(f"intraday {name}: {result}")
    return out


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path("trail"))
    p.add_argument("--repo", type=Path, default=Path("."), help="code checkout (research/ files)")
    p.add_argument("--intraday", type=Path, help="only collect the finer data into this folder")
    p.add_argument("--fetch-cap", type=float, default=FETCH_CAP, metavar="SECONDS",
                   help=f"stop all fetching after this long (default {FETCH_CAP:g})")  # fmt: skip
    args = p.parse_args(argv)
    if not args.fetch_cap > 0:
        p.error("--fetch-cap must be a positive number of seconds")
    key = marketdata.key()
    salt: str | None = None
    if key is not None:
        try:  # these messages name a secret, never its value
            salt = publish.salt_secret()
        except ValueError as e:
            print(f"REFUSING TO RUN: {e}", file=sys.stderr)
            sys.exit(2)
        if salt is None and args.intraday is None:
            print(f"REFUSING TO RUN: the market-data key is set but the salt secret "
                  f"{publish.SALT_SECRET} is not (docs/data-sources.md, 'The switch')",
                  file=sys.stderr)  # fmt: skip
            sys.exit(2)
        # Private mode: the Actions log is public too.
        sys.stdout = publish.Scrubbed(sys.stdout)
        sys.stderr = publish.Generic(sys.stderr, LIVE)  # failures: generic lines only
    if args.intraday is not None:
        if key is None:
            collect_intraday(args.intraday, args.root, datetime.now(UTC))
        else:  # no ETF hours: P2 rows may not be kept on GitHub (an Actions cache included)
            collect = partial(intraday.collect, etf_hours=False)
            collect_intraday(args.intraday, args.root, datetime.now(UTC), collect=collect)
        sys.stdout.flush()
        return
    try:
        now = datetime.now(UTC)
        if key is None:  # no secret: the call as it always was
            problems = run(args.root, now, repo=args.repo, fetch_cap=args.fetch_cap)
        else:
            problems = run(args.root, now, repo=args.repo, fetch_cap=args.fetch_cap, key=key,
                           salt=salt)  # fmt: skip
    except ledger.LedgerTampered as e:
        print(f"REFUSING TO RUN: {e}", file=sys.stderr)
        sys.exit(2)
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
