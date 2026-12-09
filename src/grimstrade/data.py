"""Bars, the universe, bar timing, and the append-only CSV store.

Timing rules (see docs/DESIGN.md): a bar is visible to a decision at time T only if it closed at
or before T; an order decided at T fills at the open of the first bar that opens after T.
"""

from __future__ import annotations

import bisect
import csv
import io
import json
import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

CRYPTO = "crypto"
ETF = "etf"

# symbol -> asset class: the live assets. Source tickers live in sources.py. Every function that
# looks up an asset class takes an optional `universe` (default: this one), so research can replay
# other symbols with its own mapping instead of adding them here (eng-universe-1).
Universe = Mapping[str, str]
UNIVERSE: dict[str, str] = {
    "BTC": CRYPTO,
    "ETH": CRYPTO,
    "SPY": ETF,
    "QQQ": ETF,
    "GLD": ETF,
    "TLT": ETF,
}

# ETF session times in UTC, chosen conservatively across daylight saving:
# the real open is 13:30 or 14:30 UTC, the real close 20:00 or 21:00 UTC.
ETF_OPEN_UTC = time(13, 30)
ETF_CLOSE_UTC = time(21, 0)
# Don't store a bar until this long after its close (late prints, provider lag).
SETTLE = timedelta(minutes=15)

# A bar opening further than this from the previous close is not stored (see `append`). No
# asset in the universe has gapped half as much: the largest in two stored years is 6% (GLD);
# for crypto the open and the previous close are the same instant.
MAX_GAP = 0.4

DAY = timedelta(days=1)

FIELDS = ["date", "open", "high", "low", "close", "volume"]


@dataclass(frozen=True)
class Bar:
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: float


History = Mapping[str, Sequence[Bar]]


def _at(d: date, t: time) -> datetime:
    return datetime.combine(d, t, tzinfo=UTC)


def open_time(asset_class: str, d: date) -> datetime:
    if asset_class == CRYPTO:
        return _at(d, time(0, 0))
    return _at(d, ETF_OPEN_UTC)


def close_time(asset_class: str, d: date) -> datetime:
    if asset_class == CRYPTO:
        return _at(d + timedelta(days=1), time(0, 0))
    return _at(d, ETF_CLOSE_UTC)


def visible(bars: Sequence[Bar], asset_class: str, at: datetime) -> list[Bar]:
    """Bars closed at or before `at`: all a decision at `at` may see."""
    return [b for b in bars if close_time(asset_class, b.date) <= at]


def visible_history(
    history: History, at: datetime, universe: Universe | None = None
) -> dict[str, list[Bar]]:
    u = UNIVERSE if universe is None else universe
    return {s: visible(bars, u[s], at) for s, bars in history.items()}


class VisibleHistory:
    """`visible_history(history, at, universe)` for many `at`, without filtering every bar each
    time (visible-speed-1): each symbol's close times are computed once, and where they never
    fall along the list (stored bars are in date order, see `load`) the bars visible at `at` are
    the list's first `bisect_right(close times, at)` bars, the same bars in the same order as the
    filter keeps. A symbol whose close times fall somewhere keeps the filter (`visible`). Reads
    `history` once, here: a later change to its lists is not seen."""

    def __init__(self, history: History, universe: Universe | None = None) -> None:
        u = UNIVERSE if universe is None else universe
        self._symbols: list[tuple[str, list[Bar], str, list[datetime] | None]] = []
        for s, seq in history.items():
            c = u[s]
            # A copy: later changes to the caller's list are not seen, and any Sequence (a deque
            # cannot be sliced) slices as a list.
            bars = list(seq)
            times = [close_time(c, b.date) for b in bars]
            in_order = all(a <= b for a, b in zip(times, times[1:], strict=False))
            self._symbols.append((s, bars, c, times if in_order else None))

    def at(self, at: datetime) -> dict[str, list[Bar]]:
        out: dict[str, list[Bar]] = {}
        for s, bars, c, times in self._symbols:
            if times is None:
                out[s] = visible(bars, c, at)
                continue
            out[s] = bars[: bisect.bisect_right(times, at)]
        return out


def settled(bars: Iterable[Bar], asset_class: str, now: datetime) -> list[Bar]:
    """Bars that are final: closed at least SETTLE ago. In-progress bars are dropped."""
    return [b for b in bars if close_time(asset_class, b.date) + SETTLE <= now]


