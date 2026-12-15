"""The rate idle cash earns: the 13-week T-bill rate, stored append-only in `data/rates.csv`.

Rules and why: docs/DECISIONS.md (2026-11-18, cash interest; 2026-12-07, bill rate from the
Treasury and the Fed). A row is one session's 13-week bill bank discount rate (percent, as
published) and the time it was stored (`seen`): the US Treasury's "13 WEEKS BANK DISCOUNT", or
for a session the Treasury lacks the Fed's H.15 "3-month Treasury bill secondary market rate,
discount basis" (`fetch`). Rows stored before 2026-12-07 are mostly Yahoo `^IRX` closes (same
convention). Which source gave a row goes in `data/sources.jsonl`. `steps` turns rows into the
`gym.Rates` the gym accrues with: in backtests a rate is known from its session's close, in the
live record from the later of that and `seen`, so the live record never earns interest it could
not have known about when it happened.
"""

from __future__ import annotations

import csv
import io
import math
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

from grimstrade import gym, sources
from grimstrade.data import ETF, SETTLE, append_rows, close_time, read_rows

RATES = Path("data/rates.csv")
FIELDS = ["date", "rate", "seen"]
# The US Treasury's Daily Treasury Bill Rates, one CSV per calendar year (keyless, public domain).
TREASURY_URL = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/{year}/all?type=daily_treasury_bill_rates"
)
# The bank discount rate, the convention ^IRX quoted (not the coupon-equivalent yield beside it).
TREASURY_COLUMN = "13 WEEKS BANK DISCOUNT"
# The fallback: the Fed's H.15 release file (the Board's own site, not P8: P8's terms forbid
# scraping and storing; not the Data Download Program, retired by July 2027). One zip with the
# release's whole history (about 4 MB), asked for only when the Treasury lacks a settled session.
H15_URL = "https://www.federalreserve.gov/releases/h15/data/FRB_h15_xml.zip"
# "3-month Treasury bill secondary market rate, discount basis": the same quotes as the Treasury's
# 13-week bank discount (identical on all 494 sessions 2024-12-11 to 2026-12-03, eng-runner-1).
H15_SERIES = "RIFSGFSM03_N.B"
TREASURY, H15 = "treasury", "h15"  # source names in data/sources.jsonl ("yahoo": before 2026-12-07)
SYMBOL = "rates"  # the "symbol" of the cash rate's lines in data/sources.jsonl
# A stored rate outside this range (percent) is bad data: ^IRX has been 0.0 to 17.1 since 1960.
LOW, HIGH = -5.0, 30.0


@dataclass(frozen=True)
class Rate:
    date: date  # the session it closed on
    rate: float  # percent, as quoted
    seen: datetime  # when it was stored


def problem(r: Rate, before: date | None = None) -> str | None:
    """Why `r` is not a row a run writes, or None: a weekend, a rate outside LOW..HIGH, stored
    before its session closed, a date not after the row `before` it."""
    if r.date.weekday() >= 5:
        return f"rate for {r.date}: a weekend, when no bills trade"
    if not (math.isfinite(r.rate) and LOW <= r.rate <= HIGH):
        return f"rate for {r.date}: {r.rate}% is not a T-bill rate"
    if r.seen < close_time(ETF, r.date):
        return f"rate for {r.date}: stored at {r.seen}, before its session closed"
    if before is not None and r.date <= before:
        return f"rate for {r.date}: not after the stored rate for {before}"
    return None


def load(root: Path) -> list[Rate]:
    """The stored rates, oldest first. Raises ValueError on a row no run writes (`problem`)."""
    path = root / RATES
    if not path.exists():
        return []
    out: list[Rate] = []
    for row in read_rows(path, FIELDS):
        r = Rate(
            date.fromisoformat(row["date"]),
            float(row["rate"]),
            datetime.fromisoformat(row["seen"]),
        )
        if r.seen.tzinfo is None:
            raise ValueError(f"rate for {r.date}: stored time {row['seen']} has no time zone")
        if p := problem(r, out[-1].date if out else None):
            raise ValueError(p)
        out.append(r)
    return out


def append(root: Path, fetched: Iterable[Rate]) -> tuple[int, list[str]]:
    """Append the rates newer than the newest stored one. Never touches stored rows. Returns
    (rows added, problems): a bad row stops the append there, like a bad bar."""
    stored = load(root)
    last = stored[-1].date if stored else None
    rows: list[Rate] = []
    for r in sorted({r.date: r for r in fetched}.values(), key=lambda r: r.date):
        if last is not None and r.date <= last:
            continue
        if p := problem(r, rows[-1].date if rows else last):
            return _write(root, rows), [p]
        rows.append(r)
    return _write(root, rows), []


def _write(root: Path, rows: Sequence[Rate]) -> int:
    if not rows:
        return 0
    lines = [[r.date.isoformat(), repr(float(r.rate)), r.seen.isoformat()] for r in rows]
    append_rows(root / RATES, FIELDS, lines)
    return len(rows)


def answer(body: bytes) -> str:
    """What an answer that could not be read was, in our own words. Its text is not quoted: the
    run's problem lines and Actions log are public, and a web page (a block page, a notice) can
    name anything, a private source included (log-guard-1; owner data rule 3)."""
    if body.lstrip()[:1] == b"<":
        return f"the answer is a web page of {len(body)} bytes"
    return f"the answer is {len(body)} bytes of something else; its text not shown"


def parse_treasury(body: bytes) -> dict[date, float]:
    """The 13-week bank discount rate (percent) per day from one Daily Treasury Bill Rates CSV.
    Columns are found by name (the set of maturities changes over the years); a blank cell is
    no rate. Raises ValueError if the column is missing."""
    if not body.strip():  # a year with no published rates yet answers 200 with an empty body
        return {}
    reader = csv.reader(io.StringIO(body.decode("utf-8-sig")))
    header = [h.strip().upper() for h in next(reader, [])]
    if "DATE" not in header or TREASURY_COLUMN not in header:
        raise ValueError(f"treasury bill rates: no {TREASURY_COLUMN!r} column ({answer(body)})")
    at, col = header.index("DATE"), header.index(TREASURY_COLUMN)
    out = {}
    for row in reader:
        if len(row) <= max(at, col) or not row[col].strip():
            continue
        rate = sources.read(row[col], float, "treasury bill rates: a rate")  # first, as before
        out[sources.read(row[at].strip(), _us_date, "treasury bill rates: a date")] = rate
    return out


def _us_date(cell: str) -> date:
    return datetime.strptime(cell, "%m/%d/%Y").date()


def treasury(since: date, now: datetime, get: sources.Get) -> list[Rate]:
    """Treasury 13-week bank discount rates from `since` on, for sessions settled by `now` (one
    CSV per calendar year). The Treasury publishes a day's rates in its afternoon; a day not
    published yet is simply missing."""
    out = []
    for year in range(since.year, now.year + 1):
        days = parse_treasury(get(TREASURY_URL.format(year=year)))
        out += [
            Rate(d, r, now)
            for d, r in days.items()
            if d >= since and close_time(ETF, d) + SETTLE <= now
        ]
    return sorted(out, key=lambda r: r.date)