# --- CSV store: data/bars/<SYMBOL>.csv, one row per day, append-only ---


def ends_mid_line(path: Path) -> bool:
    """True if `path` has content that does not end with a newline."""
    if not path.exists() or path.stat().st_size == 0:
        return False
    with path.open("rb") as f:
        f.seek(-1, 2)
        return f.read(1) != b"\n"


def read_rows(path: Path, fields: Sequence[str]) -> list[dict[str, str]]:
    """The rows of a stored CSV file (none for an empty one). Raises ValueError on a header that
    is not `fields` or a row with a field too few or too many: what a write cut short (a killed
    job, a full disk) leaves behind. Such a row stays for good, as the file is append-only, and
    must stop every reader with a message rather than a crash halfway through a run."""
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for r in reader:
            if None in r or None in r.values():
                raise ValueError(
                    f"{path.name} line {reader.line_num}: not {len(fields)} fields (a write cut "
                    "short?)"
                )
            rows.append(r)
        header = reader.fieldnames  # read lazily: inside the `with`, for an empty file too
    if header is not None and list(header) != list(fields):
        raise ValueError(f"{path.name}: the header is {header}, not {list(fields)}")
    return rows


def bars_path(root: Path, symbol: str) -> Path:
    return root / "data" / "bars" / f"{symbol}.csv"


def load(root: Path, symbol: str, universe: Universe | None = None) -> list[Bar]:
    path = bars_path(root, symbol)
    if not path.exists():
        return []
    bars = [
        Bar(
            date=date.fromisoformat(r["date"]),
            open=float(r["open"]),
            high=float(r["high"]),
            low=float(r["low"]),
            close=float(r["close"]),
            volume=float(r["volume"]),
        )
        for r in read_rows(path, FIELDS)
    ]
    # Rows no run writes, and that a pure append can add by hand: a second row for a stored day
    # (it would silently replace that day's prices), an ETF bar on a weekend.
    for before, b in zip(bars, bars[1:], strict=False):
        if b.date <= before.date:
            raise ValueError(f"{symbol}: the stored bar for {b.date} is not after {before.date}")
    u = UNIVERSE if universe is None else universe
    if u.get(symbol) == ETF and any(b.date.weekday() >= 5 for b in bars):
        raise ValueError(f"{symbol}: a stored bar on a weekend, when the market is closed")
    return bars


def load_all(
    root: Path, symbols: Iterable[str] = UNIVERSE, universe: Universe | None = None
) -> dict[str, list[Bar]]:
    return {s: load(root, s, universe) for s in symbols}


def append(
    root: Path, symbol: str, new_bars: Iterable[Bar], universe: Universe | None = None
) -> int:
    """Append bars newer than the last stored one. Never touches stored rows. Returns rows added.
    Raises ValueError, after storing the bars before it, at a bar that opens more than MAX_GAP
    away from the previous close, at a crypto bar that skips a day, and at an ETF bar on a
    weekend."""
    u = UNIVERSE if universe is None else universe
    path = bars_path(root, symbol)
    existing = load(root, symbol, u)
    last = existing[-1].date if existing else None
    fresh: dict[date, Bar] = {}
    for b in new_bars:
        if last is None or b.date > last:
            fresh[b.date] = b
    rows = [fresh[d] for d in sorted(fresh)]
    # A split (sources adjust their whole history backwards; stored rows and held units stay as
    # they were) or bad data would be booked as a real crash or jump, for ever. Keep what comes
    # before it, refuse the rest, and let a person decide.
    jump = None
    prev = existing[-1] if existing else None
    for i, b in enumerate(rows):
        if prev is not None and abs(b.open / prev.close - 1) > MAX_GAP:
            jump = (
                f"{symbol} {b.date}: open {b.open} is {b.open / prev.close - 1:+.0%} from the "
                f"previous close {prev.close} ({prev.date}): split or bad data? Not stored."
            )
        # Crypto trades every day, so a skipped day is the source's mistake, and once a later
        # day is stored the missing one could never be added.
        elif prev is not None and u.get(symbol) == CRYPTO and b.date - prev.date != DAY:
            jump = (
                f"{symbol}: the source skips from {prev.date} to {b.date}; a day left out now "
                "could never be added later. Not stored."
            )
        # The stock market is closed at weekends: such a bar is bad data (and `load` refuses a
        # file that holds one).
        elif u.get(symbol) == ETF and b.date.weekday() >= 5:
            jump = f"{symbol} {b.date}: a bar on a weekend, when the market is closed. Not stored."
        if jump:
            rows = rows[:i]
            break
        prev = b
    if not rows:
        if jump:
            raise ValueError(jump)
        return 0
    lines = [[b.date.isoformat(), _num(b.open), _num(b.high), _num(b.low), _num(b.close),
              _num(b.volume)] for b in rows]  # fmt: skip
    append_rows(path, FIELDS, lines)
    if jump:
        raise ValueError(jump)
    return len(rows)


def append_rows(path: Path, fields: Sequence[str], rows: Iterable[Sequence[str]]) -> None:
    """Append CSV `rows` to `path` (with the `fields` header if it is new or empty) in one
    write, which makes a row cut in half by a killed job unlikely but not impossible (a signal
    mid-write or a full disk can still leave one; it would stay: see `read_rows`, which then
    refuses it). Never glues a row onto a last row that lost its newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = io.StringIO()
    if ends_mid_line(path):
        text.write("\n")
    w = csv.writer(text, lineterminator="\n")
    if not path.exists() or path.stat().st_size == 0:
        w.writerow(fields)
    w.writerows(rows)
    with path.open("a", newline="") as f:
        f.write(text.getvalue())


def _num(x: float) -> str:
    return repr(float(x))


# --- provenance: which source each stored bar came from ---

SOURCES_LOG = Path("data/sources.jsonl")


def log_source(root: Path, symbol: str, source: str, bars: Sequence[Bar], seen: str) -> None:
    """One line per run and symbol that stored bars: the source and the days it supplied. The
    sources are different exchanges and vendors (Kraken/Coinbase; until 2026-12-07 Yahoo/P9)
    with slightly different prices; without this a mixed series cannot be recognised
    afterwards."""
    log_days(root, symbol, source, [b.date for b in bars], seen)


def log_days(root: Path, symbol: str, source: str, days: Sequence[date], seen: str) -> None:
    """The line `log_source` writes, for stored rows that are not bars (the cash rate): `days`
    are the stored days, in order, one source supplied in one run. Nothing for no days."""
    if not days:
        return
    entry = {
        "symbol": symbol,
        "source": source,
        "first": days[0].isoformat(),
        "last": days[-1].isoformat(),
        "rows": len(days),
        "seen": seen,
    }
    path = root / SOURCES_LOG
    path.parent.mkdir(parents=True, exist_ok=True)
    start = "\n" if ends_mid_line(path) else ""
    with path.open("a") as f:
        f.write(start + json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n")


# --- revisions: what the source says now about bars we already hold ---

REVISIONS = Path("data/revisions.jsonl")
# Look this many days back for changed bars on each run. Expected side effect (#199 review): a
# finding inside the window is said again on each run until the window has passed it. A day
# Kraken never lists (stored from Coinbase) is "kraken lists no such day" on about
# REVISION_DAYS - 1 daily runs, so expect several red runs per Kraken hole, not one.
REVISION_DAYS = 5


def _prices(b: Bar) -> dict[str, float]:
    return {"open": b.open, "high": b.high, "low": b.low, "close": b.close}


def log_revisions(
    root: Path, symbol: str, source: str, fetched: Iterable[Bar], seen: str, tolerance: float = 1e-7
) -> list[tuple[date, float]]:
    """Compare freshly fetched bars with the stored ones for the same days. Stored rows are never
    changed; each difference in a price (not volume, which sources revise all the time) is
    appended once to `data/revisions.jsonl`. Returns (day, largest relative difference) for the
    newly logged ones. `tolerance` absorbs float noise (Yahoo serves 32-bit floats)."""
    stored = {b.date: b for b in load(root, symbol)}
    path = root / REVISIONS
    logged = set()
    if path.exists():
        for line in path.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                logged.add((r["symbol"], r["date"], json.dumps(r["source_now"], sort_keys=True)))
    new = []
    for b in fetched:
        old = stored.get(b.date)
        if old is None:
            continue
        pairs = zip(_prices(old).values(), _prices(b).values(), strict=True)
        diff = max(abs(now / was - 1) for was, now in pairs)
        key = (symbol, b.date.isoformat(), json.dumps(_prices(b), sort_keys=True))
        if diff <= tolerance or key in logged:
            continue
        entry = {
            "symbol": symbol,
            "date": b.date.isoformat(),
            "seen": seen,
            "source": source,
            "stored": _prices(old),
            "source_now": _prices(b),
            "largest_diff": diff,
        }
        path.parent.mkdir(parents=True, exist_ok=True)
        start = "\n" if ends_mid_line(path) else ""
        with path.open("a") as f:
            f.write(start + json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n")
        new.append((b.date, diff))
    return new


def revisions(root: Path) -> list[dict[str, object]]:
    path = root / REVISIONS
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


# --- dividends: data/dividends.csv, one row per ETF distribution, append-only ---

DIVIDENDS = Path("data/dividends.csv")
DIVIDEND_FIELDS = ["symbol", "ex_date", "amount"]
# A distribution larger than this share of the previous close is not stored (see
# `dividend_problem`). The ETFs here pay 0.1-0.4% a month or quarter; no ordinary payout of
# theirs comes near it, but a misplaced decimal point would.
MAX_DIVIDEND = 0.1


@dataclass(frozen=True)
class Dividend:
    ex_date: date
    amount: float  # cash per unit held when the market opens on the ex-date


Dividends = Mapping[str, Sequence[Dividend]]


def load_dividends(root: Path, universe: Universe | None = None) -> dict[str, list[Dividend]]:
    """The stored distributions per symbol, oldest first. Raises ValueError on a row no run
    writes: an unknown or crypto symbol, an amount that is not a positive number, or a second row
    for the same symbol and day (it would pay twice)."""
    path = root / DIVIDENDS
    if not path.exists():
        return {}
    u = UNIVERSE if universe is None else universe
    out: dict[str, list[Dividend]] = {}
    for r in read_rows(path, DIVIDEND_FIELDS):
        sym, d = r["symbol"], Dividend(date.fromisoformat(r["ex_date"]), float(r["amount"]))
        if u.get(sym) != ETF:
            raise ValueError(f"dividend for {sym!r}: only the ETFs pay distributions")
        if not (math.isfinite(d.amount) and d.amount > 0):
            raise ValueError(f"{sym} {d.ex_date}: dividend amount {d.amount} is not positive")
        if any(o.ex_date == d.ex_date for o in out.get(sym, [])):
            raise ValueError(f"{sym}: a second dividend row for {d.ex_date}")
        out.setdefault(sym, []).append(d)
    return {s: sorted(ds, key=lambda d: d.ex_date) for s, ds in out.items()}


def dividend_problem(symbol: str, d: Dividend, bars: Sequence[Bar]) -> str | None:
    """Why `d` cannot be a real distribution of `symbol` given its stored bars, or None. The
    ex-date must be a stored session (the price drop is in its open), with a session before it,
    and the amount at most MAX_DIVIDEND of the close before it."""
    before = [b for b in bars if b.date < d.ex_date]
    if not any(b.date == d.ex_date for b in bars) or not before:
        return f"{symbol} {d.ex_date}: a dividend on a day with no stored session before and on it"
    if d.amount > MAX_DIVIDEND * before[-1].close:
        return (
            f"{symbol} {d.ex_date}: dividend {d.amount} is over {MAX_DIVIDEND:.0%} of the previous "
            f"close {before[-1].close}: bad data? Not stored."
        )
    return None


def append_dividends(
    root: Path, symbol: str, fetched: Iterable[Dividend], bars: Sequence[Bar]
) -> tuple[int, list[str]]:
    """Append the distributions not stored yet. Never touches stored rows. One whose ex-date is
    after the newest stored bar waits (it is fetched again next run); one before the first bar
    is of no use and left out. Returns (rows added, problems with refused ones)."""
    if not bars:
        return 0, []
    stored = {d.ex_date for d in load_dividends(root).get(symbol, [])}
    rows, problems = [], []
    for d in sorted({d.ex_date: d for d in fetched}.values(), key=lambda d: d.ex_date):
        if d.ex_date in stored or d.ex_date > bars[-1].date or d.ex_date <= bars[0].date:
            continue
        problem = dividend_problem(symbol, d, bars)
        if problem:
            problems.append(problem)
            continue
        rows.append(d)
    if not rows:
        return 0, problems
    lines = [[symbol, d.ex_date.isoformat(), _num(d.amount)] for d in rows]
    append_rows(root / DIVIDENDS, DIVIDEND_FIELDS, lines)
    return len(rows), problems