def parse_h15(body: bytes) -> dict[date, float]:
    """The 3-month bill discount rate (percent) per day from the H.15 release zip: series
    H15_SERIES in its `*_data.xml` (SDMX), read as a stream and left as soon as the series ends.
    Only observations with status "A" (available) count; "ND" (no data: a holiday) is no rate.
    Raises ValueError if the body is not such a zip or the series is missing."""
    try:
        z = zipfile.ZipFile(io.BytesIO(body))
    except zipfile.BadZipFile as e:
        raise ValueError(f"h15: not a zip file ({answer(body)})") from e
    names = [n for n in z.namelist() if n.lower().endswith("_data.xml")]
    if not names:  # the members' names are the answer's text: counted, not quoted
        others = sources.shown(z.namelist())
        raise ValueError(f"h15: no *_data.xml in the zip (its member list: {others})")
    out: dict[date, float] = {}
    inside = found = False
    try:
        with z.open(names[0]) as f:
            for event, el in ET.iterparse(f, events=("start", "end")):
                tag = el.tag.rsplit("}", 1)[-1]
                if tag == "Series":
                    if event == "start":
                        inside = el.get("SERIES_NAME") == H15_SERIES
                        found = found or inside
                    elif inside:
                        break
                    else:
                        el.clear()
                elif tag == "Obs" and event == "end":
                    if inside and el.get("OBS_STATUS") == "A":
                        rate = sources.read(el.get("OBS_VALUE", ""), float, "h15: a rate")
                        when = el.get("TIME_PERIOD", "")
                        out[sources.read(when, date.fromisoformat, "h15: a date")] = rate
                    el.clear()
    except zipfile.BadZipFile:  # its text names the member ("Bad CRC-32 for file '...'")
        raise zipfile.BadZipFile(f"h15: the zip's data file is damaged ({answer(body)})") from None
    if not found:
        raise ValueError(f"h15: no series {H15_SERIES} in the zip's data file")
    return out


def h15(since: date, now: datetime, get: sources.Get) -> list[Rate]:
    """H.15 3-month bill discount rates from `since` on, for sessions settled by `now`. The Fed
    posts a day's rates at 16:15 ET the next business day, so H.15 is a day behind by design."""
    days = parse_h15(get(H15_URL))
    out = [
        Rate(d, r, now)
        for d, r in days.items()
        if d >= since and close_time(ETF, d) + SETTLE <= now
    ]
    return sorted(out, key=lambda r: r.date)


def lacking(since: date, now: datetime, have: set[date]) -> list[date]:
    """Weekdays from `since` on whose session has settled by `now` and that `have` lacks."""
    out, d = [], since
    while close_time(ETF, d) + SETTLE <= now:
        if d.weekday() < 5 and d not in have:
            out.append(d)
        d += timedelta(days=1)
    return out


def fetch(
    since: date, now: datetime, get: sources.Get
) -> tuple[list[tuple[str, Rate]], list[str], bool]:
    """The rates from `since` on, each with its source; what failed; whether any source answered.
    The Treasury first; H.15 only for settled weekdays the Treasury lacks (the Treasury down or
    late, or a holiday). The Treasury's rate wins for a day both have. No Yahoo request: its
    robots.txt disallows the chart API (DECISIONS, 2026-12-07)."""
    found: dict[date, tuple[str, Rate]] = {}
    failed = []
    answered = False
    try:
        found = {r.date: (TREASURY, r) for r in treasury(since, now, get)}
        answered = True
    except Exception as e:  # noqa: BLE001 - H.15 is there for exactly this
        failed.append(f"treasury: {e}")
    if lacking(since, now, set(found)):
        try:
            for r in h15(since, now, get):
                found.setdefault(r.date, (H15, r))
            answered = True
        except Exception as e:  # noqa: BLE001 - one bad answer must not stop the run
            failed.append(f"h15: {e}")
    return sorted(found.values(), key=lambda x: x[1].date), failed, answered


def steps(rows: Iterable[Rate], live: bool) -> gym.Rates:
    """The rates as the gym takes them: (known from, annual rate as a fraction). `live=True`
    (the record): known from the later of the session close and the time the row was stored.
    `live=False` (backtests, hindsight anyway): known from the session close."""
    out = []
    for r in rows:
        known = close_time(ETF, r.date)
        out.append((max(known, r.seen) if live else known, r.rate / 100))
    return sorted(out, key=lambda x: x[0])
